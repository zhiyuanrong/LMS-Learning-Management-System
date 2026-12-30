import json

from django.contrib.auth import get_user_model
from django.db import transaction
from django.http import JsonResponse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST

from .models import LessonProgress, QuizCompletion, QuizGradingJob, StudyDay
from .quiz_queue import enqueue_lock


@never_cache
@require_POST
def reset_learning_progress(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Sign in to reset your learning progress."}, status=401)

    try:
        payload = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        payload = None
    if not isinstance(payload, dict) or payload.get("confirmation") != "RESET":
        return JsonResponse({"error": "Type RESET to confirm."}, status=400)

    user_id = request.user.pk
    with transaction.atomic():
        # Use the quiz admission lock so a new submit cannot race with the reset.
        enqueue_lock()
        jobs = QuizGradingJob.objects.filter(user_id=user_id)
        # The worker locks a job before recording completion. Lock jobs before
        # locking the user, avoiding a worker/reset deadlock and preserving the
        # global single-running-job constraint while a grader call is in flight.
        statuses = list(jobs.select_for_update().order_by("pk").values_list("status", flat=True))
        if "running" in statuses:
            return JsonResponse({
                "error": "A quiz is currently being graded. Wait for it to finish, then reset your progress.",
                "code": "grading_in_progress",
            }, status=409)

        get_user_model().objects.select_for_update().get(pk=user_id)
        # Queued jobs are locked above, so they cannot be claimed while deleted.
        # Removing terminal jobs also prevents stale quiz results from reopening.
        jobs.delete()
        QuizCompletion.objects.filter(user_id=user_id).delete()
        LessonProgress.objects.filter(user_id=user_id).delete()
        StudyDay.objects.filter(user_id=user_id).delete()

    return JsonResponse({"reset": True})
