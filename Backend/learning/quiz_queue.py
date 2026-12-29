"""PostgreSQL-backed quiz job queue. No network I/O inside a transaction."""
import logging
import uuid
from datetime import timedelta

from django.db import IntegrityError, connection, transaction
from django.utils import timezone

from .code_grader import GraderUnavailable, grade_source
from .quiz_explanations import coding_explanation_for
from .models import Questions, QuizCompletion, QuizGradingJob, StudyDay

logger = logging.getLogger(__name__)
ACTIVE = ("queued", "running")
MAX_PENDING = 100
MAX_ATTEMPTS = 3
# 10 coding questions * 25 second request timeout, plus startup margin.
LEASE = timedelta(minutes=10)


def save_completion(user_id, quiz_id, review):
    QuizCompletion.objects.update_or_create(
        user_id=user_id, quiz_id=quiz_id,
        defaults={"score_correct": review["correct"], "score_total": review["total"],
                  "graded_at": timezone.now(), "latest_review": review},
    )
    if review["unanswered"] < review["total"]:
        StudyDay.objects.get_or_create(user_id=user_id, study_date=timezone.localdate())


def with_sample_solutions(review, questions):
    """Attach public example answers only to an owned completed attempt.

    Do not include grader tests or modify the stored score/review snapshot.
    """
    coding = [question for question in questions
              if question.kind == "coding" and question.reference_solution.strip()]
    if not coding:
        return review
    return {
        **review,
        "sample_solutions": {str(question.pk): question.reference_solution for question in coding},
        "sample_solution_explanations": {
            str(question.pk): coding_explanation_for(question.prompt, question.reference_solution)
            for question in coding
        },
    }


def serialize_job(job):
    data = {"id": job.pk, "status": job.status}
    if job.status == "completed":
        data["result"] = with_sample_solutions(job.review, Questions.objects.filter(quiz_id=job.quiz_id))
    elif job.status == "failed":
        data["error"] = "The grading service could not finish. Your previous score was preserved. Please retry."
        # Restore the student's own draft, never hidden test code or correct choices.
        data["answers"] = {
            str(item["id"]): str(item.get("selected_choice_id") if item.get("selected_choice_id") is not None
                                 else item.get("submitted_code"))
            for item in job.review["question_results"]
            if item.get("selected_choice_id") is not None or item.get("submitted_code") is not None
        }
    return data


def enqueue_lock():
    # Serialize only the short admission transaction, not actual grading.
    # SQLite's single writer serializes development writes; production is PostgreSQL.
    if connection.vendor == "postgresql":
        with connection.cursor() as cursor:
            cursor.execute("SELECT pg_advisory_xact_lock(%s)", [999310033])


def claim_job():
    now = timezone.now()
    try:
        with transaction.atomic():
            locked = QuizGradingJob.objects.select_for_update(
                skip_locked=connection.features.has_select_for_update_skip_locked)
            # A crashed process can leave a running job behind. Recover only after its lease.
            expired = locked.filter(status="running", lease_until__lte=now).first()
            if expired:
                expired.status = "failed" if expired.attempts >= MAX_ATTEMPTS else "queued"
                expired.lease_token = None
                expired.lease_until = None
                expired.available_at = now
                if expired.status == "failed":
                    expired.work = []
                expired.save()
            if QuizGradingJob.objects.filter(status="running").exists():
                return None
            job = locked.filter(status="queued", available_at__lte=now).order_by("available_at", "pk").first()
            if not job:
                return None
            job.status = "running"
            job.attempts += 1
            job.lease_token = uuid.uuid4()
            job.lease_until = now + LEASE
            job.save(update_fields=["status", "attempts", "lease_token", "lease_until", "updated_at"])
            return job
    except IntegrityError:
        # Another worker won the global running-slot constraint.
        return None


def finish_job(job, review=None):
    with transaction.atomic():
        current = QuizGradingJob.objects.select_for_update().filter(
            pk=job.pk, status="running", lease_token=job.lease_token).first()
        if current is None or current.lease_until <= timezone.now():
            return False  # stale worker: must not overwrite a newer attempt
        current.lease_token = None
        current.lease_until = None
        if review is None:
            current.status = "failed" if current.attempts >= MAX_ATTEMPTS else "queued"
            current.available_at = timezone.now() + timedelta(seconds=5 * 3 ** (current.attempts - 1))
            if current.status == "failed":
                current.work = []
        else:
            save_completion(current.user_id, current.quiz_id, review)
            current.status = "completed"
            current.review = review
            current.work = []
        current.save()
        return True


def run_one():
    job = claim_job()
    if not job:
        return False
    try:
        review = job.review
        by_id = {item["id"]: item for item in review["coding_results"]}
        statuses = {item["id"]: item for item in review["question_results"]}
        for question_id, source, tests in job.work:
            passed = grade_source(source, tests)
            by_id[question_id]["passed"] = passed
            statuses[question_id]["status"] = "correct" if passed else "incorrect"
        review["coding_correct"] = sum(item["passed"] for item in by_id.values())
        review["correct"] = review["mc_correct"] + review["coding_correct"]
    except GraderUnavailable:
        logger.warning("Grader unavailable for job %s (attempt %s)", job.pk, job.attempts)
        finish_job(job)
    else:
        finish_job(job, review)
    return True
