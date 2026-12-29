import json
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .code_grader import GraderUnavailable
from .models import Choice, Course, Lesson, Questions, Quiz, QuizCompletion, QuizGradingJob
from .quiz_queue import run_one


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

    def finish(self, response):
        self.assertEqual(response.status_code, 202)
        job_id = response.json()["grading_job"]["id"]
        self.assertTrue(run_one())
        job = self.client.get(reverse("quiz-job-status", args=[self.quiz.pk, job_id])).json()
        self.assertEqual(job["status"], "completed")
        return job["result"]

    def test_public_api_does_not_leak_solutions(self):
        response = self.client.get(self.url)
        question = response.json()["questions"][1]
        self.assertEqual(question["kind"], "coding")
        self.assertNotIn("test_code", question)
        self.assertNotIn("reference_solution", question)

    @patch("learning.quiz_queue.grade_source", return_value=True)
    def test_mixed_quiz_scores(self, remote):
        self.client.force_login(self.user)
        result = self.finish(self.post(self.answers))
        self.assertEqual(result["correct"], 2)
        self.assertEqual(result["coding_correct"], 1)
        remote.assert_called_once_with("def f(): return 4", "assert f() == 4")
        self.assertTrue(QuizCompletion.objects.filter(user=self.user, quiz=self.quiz).exists())

    @patch("learning.quiz_queue.grade_source", return_value=False)
    def test_wrong_code_not_accepted(self, remote):
        self.client.force_login(self.user)
        result = self.finish(self.post(self.answers))
        self.assertEqual(result["correct"], 1)
        self.assertFalse(result["coding_results"][0]["passed"])

    @patch("learning.quiz_queue.grade_source", side_effect=GraderUnavailable("offline"))
    def test_grader_offline_does_not_finish_quiz(self, remote):
        self.client.force_login(self.user)
        self.assertEqual(self.post(self.answers).status_code, 202)
        self.assertTrue(run_one())
        self.assertEqual(QuizGradingJob.objects.get().status, "queued")
        self.assertFalse(QuizCompletion.objects.filter(user=self.user, quiz=self.quiz).exists())

    @patch("learning.quiz_queue.grade_source")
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

    @patch("learning.quiz_queue.grade_source", return_value=True)
    def test_coding_only_with_unanswered_mc(self, remote):
        self.client.force_login(self.user)
        result = self.finish(self.post({str(self.coding.pk): "def f(): return 4"}))
        self.assertEqual(result["correct"], 1)
        self.assertEqual(result["unanswered"], 1)
        remote.assert_called_once()

    @patch("learning.quiz_queue.grade_source")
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

    @patch.dict("os.environ", {"LMS_DOCKER_GRADER_URL": "http://127.0.0.1:8765",
                               "LMS_GRADER_TOKEN": "a" * 64})
    @patch("learning.code_grader.urllib.request.urlopen")
    def test_docker_worker_authentication_and_response(self, urlopen):
        from .code_grader import grade_source
        response = urlopen.return_value.__enter__.return_value
        response.read.return_value = b'{"passed":true}'
        self.assertTrue(grade_source("def f(): return 4", "assert f() == 4"))
        request = urlopen.call_args.args[0]
        self.assertEqual(request.full_url, "http://127.0.0.1:8765/grade")
        self.assertEqual(request.get_header("Authorization"), "Bearer " + "a" * 64)
        self.assertIn("assert f() == 4", json.loads(request.data)["program"])
        response.read.return_value = b'{"passed":false}'
        self.assertFalse(grade_source("def f(): return 0", "assert f() == 4"))
        response.read.return_value = b'{"passed":"true"}'
        with self.assertRaises(GraderUnavailable):
            grade_source("print(1)", "assert True")

    @patch.dict("os.environ", {"LMS_DOCKER_GRADER_URL": "http://127.0.0.1:8765",
                               "LMS_GRADER_TOKEN": ""})
    @patch("learning.code_grader.urllib.request.urlopen")
    def test_docker_fails_closed_without_token(self, urlopen):
        from .code_grader import grade_source
        with self.assertRaises(GraderUnavailable):
            grade_source("print(1)", "assert True")
        urlopen.assert_not_called()


class QuizReviewTests(TestCase):
    setUp = MixedQuizTests.setUp
    post = MixedQuizTests.post
    finish = MixedQuizTests.finish
    @patch("learning.quiz_queue.grade_source", return_value=False)
    def test_review_contains_every_question_and_no_hidden_tests(self, remote):
        self.client.force_login(self.user)
        review = self.finish(self.post(self.answers))["question_results"]
        self.assertEqual(len(review), 2)
        self.assertEqual(review[0]["status"], "correct")
        self.assertEqual(review[0]["selected_choice_id"], self.choice.pk)
        self.assertEqual(review[0]["correct_choice_ids"], [self.choice.pk])
        self.assertEqual(review[1]["status"], "incorrect")
        self.assertEqual(review[1]["submitted_code"], self.answers[str(self.coding.pk)])
        self.assertNotIn("test_code", review[1])
        self.assertNotIn("reference_solution", review[1])

    @patch("learning.quiz_queue.grade_source")
    def test_review_wrong_choice_and_skipped_code(self, remote):
        wrong = Choice.objects.create(question=self.choice.question, position=2, prompt="5", is_correct=False)
        self.client.force_login(self.user)
        response = self.post({str(self.choice.question_id): str(wrong.pk)})
        review = response.json()["question_results"]
        self.assertEqual(review[0]["status"], "incorrect")
        self.assertEqual(review[0]["selected_choice_id"], wrong.pk)
        self.assertEqual(review[0]["correct_choice_ids"], [self.choice.pk])
        self.assertEqual(review[1]["status"], "unanswered")
        self.assertIsNone(review[1]["submitted_code"])
        remote.assert_not_called()


    @patch("learning.quiz_queue.grade_source", return_value=True)
    def test_sample_solutions_only_after_completed_attempt(self, remote):
        self.client.force_login(self.user)
        initial = self.client.get(self.url).json()
        self.assertIsNone(initial["latest_attempt"])
        self.assertNotIn("sample_solutions", initial)
        response = self.post(self.answers)
        job = response.json()["grading_job"]
        self.assertNotIn("result", job)
        self.assertNotIn("sample_solutions", job)
        run_one()
        result = self.client.get(reverse("quiz-job-status", args=[self.quiz.pk, job["id"]])).json()["result"]
        expected = {str(self.coding.pk): self.coding.reference_solution}
        self.assertEqual(result["sample_solutions"], expected)
        self.assertNotIn("test_code", json.dumps(result))
        self.assertEqual(self.client.get(self.url).json()["latest_attempt"]["sample_solutions"], expected)
        self.client.force_login(get_user_model().objects.create_user(username="other_student"))
        self.assertIsNone(self.client.get(self.url).json()["latest_attempt"])
        self.assertEqual(self.client.get(reverse("quiz-job-status", args=[self.quiz.pk, job["id"]])).status_code, 404)

    def test_skipped_coding_and_legacy_scores_include_examples(self):
        self.client.force_login(self.user)
        expected = {str(self.coding.pk): self.coding.reference_solution}
        self.assertEqual(self.post({}).json()["sample_solutions"], expected)
        completion = QuizCompletion.objects.get(user=self.user, quiz=self.quiz)
        completion.latest_review = None
        completion.save(update_fields=["latest_review"])
        attempt = self.client.get(self.url).json()["latest_attempt"]
        self.assertEqual(attempt["sample_solutions"], expected)
        self.assertNotIn("question_results", attempt)

    def test_explanation_only_in_graded_response(self):
        question = self.choice.question
        question.prompt = "What is 17 // 5?"
        question.save()
        self.choice.prompt = "3"
        self.choice.save()
        data = self.client.get(self.url).json()
        self.assertNotIn("explanation", data["questions"][0])
        self.assertNotIn("correct_choice_ids", data["questions"][0])
        self.client.force_login(self.user)
        review = self.post({str(question.pk): str(self.choice.pk)}).json()["question_results"]
        self.assertIn("rounded down", review[0]["explanation"])

    def test_all_seeded_mc_questions_have_matching_explanations(self):
        from pathlib import Path
        from .quiz_explanations import explanation_for, explanations
        bank = json.loads((Path(__file__).parent / "course_content" / "lesson_quizzes.json").read_text())
        count = 0
        for lessons in bank.values():
            for questions in lessons.values():
                for question in questions:
                    if question["kind"] == "mc":
                        correct = question["choices"][question["correct"] - 1]
                        self.assertTrue(explanation_for(question["prompt"], [correct]), question["prompt"])
                        self.assertFalse(explanation_for(question["prompt"], ["edited answer"]))
                        count += 1
        self.assertEqual(count, 200)
        self.assertEqual(len(explanations()), 200)


class CodingSolutionExplanationTests(TestCase):
    def test_all_coding_answers_have_explanations_for_the_exact_solution(self):
        from pathlib import Path
        from .quiz_explanations import coding_explanation_for
        bank = json.loads((Path(__file__).parent / "course_content" / "lesson_quizzes.json").read_text())
        count = 0
        for lessons in bank.values():
            for questions in lessons.values():
                for question in questions:
                    if question["kind"] == "coding":
                        count += 1
                        self.assertTrue(coding_explanation_for(question["prompt"], question["solution"]))
                        self.assertFalse(coding_explanation_for(question["prompt"], question["solution"] + "\n# edited"))
        self.assertEqual(count, 75)
