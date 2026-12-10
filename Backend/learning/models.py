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
    lesson_section = models.CharField()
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
       return "f{self.lesson.lesson_name} - section {self.position}"
   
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
    position = models.PositiveIntegerField(default=1)
    class Meta:
        ordering = ["position"]

    def __str__(self):
        return self.prompt[:300]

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

