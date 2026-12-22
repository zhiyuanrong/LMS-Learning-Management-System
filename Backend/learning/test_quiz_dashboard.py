import json
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .code_grader import GraderUnavailable
from .models import Choice, Course, Lesson, Questions, Quiz, QuizCompletion


class QuizDashboardTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="dashboard-student")
        self.other = get_user_model().objects.create_user(username="other-student")
        course = Course.objects.create(course_code="ICS 31", course_name="Python")
        self.quiz = Quiz.objects.create(lesson=Lesson.objects.create(course=course, lesson_name="Test"), title="Quiz")
        self.mc = Questions.objects.create(quiz=self.quiz, position=1, prompt="2+2?")
        self.correct = Choice.objects.create(question=self.mc, prompt="4", position=1, is_correct=True)
        self.coding = Questions.objects.create(quiz=self.quiz, position=2, kind="coding",
                                               prompt="Write f()", test_code="assert f() == 4")
        self.url = reverse("lesson-quiz", args=[self.quiz.pk])
        self.overview = reverse("quiz-overview")

    def row(self):
        rows = self.client.get(self.overview).json()["quizzes"]
        return next(row for row in rows if row["id"] == self.quiz.pk)

    def post(self, answers):
        return self.client.post(self.url, json.dumps(answers), content_type="application/json")

    @patch("learning.lesson_progress_views.grade_source", return_value=True)
    def test_latest_score_matches_review_and_retake_replaces_it(self, grade):
        self.client.force_login(self.user)
        response = self.post({str(self.mc.pk): str(self.correct.pk), str(self.coding.pk): "def f(): return 4"})
        self.assertEqual(response.status_code, 200)
        first = self.row()
        self.assertTrue(first["completed"])
        self.assertEqual((first["score_correct"], first["score_total"]), (response.json()["correct"], response.json()["total"]))
        self.assertEqual((first["score_correct"], first["score_total"]), (2, 2))
        self.assertTrue(first["graded_at"])
        response = self.post({})
        self.assertEqual(response.status_code, 200)
        second = self.row()
        self.assertEqual((second["score_correct"], second["score_total"]), (0, 2))
        self.assertEqual(second["completed_at"], first["completed_at"])
        self.assertEqual(QuizCompletion.objects.filter(user=self.user, quiz=self.quiz).count(), 1)

    def test_legacy_completion_is_not_a_zero_score(self):
        QuizCompletion.objects.create(user=self.user, quiz=self.quiz)
        self.client.force_login(self.user)
        row = self.row()
        self.assertTrue(row["completed"])
        self.assertIsNone(row["score_correct"])
        self.assertIsNone(row["score_total"])
        self.assertIsNone(row["graded_at"])

    def test_scores_are_private(self):
        self.client.force_login(self.user)
        self.post({str(self.mc.pk): str(self.correct.pk)})
        self.assertEqual(self.row()["score_correct"], 1)
        self.client.force_login(self.other)
        self.assertFalse(self.row()["completed"])
        self.assertIsNone(self.row()["score_correct"])
        self.client.logout()
        self.assertFalse(self.row()["completed"])
        self.assertIsNone(self.row()["score_correct"])

    @patch("learning.lesson_progress_views.grade_source", side_effect=GraderUnavailable("offline"))
    def test_grading_failure_does_not_replace_score(self, grade):
        self.client.force_login(self.user)
        self.post({str(self.mc.pk): str(self.correct.pk)})
        first = self.row()
        response = self.post({str(self.coding.pk): "def f(): return 4"})
        self.assertEqual(response.status_code, 503)
        self.assertEqual(self.row(), first)
