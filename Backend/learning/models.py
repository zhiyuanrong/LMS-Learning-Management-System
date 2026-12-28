from django.db import models
from django.core.validators import RegexValidator
from django.utils import timezone
from django.conf import settings


### This is the learning material part
# Create your models here.
class Course(models.Model):
    course_code = models.CharField(max_length=30,unique=True)
    course_name = models.CharField(max_length=100)
    def __str__(self):
        return f"{self.course_code} — {self.course_name}"
    
class Lesson(models.Model):
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name="lessons",
    )
    lesson_name = models.CharField(max_length = 100)
    def __str__(self):
        return self.lesson_name
    
class LessonSection(models.Model):
    lesson = models.ForeignKey(
        Lesson,
        on_delete=models.CASCADE,
        related_name="sections",
    )
    title = models.CharField(max_length=200)
    text = models.TextField()
    position = models.PositiveIntegerField(default=1)
    def __str__(self):
       return f"{self.lesson.lesson_name} — Section {self.position}: {self.title}"
   
class Quiz(models.Model):
    lesson = models.OneToOneField(
        Lesson,
        on_delete= models.CASCADE,
        related_name="quiz",  
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    def __str__(self):
        return self.title

class Questions(models.Model):
    quiz = models.ForeignKey(
        Quiz,
        on_delete = models.CASCADE,
        related_name="quiz_questions"
    )
    prompt = models.TextField()
    kind = models.CharField(max_length=10, choices=[("mc", "Multiple choice"), ("coding", "Coding")], default="mc")
    reference_solution = models.TextField(blank=True)
    test_code = models.TextField(blank=True)
    position = models.PositiveIntegerField(default=1)
    class Meta:
        ordering = ["position"]

    def __str__(self):
        return self.prompt[:300]

class Choice(models.Model):
    question = models.ForeignKey(
        Questions,
        on_delete= models.CASCADE,
        related_name="choices"
    )
    prompt = models.TextField()
    position = models.PositiveSmallIntegerField( 
            choices=[(1, "A"), (2, "B"), (3, "C"), (4, "D"), ],
            )
    is_correct = models.BooleanField(default=False)
    class Meta:
        ordering = ["position"]
        constraints = [
            models.UniqueConstraint(
                fields=["question", "position"],
                name="unique_choice_position_per_question",
                ),
            models.UniqueConstraint(
                fields=["question"],
                condition=models.Q(is_correct=True),
                name="one_correct_choice_per_question",
                ),
            ]
        def __str__(self):
            return f"{self.get_position_display()}. {self.prompt[:150]}" 


############
#User part 
class LessonProgress(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="section_progress",
    )
    section = models.ForeignKey(
        LessonSection,
        on_delete=models.CASCADE,
        related_name="student_progress",
    )
    completed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "section"],
                name="one_completion_per_user_section",
            )
        ]

class StudyDay(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name= "study_days", #reverse relationship so you can do things like"user.studydays.all()"
    )
    study_date = models.DateField(default=timezone.localdate)
    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user","study_date"],#unique combination of the user and the day to avoid duplicate log ,
                name= "one_record_one_day",
            )
        ]



class SectionQuestion(models.Model):
    section = models.OneToOneField(
        LessonSection, on_delete=models.CASCADE, related_name="question"
    )
    prompt = models.TextField()
    expected_answer = models.TextField()

    def __str__(self):
        return self.prompt[:80]


class QuizCompletion(models.Model):
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name="completions")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    completed_at = models.DateTimeField(auto_now_add=True)
    # Nullable for completions recorded before grading scores were persisted.
    score_correct = models.PositiveIntegerField(null=True, blank=True)
    score_total = models.PositiveIntegerField(null=True, blank=True)
    graded_at = models.DateTimeField(null=True, blank=True)
    latest_review = models.JSONField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["quiz", "user"], name="one_completion_per_user_quiz"),
            models.CheckConstraint(
                condition=(
                    models.Q(score_correct__isnull=True, score_total__isnull=True, graded_at__isnull=True)
                    | models.Q(score_correct__isnull=False, score_total__isnull=False,
                               graded_at__isnull=False, score_total__gt=0,
                               score_correct__lte=models.F("score_total"))
                ),
                name="valid_latest_quiz_score",
            ),
        ]


class QuizGradingJob(models.Model):
    """Durable grading work; never expose work (hidden tests) to a browser."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE)
    request_id = models.UUIDField()
    status = models.CharField(max_length=12, default="queued", choices=[
        ("queued", "Queued"), ("running", "Running"), ("completed", "Completed"), ("failed", "Failed"),
    ])
    work = models.JSONField(default=list)
    review = models.JSONField(default=dict)
    attempts = models.PositiveSmallIntegerField(default=0)
    available_at = models.DateTimeField(default=timezone.now)
    lease_until = models.DateTimeField(null=True)
    lease_token = models.UUIDField(null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "request_id"], name="unique_quiz_request"),
            models.UniqueConstraint(fields=["user"], condition=models.Q(status__in=["queued", "running"]),
                                    name="one_active_quiz_job_per_user"),
            # Even during overlapping Render deployments, only one grading job runs at once.
            models.UniqueConstraint(fields=["status"], condition=models.Q(status="running"),
                                    name="one_running_quiz_job"),
        ]
        indexes = [models.Index(fields=["status", "available_at", "id"]),
                   models.Index(fields=["user", "quiz", "-id"])]
