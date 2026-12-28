import json
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .code_grader import GraderUnavailable
from .quiz_queue import run_one
from .models import Choice, Course, Lesson, Questions, Quiz, QuizCompletion, LessonSection, LessonProgress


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

    @patch("learning.quiz_queue.grade_source", return_value=True)
    def test_latest_score_matches_review_and_retake_replaces_it(self, grade):
        self.client.force_login(self.user)
        response = self.post({str(self.mc.pk): str(self.correct.pk), str(self.coding.pk): "def f(): return 4"})
        self.assertEqual(response.status_code, 202)
        self.assertTrue(run_one())
        job = self.client.get(reverse("quiz-job-status", args=[self.quiz.pk, response.json()["grading_job"]["id"]])).json()
        result = job["result"]
        self.assertEqual(self.client.get(self.url).json()["latest_attempt"], result)
        first = self.row()
        self.assertTrue(first["completed"])
        self.assertEqual((first["score_correct"], first["score_total"]), (result["correct"], result["total"]))
        self.assertEqual((first["score_correct"], first["score_total"]), (2, 2))
        self.assertTrue(first["graded_at"])
        course = self.client.get(reverse("my-profile")).json()["courses"][0]
        self.assertEqual((course["course_average"], course["quizzes_taken"]), (100.0, 1))
        response = self.post({})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.client.get(self.url).json()["latest_attempt"], response.json())
        second = self.row()
        self.assertEqual((second["score_correct"], second["score_total"]), (0, 2))
        self.assertEqual(second["completed_at"], first["completed_at"])
        course = self.client.get(reverse("my-profile")).json()["courses"][0]
        self.assertEqual((course["course_average"], course["quizzes_taken"]), (0.0, 1))
        self.assertEqual(QuizCompletion.objects.filter(user=self.user, quiz=self.quiz).count(), 1)

    def test_legacy_completion_is_not_a_zero_score(self):
        QuizCompletion.objects.create(user=self.user, quiz=self.quiz)
        self.client.force_login(self.user)
        row = self.row()
        self.assertTrue(row["completed"])
        self.assertIsNone(row["score_correct"])
        self.assertIsNone(row["score_total"])
        self.assertIsNone(row["graded_at"])
        self.assertEqual(self.client.get(self.url).json()["latest_attempt"], {"correct": None, "total": None})

    def test_scores_are_private(self):
        self.client.force_login(self.user)
        self.post({str(self.mc.pk): str(self.correct.pk)})
        self.assertEqual(self.row()["score_correct"], 1)
        self.client.force_login(self.other)
        self.assertIsNone(self.client.get(self.url).json()["latest_attempt"])
        self.assertFalse(self.row()["completed"])
        self.assertIsNone(self.row()["score_correct"])
        self.client.logout()
        self.assertIsNone(self.client.get(self.url).json()["latest_attempt"])
        self.assertFalse(self.row()["completed"])
        self.assertIsNone(self.row()["score_correct"])

    @patch("learning.quiz_queue.grade_source", side_effect=GraderUnavailable("offline"))
    def test_grading_failure_does_not_replace_score(self, grade):
        self.client.force_login(self.user)
        self.post({str(self.mc.pk): str(self.correct.pk)})
        first = self.row()
        previous = self.client.get(self.url).json()["latest_attempt"]
        response = self.post({str(self.coding.pk): "def f(): return 4"})
        self.assertEqual(response.status_code, 202)
        self.assertTrue(run_one())
        self.assertEqual(self.row(), first)
        self.assertEqual(self.client.get(self.url).json()["latest_attempt"], previous)

    def test_existing_completion_counts_all_lesson_sections_without_duplicates(self):
        lesson = self.quiz.lesson
        first = LessonSection.objects.create(lesson=lesson, title="One")
        second = LessonSection.objects.create(lesson=lesson, title="Two")
        later = Lesson.objects.create(course=lesson.course, lesson_name="Later")
        LessonSection.objects.create(lesson=later, title="Next")
        LessonProgress.objects.create(user=self.user, section=first)
        QuizCompletion.objects.create(user=self.user, quiz=self.quiz)
        QuizCompletion.objects.create(user=self.other, quiz=self.quiz)
        self.client.force_login(self.user)
        course = self.client.get(reverse("my-course-progress")).json()["courses"][0]
        self.assertEqual((course["completed"], course["total"], course["next_section"]), (2, 3, "Next"))
        self.assertEqual(self.client.get(reverse("my-profile")).json()["completed_sections"], 2)
        progress = self.client.get(reverse("lesson-status", args=[lesson.pk])).json()
        self.assertEqual(progress["completed_section_ids"], [first.pk, second.pk])
        self.assertEqual(progress["percent"], 100)
        self.client.force_login(get_user_model().objects.create_user(username="new"))
        self.assertEqual(self.client.get(reverse("my-course-progress")).json()["courses"][0]["completed"], 0)

    def test_lesson_detail_links_its_quiz(self):
        lesson = self.quiz.lesson
        response = self.client.get(f"/api/courses/{lesson.course_id}/lessons/{lesson.pk}/")
        self.assertEqual(response.json()["quiz_id"], self.quiz.pk)
        empty = Lesson.objects.create(course=lesson.course, lesson_name="No quiz")
        response = self.client.get(f"/api/courses/{lesson.course_id}/lessons/{empty.pk}/")
        self.assertIsNone(response.json()["quiz_id"])


    def test_profile_course_average_weights_each_graded_quiz_equally(self):
        course = self.quiz.lesson.course
        quiz_b = Quiz.objects.create(lesson=Lesson.objects.create(course=course, lesson_name="B"), title="B")
        ungraded = Quiz.objects.create(lesson=Lesson.objects.create(course=course, lesson_name="Legacy"), title="Legacy")
        Quiz.objects.create(lesson=Lesson.objects.create(course=course, lesson_name="Untaken"), title="Untaken")
        other_course = Course.objects.create(course_code="ICS 32", course_name="Other")
        other_quiz = Quiz.objects.create(lesson=Lesson.objects.create(course=other_course, lesson_name="C"), title="C")
        zero_course = Course.objects.create(course_code="ICS 33", course_name="Zero")
        zero_quiz = Quiz.objects.create(lesson=Lesson.objects.create(course=zero_course, lesson_name="D"), title="D")
        now = timezone.now()
        QuizCompletion.objects.create(user=self.user, quiz=self.quiz, score_correct=1, score_total=2, graded_at=now)
        QuizCompletion.objects.create(user=self.user, quiz=quiz_b, score_correct=9, score_total=10, graded_at=now)
        QuizCompletion.objects.create(user=self.user, quiz=ungraded)
        QuizCompletion.objects.create(user=self.other, quiz=self.quiz, score_correct=2, score_total=2, graded_at=now)
        QuizCompletion.objects.create(user=self.other, quiz=other_quiz, score_correct=1, score_total=1, graded_at=now)
        QuizCompletion.objects.create(user=self.user, quiz=zero_quiz, score_correct=0, score_total=3, graded_at=now)
        LessonSection.objects.create(lesson=self.quiz.lesson, title="One")
        LessonSection.objects.create(lesson=self.quiz.lesson, title="Two")

        self.client.force_login(self.user)
        rows = {row["id"]: row for row in self.client.get(reverse("my-profile")).json()["courses"]}
        self.assertEqual((rows[course.pk]["course_average"], rows[course.pk]["quizzes_taken"]), (70.0, 2))
        self.assertEqual((rows[other_course.pk]["course_average"], rows[other_course.pk]["quizzes_taken"]), (None, 0))
        self.assertEqual((rows[zero_course.pk]["course_average"], rows[zero_course.pk]["quizzes_taken"]), (0.0, 1))
