import json
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .code_grader import GraderUnavailable
from .models import Choice, Course, Lesson, Questions, Quiz, QuizCompletion


class MixedQuizTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="quizstudent", password="testpass12")
        course = Course.objects.create(course_code="ICS 31", course_name="Python")
        lesson = Lesson.objects.create(course=course, lesson_name="Sample")
        quiz = Quiz.objects.create(lesson=lesson, title="Sample Quiz")
        self.quiz = quiz
        question = Questions.objects.create(quiz=quiz, prompt="2+2?", position=1)
        self.choice = Choice.objects.create(question=question, position=1, prompt="4", is_correct=True)
        self.coding = Questions.objects.create(quiz=quiz, prompt="Write f()", position=2, kind="coding",
                                              reference_solution="def f(): return 4",
                                              test_code="assert f() == 4")
        self.answers = {str(question.pk): str(self.choice.pk), str(self.coding.pk): "def f(): return 4"}
        self.url = reverse("lesson-quiz", args=[quiz.pk])

    def post(self, answers):
        return self.client.post(self.url, json.dumps(answers), content_type="application/json")

    def test_public_api_does_not_leak_solutions(self):
        response = self.client.get(self.url)
        question = response.json()["questions"][1]
        self.assertEqual(question["kind"], "coding")
        self.assertNotIn("test_code", question)
        self.assertNotIn("reference_solution", question)

    @patch("learning.lesson_progress_views.grade_source", return_value=True)
    def test_mixed_quiz_scores(self, remote):
        self.client.force_login(self.user)
        response = self.post(self.answers)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["correct"], 2)
        self.assertEqual(response.json()["coding_correct"], 1)
        remote.assert_called_once_with("def f(): return 4", "assert f() == 4")
        self.assertTrue(QuizCompletion.objects.filter(user=self.user, quiz=self.quiz).exists())

    @patch("learning.lesson_progress_views.grade_source", return_value=False)
    def test_wrong_code_not_accepted(self, remote):
        self.client.force_login(self.user)
        response = self.post(self.answers)
        self.assertEqual(response.json()["correct"], 1)
        self.assertFalse(response.json()["coding_results"][0]["passed"])

    @patch("learning.lesson_progress_views.grade_source", side_effect=GraderUnavailable("offline"))
    def test_grader_offline_does_not_finish_quiz(self, remote):
        self.client.force_login(self.user)
        self.assertEqual(self.post(self.answers).status_code, 503)
        self.assertFalse(QuizCompletion.objects.filter(user=self.user, quiz=self.quiz).exists())

    @patch("learning.lesson_progress_views.grade_source")
    def test_unanswered_and_anonymous(self, remote):
        self.assertEqual(self.post(self.answers).status_code, 401)
        self.client.force_login(self.user)
        blank = self.post({})
        self.assertEqual(blank.status_code, 200)
        self.assertEqual(blank.json()["correct"], 0)
        self.assertEqual(blank.json()["unanswered"], 2)
        self.assertEqual(blank.json()["coding_total"], 1)
        self.assertTrue(blank.json()["coding_results"][0]["skipped"])
        for value in (None, " ", "# Write your code here"):
            partial = self.post({**self.answers, str(self.coding.pk): value})
            self.assertEqual(partial.status_code, 200)
            self.assertEqual(partial.json()["correct"], 1)
            self.assertEqual(partial.json()["unanswered"], 1)
        self.assertEqual(self.post({"99999999": None}).status_code, 400)
        self.assertEqual(self.post({str(self.coding.pk): 123}).status_code, 400)
        remote.assert_not_called()

    @patch("learning.lesson_progress_views.grade_source", return_value=True)
    def test_coding_only_with_unanswered_mc(self, remote):
        self.client.force_login(self.user)
        partial = self.post({str(self.coding.pk): "def f(): return 4"})
        self.assertEqual(partial.status_code, 200)
        self.assertEqual(partial.json()["correct"], 1)
        self.assertEqual(partial.json()["unanswered"], 1)
        remote.assert_called_once()

    @patch("learning.lesson_progress_views.grade_source")
    def test_named_starter_is_public_but_unchanged_starter_skips(self, remote):
        self.coding.prompt = "Write text_files(directory) returning a sorted list of immediate .txt file names, not directories."
        self.coding.save()
        starter = self.client.get(self.url).json()["questions"][1]["starter_code"]
        self.assertIn("def text_files(directory):", starter)
        self.assertIn("pass", starter)
        self.client.force_login(self.user)
        result = self.post({str(self.coding.pk): starter})
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.json()["unanswered"], 2)
        remote.assert_not_called()


class RunnerClientTests(TestCase):
    @patch.dict("os.environ", {"JUDGE0_URL": ""})
    @patch("learning.code_grader.urllib.request.urlopen")
    def test_unconfigured_runner_fails_closed(self, urlopen):
        from .code_grader import grade_source
        with self.assertRaises(GraderUnavailable):
            grade_source("print('test')", "assert True")
        urlopen.assert_not_called()

    @patch.dict("os.environ", {"JUDGE0_URL": "https://runner.example", "JUDGE0_PYTHON_LANGUAGE_ID": "71"})
    @patch("learning.code_grader.urllib.request.urlopen")
    def test_runner_limits_and_status(self, urlopen):
        from .code_grader import grade_source
        response = urlopen.return_value.__enter__.return_value
        response.read.return_value = b'{"status":{"id":3}}'
        self.assertTrue(grade_source("def f(): return 4", "assert f() == 4"))
        payload = json.loads(urlopen.call_args.args[0].data)
        self.assertFalse(payload["enable_network"])
        self.assertLessEqual(payload["cpu_time_limit"], 2)
        self.assertLessEqual(payload["memory_limit"], 128000)
        response.read.return_value = b'{"status":{"id":4}}'
        self.assertFalse(grade_source("def f(): return 0", "assert f() == 4"))
