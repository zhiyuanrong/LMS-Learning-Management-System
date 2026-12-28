import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.db import close_old_connections
from django.test import Client, TestCase, TransactionTestCase, skipUnlessDBFeature
from django.urls import reverse
from django.utils import timezone

from .code_grader import GraderUnavailable
from .models import Course, Lesson, Questions, Quiz, QuizCompletion, QuizGradingJob
from .quiz_queue import claim_job, finish_job, run_one


def fixture():
    users = [get_user_model().objects.create_user(username=f"queue-student-{i}") for i in range(2)]
    course = Course.objects.create(course_code="ICS 31", course_name="Python")
    quiz = Quiz.objects.create(lesson=Lesson.objects.create(course=course, lesson_name="Queue"), title="Quiz")
    coding = Questions.objects.create(quiz=quiz, kind="coding", prompt="Write f()", test_code="assert f() == 4")
    return users, quiz, {str(coding.pk): "def f(): return 4"}


class QueueTests(TestCase):
    def setUp(self):
        self.users, self.quiz, self.answers = fixture()
        self.url = reverse("lesson-quiz", args=[self.quiz.pk])
        self.client.force_login(self.users[0])

    def submit(self, request_id=None):
        return self.client.post(self.url, self.answers, content_type="application/json",
                                HTTP_X_QUIZ_REQUEST_ID=str(request_id or uuid.uuid4()))

    @patch("learning.quiz_queue.grade_source", return_value=True)
    def test_two_users_queue_and_finish_independently(self, grader):
        first = self.submit()
        self.assertEqual(first.status_code, 202)
        first_id = first.json()["grading_job"]["id"]
        self.assertEqual(self.client.get(self.url).json()["grading_job"]["id"], first_id)
        self.client.force_login(self.users[1])
        second = self.submit()
        self.assertEqual(second.status_code, 202)
        second_id = second.json()["grading_job"]["id"]
        self.assertNotEqual(first_id, second_id)
        self.assertEqual(self.client.get(reverse("quiz-job-status", args=[self.quiz.pk, first_id])).status_code, 404)
        grader.assert_not_called()
        self.assertEqual(QuizCompletion.objects.count(), 0)
        self.assertTrue(run_one())
        self.assertEqual(QuizGradingJob.objects.get(pk=first_id).status, "completed")
        self.assertEqual(QuizGradingJob.objects.get(pk=second_id).status, "queued")
        self.assertTrue(run_one())
        status = self.client.get(reverse("quiz-job-status", args=[self.quiz.pk, second_id])).json()
        self.assertEqual(status["result"]["correct"], 1)
        self.assertNotIn("test_code", str(status))
        self.assertEqual(QuizCompletion.objects.count(), 2)
        self.assertEqual(grader.call_count, 2)
        self.assertFalse(QuizGradingJob.objects.exclude(work=[]).exists())

    @patch("learning.quiz_queue.grade_source", return_value=True)
    def test_duplicate_requests_share_job_even_after_completion(self, grader):
        request_id = uuid.uuid4()
        first = self.submit(request_id).json()["grading_job"]
        for duplicate in (self.submit(request_id), self.submit()):
            self.assertEqual(duplicate.json()["grading_job"]["id"], first["id"])
        self.assertTrue(run_one())
        self.assertEqual(self.submit(request_id).json()["grading_job"]["status"], "completed")
        self.assertEqual(QuizGradingJob.objects.count(), 1)
        self.assertEqual(grader.call_count, 1)

    @patch("learning.quiz_queue.grade_source", side_effect=[True, False])
    def test_question_results_are_graded_sequentially(self, grader):
        other = Questions.objects.create(quiz=self.quiz, kind="coding", prompt="Write g()",
                                         test_code="assert g() == 8", position=2)
        self.answers[str(other.pk)] = "def g(): return 0"
        job_id = self.submit().json()["grading_job"]["id"]
        self.assertTrue(run_one())
        self.assertEqual([call.args for call in grader.call_args_list],
                         [("def f(): return 4", "assert f() == 4"),
                          ("def g(): return 0", "assert g() == 8")])
        result = self.client.get(reverse("quiz-job-status", args=[self.quiz.pk, job_id])).json()["result"]
        self.assertEqual(result["coding_correct"], 1)

    def test_immediate_response_id_is_idempotent(self):
        key = str(uuid.uuid4())
        first = self.client.post(self.url, {}, content_type="application/json", HTTP_X_QUIZ_REQUEST_ID=key)
        self.assertEqual(first.status_code, 200)
        again = self.client.post(self.url, {}, content_type="application/json", HTTP_X_QUIZ_REQUEST_ID=key)
        self.assertEqual(again.json()["grading_job"]["result"], first.json())
        self.assertEqual(QuizGradingJob.objects.count(), 1)

    @patch("learning.quiz_queue.grade_source", side_effect=GraderUnavailable("offline"))
    def test_retry_limit_preserves_score_and_restores_answers(self, grader):
        self.client.post(self.url, {}, content_type="application/json")
        job_id = self.submit().json()["grading_job"]["id"]
        for _ in range(3):
            self.assertTrue(run_one())
            QuizGradingJob.objects.filter(pk=job_id).update(available_at=timezone.now())
        state = self.client.get(reverse("quiz-job-status", args=[self.quiz.pk, job_id])).json()
        self.assertEqual(state["status"], "failed")
        self.assertEqual(state["answers"], self.answers)
        self.assertEqual(QuizCompletion.objects.get().score_correct, 0)
        self.assertEqual(QuizGradingJob.objects.get(pk=job_id).work, [])
        self.assertEqual(self.submit().status_code, 202)

    def test_crash_recovery_fences_old_worker_and_global_slot(self):
        self.submit()
        self.client.force_login(self.users[1])
        self.submit()
        old = claim_job()
        self.assertIsNotNone(old)
        self.assertIsNone(claim_job())
        QuizGradingJob.objects.filter(pk=old.pk).update(lease_until=timezone.now() - timedelta(seconds=1))
        recovered = claim_job()
        self.assertIsNotNone(recovered)
        self.assertFalse(finish_job(old, old.review))
        self.assertEqual(QuizCompletion.objects.count(), 0)
        self.assertIsNone(claim_job())
        self.assertTrue(finish_job(recovered))

    @patch("learning.lesson_progress_views.MAX_PENDING", 1)
    def test_queue_capacity_returns_429(self):
        self.submit()
        self.client.force_login(self.users[1])
        self.assertEqual(self.submit().status_code, 429)
        self.assertEqual(QuizGradingJob.objects.count(), 1)


class PostgresConcurrencyTests(TransactionTestCase):
    @skipUnlessDBFeature("has_select_for_update_skip_locked")
    def test_concurrent_clients_and_consumers(self):
        users, quiz, answers = fixture()

        def submit(user):
            close_old_connections()
            try:
                client = Client()
                client.force_login(user)
                return client.post(reverse("lesson-quiz", args=[quiz.pk]), answers,
                                   content_type="application/json").status_code
            finally:
                close_old_connections()

        def claim(_):
            close_old_connections()
            try:
                job = claim_job()
                return job.pk if job else None
            finally:
                close_old_connections()

        with ThreadPoolExecutor(max_workers=2) as pool:
            self.assertEqual(list(pool.map(submit, users)), [202, 202])
            # Same student submitting again concurrently must reuse the existing job.
            self.assertEqual(list(pool.map(submit, [users[0], users[0]])), [202, 202])
            claims = list(pool.map(claim, range(2)))
        self.assertEqual(len([job for job in claims if job is not None]), 1)
        self.assertEqual(QuizGradingJob.objects.filter(status="running").count(), 1)
        self.assertEqual(QuizGradingJob.objects.filter(status="queued").count(), 1)
