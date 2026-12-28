import json
from concurrent.futures import ThreadPoolExecutor

from django.core.cache import cache

from django.db import transaction
from django.db.models import Count, Exists, OuterRef, Value
from django.http import JsonResponse
from django.utils import timezone
from django.shortcuts import get_object_or_404
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_POST, require_http_methods

from .code_grader import MAX_CODE_LENGTH, GraderUnavailable, grade_source
from .quiz_starters import starter_for
from .quiz_explanations import explanation_for
from .models import Lesson, LessonProgress, Quiz, QuizCompletion, StudyDay


@never_cache
@require_GET
def lesson_status(request, lesson_id):
    user = request.user
    completion = (
        Exists(QuizCompletion.objects.filter(user=user, quiz__lesson_id=OuterRef("pk")))
        if user.is_authenticated else Value(False)
    )
    lesson = get_object_or_404(
        Lesson.objects.annotate(section_total=Count("sections"), quiz_finished=completion),
        pk=lesson_id,
    )
    section_ids = set()
    if user.is_authenticated:
        section_ids = set(
            LessonProgress.objects.filter(user=user, section__lesson=lesson)
            .values_list("section_id", flat=True)
        )
    quiz_finished = lesson.quiz_finished
    total = lesson.section_total
    if quiz_finished:
        section_ids = set(lesson.sections.values_list("pk", flat=True))
    # Sections share the first 90%; the quiz completion is the final milestone.
    percent = 100 if quiz_finished else 90 * len(section_ids) // total if total else 0
    return JsonResponse({
        "completed_section_ids": sorted(section_ids),
        "section_total": total,
        "quiz_finished": quiz_finished,
        "percent": percent,
    })


def record_study_day(user):
    return StudyDay.objects.get_or_create(user=user, study_date=timezone.localdate())


@never_cache
@require_POST
def record_lesson_reading(request, lesson_id):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Sign in to record reading activity."}, status=401)
    lesson = get_object_or_404(Lesson, pk=lesson_id)
    if not lesson.sections.exists():
        return JsonResponse({"error": "This lesson has no reading content."}, status=400)
    _, created = record_study_day(request.user)
    return JsonResponse({"recorded": True, "new_study_day": created})


@never_cache
@require_GET
def recent_lessons(request):
    if not request.user.is_authenticated:
        return JsonResponse({"lessons": []})

    completions = (
        QuizCompletion.objects.filter(user=request.user)
        .select_related("quiz__lesson__course")
        .order_by("-completed_at", "-pk")[:3]
    )
    return JsonResponse({"lessons": [
        {
            "id": completion.quiz.lesson_id,
            "name": completion.quiz.lesson.lesson_name,
            "course_id": completion.quiz.lesson.course_id,
            "course_code": completion.quiz.lesson.course.course_code,
            "completed_at": completion.completed_at,
        }
        for completion in completions
    ]})


@never_cache
@require_http_methods(["GET", "POST"])
def lesson_quiz(request, quiz_id):
    quiz = get_object_or_404(
        Quiz.objects.select_related("lesson").prefetch_related("quiz_questions__choices"), pk=quiz_id
    )
    questions = list(quiz.quiz_questions.all())
    if request.method == "GET":
        completion = (QuizCompletion.objects.filter(user=request.user, quiz=quiz).first()
                      if request.user.is_authenticated else None)
        latest_attempt = None
        if completion is not None:
            latest_attempt = completion.latest_review or {
                "correct": completion.score_correct, "total": completion.score_total,
            }
        return JsonResponse({
            "id": quiz.pk,
            "title": quiz.title,
            "course_id": quiz.lesson.course_id,
            "signed_in": request.user.is_authenticated,
            "latest_attempt": latest_attempt,
            "questions": [
                {"id": question.pk, "prompt": question.prompt, "kind": question.kind,
                 "starter_code": starter_for(question.prompt) if question.kind == "coding" else "", "choices": [
                    {"id": choice.pk, "prompt": choice.prompt} for choice in question.choices.all()
                ]}
                for question in questions
            ],
        })

    if not request.user.is_authenticated:
        return JsonResponse({"error": "Sign in to submit this quiz."}, status=401)
    try:
        answers = json.loads(request.body)
    except (UnicodeDecodeError, json.JSONDecodeError):
        answers = None
    if not questions:
        return JsonResponse({"error": "This quiz has no questions yet."}, status=400)
    if not isinstance(answers, dict) or not answers.keys() <= {str(question.pk) for question in questions}:
        return JsonResponse({"error": "Invalid quiz answers."}, status=400)

    correct = 0
    multiple_choice_total = 0
    coding_jobs = []
    coding_results = []
    skipped = 0
    for question in questions:
        answer = answers.get(str(question.pk))
        if answer is not None and not isinstance(answer, str):
            return JsonResponse({"error": "Invalid quiz answer."}, status=400)
        blank = answer is None or not answer.strip()
        if question.kind == "coding":
            if blank or answer.strip() == starter_for(question.prompt).strip():
                skipped += 1
                coding_results.append({"id": question.pk, "passed": False, "skipped": True})
                continue
            if len(answer) > MAX_CODE_LENGTH:
                return JsonResponse({"error": "Code must be at most 12,000 characters."}, status=400)
            if not question.test_code:
                return JsonResponse({"error": "A coding question is not configured."}, status=503)
            coding_jobs.append((question.pk, answer, question.test_code))
            continue

        multiple_choice_total += 1
        if blank:
            skipped += 1
            continue
        choices = {str(choice.pk): choice for choice in question.choices.all()}
        if answer not in choices:
            return JsonResponse({"error": "Choose a valid multiple-choice answer."}, status=400)
        correct += choices[answer].is_correct

    if coding_jobs:
        # Use a shared cache in production; keep one submission per user in flight.
        lock_key = f"quiz-grade:{request.user.pk}"
        if not cache.add(lock_key, 1, timeout=30):
            return JsonResponse({"error": "Please wait before submitting another quiz."}, status=429)
        try:
            with ThreadPoolExecutor(max_workers=3) as executor:
                futures = [(qid, executor.submit(grade_source, source, tests))
                           for qid, source, tests in coding_jobs]
                coding_results.extend({"id": qid, "passed": future.result(), "skipped": False} for qid, future in futures)
        except GraderUnavailable as exc:
            return JsonResponse({"error": str(exc)}, status=503)
        finally:
            cache.delete(lock_key)

    ordered_ids = {q.pk: i for i, q in enumerate(questions)}
    coding_results.sort(key=lambda result: ordered_ids[result["id"]])
    coding_correct = sum(item["passed"] for item in coding_results)
    coding_by_id = {item["id"]: item for item in coding_results}
    question_results = []
    for question in questions:
        answer = answers.get(str(question.pk))
        if question.kind == "coding":
            item = coding_by_id[question.pk]
            status = "unanswered" if item["skipped"] else "correct" if item["passed"] else "incorrect"
            question_results.append({
                "id": question.pk, "status": status,
                "submitted_code": None if item["skipped"] else answer,
            })
        else:
            choices = list(question.choices.all())
            correct_choices = [choice for choice in choices if choice.is_correct]
            selected = next((choice for choice in choices if str(choice.pk) == answer), None)
            status = "unanswered" if selected is None else "correct" if selected.is_correct else "incorrect"
            question_results.append({
                "id": question.pk, "status": status,
                "selected_choice_id": selected.pk if selected else None,
                "correct_choice_ids": [choice.pk for choice in correct_choices],
                "explanation": explanation_for(question.prompt, [choice.prompt for choice in correct_choices]),
            })

    result = {"correct": correct + coding_correct, "total": len(questions), "unanswered": skipped,
              "question_results": question_results}
    if coding_results:
        result.update(mc_correct=correct, mc_total=multiple_choice_total,
                      coding_correct=coding_correct, coding_total=len(coding_results),
                      coding_results=coding_results)
    with transaction.atomic():
        QuizCompletion.objects.update_or_create(
            user=request.user, quiz=quiz,
            defaults={
                "score_correct": result["correct"],
                "score_total": result["total"],
                "graded_at": timezone.now(),
                "latest_review": result,
            },
        )
        if skipped < len(questions):
            record_study_day(request.user)
    return JsonResponse(result)
