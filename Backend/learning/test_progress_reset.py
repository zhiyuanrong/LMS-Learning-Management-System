import uuid

from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import EmailVerification, ProfilePicture
from Forum.models import Bookmark, Post, Reply
from .models import Choice, Course, Lesson, LessonProgress, LessonSection, Questions, Quiz, QuizCompletion, QuizGradingJob, StudyDay
from .quiz_queue import claim_job, finish_job


class ResetProgressTests(TestCase):
    def setUp(self):
        users = get_user_model().objects
        self.student = users.create_user(username="student", email="student@example.com")
        self.other = users.create_user(username="other", email="other@example.com")
        self.client = Client(enforce_csrf_checks=True)
        self.client.force_login(self.student)
        self.url = reverse("account-reset-learning-progress")
        self.quizzes = []
        self.sections = []
        self.answers = []
        for number in (31, 33):
            course = Course.objects.create(course_code=f"ICS {number}", course_name="Python")
            lesson = Lesson.objects.create(course=course, lesson_name="Practice")
            section = LessonSection.objects.create(lesson=lesson, title="Read", text="Content")
            quiz = Quiz.objects.create(lesson=lesson, title="Quiz")
            question = Questions.objects.create(quiz=quiz, prompt="2+2?")
            choice = Choice.objects.create(question=question, prompt="4", position=1, is_correct=True)
            self.quizzes.append(quiz)
            self.sections.append(section)
            self.answers.append({str(question.pk): str(choice.pk)})
            for user in (self.student, self.other):
                LessonProgress.objects.create(user=user, section=section)
                QuizCompletion.objects.create(user=user, quiz=quiz, score_correct=1, score_total=1,
                                              graded_at=timezone.now(), latest_review={"correct": 1, "total": 1})
        for user in (self.student, self.other):
            StudyDay.objects.create(user=user)
        self.completed = QuizGradingJob.objects.create(user=self.student, quiz=self.quizzes[0], request_id=uuid.uuid4(),
                                                       status="completed", review={"correct": 1, "total": 1, "unanswered": 0})
        self.queued = QuizGradingJob.objects.create(user=self.student, quiz=self.quizzes[1], request_id=uuid.uuid4(), status="queued")
        self.other_job = QuizGradingJob.objects.create(user=self.other, quiz=self.quizzes[0], request_id=uuid.uuid4(), status="queued")
        self.post = Post.objects.create(user=self.student, title="Discussion", body="Hello")
        self.reply = Reply.objects.create(post=self.post, author=self.student, body="Reply")
        self.bookmark = Bookmark.objects.create(user=self.student, post=self.post)
        self.verification = EmailVerification.objects.create(user=self.student, verified_email=self.student.email)
        self.picture = ProfilePicture.objects.create(user=self.student, image=b"test-picture")

    def submit(self, payload, client=None):
        client = self.client if client is None else client
        csrf = client.get(reverse("account-csrf")).json()["token"]
        return client.post(self.url, payload, content_type="application/json", HTTP_X_CSRFTOKEN=csrf)

    def assert_preserved(self):
        self.assertEqual(LessonProgress.objects.filter(user=self.student).count(), 2)
        self.assertEqual(QuizCompletion.objects.filter(user=self.student).count(), 2)
        self.assertEqual(StudyDay.objects.filter(user=self.student).count(), 1)
        self.assertEqual(QuizGradingJob.objects.filter(user=self.student).count(), 2)

    def test_requires_authentication_post_csrf_and_explicit_confirmation(self):
        self.assertEqual(self.client.get(self.url).status_code, 405)
        self.assertEqual(self.client.post(self.url, {"confirmation": "RESET"}, content_type="application/json").status_code, 403)
        self.assertEqual(self.submit({}, self.client).status_code, 400)
        self.assertEqual(self.submit({"confirmation": "reset"}).status_code, 400)
        self.assertEqual(self.submit({"confirmation": "RESET"}, Client(enforce_csrf_checks=True)).status_code, 401)
        self.assert_preserved()

    def test_reset_only_current_users_learning_data_and_dashboard(self):
        # A forged user_id must never change who is affected.
        response = self.submit({"confirmation": "RESET", "user_id": self.other.pk})
        self.assertEqual(response.status_code, 200, response.content)
        for model in (LessonProgress, QuizCompletion, StudyDay, QuizGradingJob):
            self.assertFalse(model.objects.filter(user=self.student).exists())
            self.assertTrue(model.objects.filter(user=self.other).exists())
        self.assertTrue(Post.objects.filter(pk=self.post.pk).exists())
        self.assertTrue(Reply.objects.filter(pk=self.reply.pk).exists())
        self.assertTrue(Bookmark.objects.filter(pk=self.bookmark.pk).exists())
        self.assertTrue(EmailVerification.objects.filter(pk=self.verification.pk).exists())
        self.assertTrue(ProfilePicture.objects.filter(pk=self.picture.pk).exists())
        self.assertTrue(get_user_model().objects.filter(pk=self.student.pk).exists())
        profile = self.client.get(reverse("my-profile")).json()
        self.assertEqual(profile["study_days"], 0)
        self.assertEqual(profile["completed_sections"], 0)
        self.assertEqual(profile["recent_sections"], [])
        for course in profile["courses"]:
            self.assertEqual(course["completed"], 0)
            self.assertIsNone(course["course_average"])
        for quiz in self.quizzes:
            data = self.client.get(reverse("lesson-quiz", args=[quiz.pk])).json()
            self.assertIsNone(data["latest_attempt"])
            self.assertIsNone(data["grading_job"])
            progress = self.client.get(reverse("lesson-status", args=[quiz.lesson_id])).json()
            self.assertEqual(progress["percent"], 0)
        self.assertEqual(self.client.get(reverse("quiz-job-status", args=[self.quizzes[1].pk, self.queued.pk])).status_code, 404)
        self.assertEqual(self.submit({"confirmation": "RESET"}).status_code, 200)

    def test_blocks_running_job_until_it_finishes(self):
        job = claim_job()
        self.assertEqual(job.pk, self.queued.pk)
        self.assertEqual(self.submit({"confirmation": "RESET"}).status_code, 409)
        self.assert_preserved()
        self.assertTrue(finish_job(job, {"correct": 1, "total": 1, "unanswered": 0}))
        self.assertEqual(self.submit({"confirmation": "RESET"}).status_code, 200)
        self.assertFalse(QuizCompletion.objects.filter(user=self.student).exists())
        self.assertFalse(finish_job(job, {"correct": 1, "total": 1, "unanswered": 0}))
        self.assertFalse(QuizCompletion.objects.filter(user=self.student).exists())
        self.assertTrue(QuizGradingJob.objects.filter(pk=self.other_job.pk).exists())

    def test_student_can_study_and_submit_again_after_reset(self):
        self.assertEqual(self.submit({"confirmation": "RESET"}).status_code, 200)
        csrf = self.client.get(reverse("account-csrf")).json()["token"]
        reading = self.client.post(reverse("lesson-reading", args=[self.quizzes[0].lesson_id]),
                                   {}, content_type="application/json", HTTP_X_CSRFTOKEN=csrf)
        self.assertEqual(reading.status_code, 200)
        self.assertTrue(reading.json()["new_study_day"])
        quiz = self.client.post(reverse("lesson-quiz", args=[self.quizzes[0].pk]), self.answers[0],
                                content_type="application/json", HTTP_X_CSRFTOKEN=csrf,
                                HTTP_X_QUIZ_REQUEST_ID=str(uuid.uuid4()))
        self.assertEqual(quiz.status_code, 200, quiz.content)
        self.assertEqual(quiz.json()["correct"], 1)
        self.assertTrue(QuizCompletion.objects.filter(user=self.student, quiz=self.quizzes[0]).exists())
