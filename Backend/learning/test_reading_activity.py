import json
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .code_grader import GraderUnavailable
from .quiz_queue import run_one
from .models import Choice, Course, Lesson, LessonProgress, LessonSection, Questions, Quiz, StudyDay


class ReadingActivityTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="reader")
        self.other = get_user_model().objects.create_user(username="other")
        course = Course.objects.create(course_code="ICS 31", course_name="Python")
        self.lesson = Lesson.objects.create(course=course, lesson_name="Reading")
        self.empty = Lesson.objects.create(course=course, lesson_name="Empty")
        LessonSection.objects.create(lesson=self.lesson, title="Variables")
        self.quiz = Quiz.objects.create(lesson=self.lesson, title="Quiz")
        self.mc = Questions.objects.create(quiz=self.quiz, position=1, prompt="2+2?")
        self.choice = Choice.objects.create(question=self.mc, position=1, prompt="5")
        self.coding = Questions.objects.create(quiz=self.quiz, position=2, kind="coding",
                                               prompt="Write f()", test_code="assert f() == 4")
        self.reading = reverse("lesson-reading", args=[self.lesson.pk])
        self.submit = reverse("lesson-quiz", args=[self.quiz.pk])

    def post_quiz(self, answers):
        return self.client.post(self.submit, json.dumps(answers), content_type="application/json")

    def test_reading_requires_sign_in_post_and_valid_lesson(self):
        self.assertEqual(self.client.post(self.reading).status_code, 401)
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(self.reading).status_code, 405)
        self.assertEqual(self.client.post(reverse("lesson-reading", args=[self.empty.pk])).status_code, 400)
        self.assertEqual(self.client.post(reverse("lesson-reading", args=[99999])).status_code, 404)
        self.assertEqual(StudyDay.objects.count(), 0)

    def test_reading_records_one_day_without_completing_a_section(self):
        self.client.force_login(self.user)
        first = self.client.post(self.reading)
        self.assertEqual(first.json(), {"recorded": True, "new_study_day": True})
        self.assertFalse(self.client.post(self.reading).json()["new_study_day"])
        self.assertEqual(StudyDay.objects.filter(user=self.user).count(), 1)
        self.assertEqual(StudyDay.objects.get(user=self.user).study_date, timezone.localdate())
        self.assertEqual(LessonProgress.objects.count(), 0)
        self.client.force_login(self.other)
        self.assertTrue(self.client.post(self.reading).json()["new_study_day"])
        self.assertEqual(StudyDay.objects.count(), 2)

    def test_reading_and_quiz_share_same_day(self):
        self.client.force_login(self.user)
        self.client.post(self.reading)
        response = self.post_quiz({str(self.mc.pk): str(self.choice.pk)})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(StudyDay.objects.filter(user=self.user).count(), 1)

    def test_blank_quiz_does_not_record_study_day(self):
        self.client.force_login(self.user)
        for answers in ({}, {str(self.coding.pk): " "}, {str(self.coding.pk): "# Write your code here"}):
            self.assertEqual(self.post_quiz(answers).status_code, 200)
            self.assertEqual(StudyDay.objects.count(), 0)
        self.assertEqual(self.post_quiz({str(self.mc.pk): str(self.choice.pk)}).status_code, 200)
        self.assertEqual(StudyDay.objects.count(), 1)

    @patch("learning.quiz_queue.grade_source", return_value=False)
    def test_wrong_coding_answer_counts(self, grade):
        self.client.force_login(self.user)
        self.assertEqual(self.post_quiz({str(self.coding.pk): "def f(): return 0"}).status_code, 202)
        self.assertTrue(run_one())
        self.assertEqual(StudyDay.objects.count(), 1)

    @patch("learning.quiz_queue.grade_source", side_effect=GraderUnavailable("offline"))
    def test_grading_error_does_not_count(self, grade):
        self.client.force_login(self.user)
        self.assertEqual(self.post_quiz({str(self.coding.pk): "def f(): return 4"}).status_code, 202)
        self.assertTrue(run_one())
        self.assertEqual(StudyDay.objects.count(), 0)
