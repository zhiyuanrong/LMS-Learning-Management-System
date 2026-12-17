import json

from django.db import transaction
from django.http import JsonResponse
from django.utils import timezone
from django.shortcuts import get_object_or_404
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_http_methods

from .models import Lesson, LessonProgress, Quiz, QuizCompletion, StudyDay


@never_cache
@require_GET
def lesson_status(request, lesson_id):
    lesson = get_object_or_404(Lesson, pk=lesson_id)
    section_ids = set()
    quiz_finished = False
    if request.user.is_authenticated:
        section_ids = set(
            LessonProgress.objects.filter(user=request.user, section__lesson=lesson)
            .values_list("section_id", flat=True)
        )
        quiz_finished = QuizCompletion.objects.filter(user=request.user, quiz__lesson=lesson).exists()

    total = lesson.sections.count()
    # Sections share the first 90%; the quiz completion is the final milestone.
    percent = 100 if quiz_finished else 90 * len(section_ids) // total if total else 0
    return JsonResponse({
        "completed_section_ids": sorted(section_ids),
        "section_total": total,
        "quiz_finished": quiz_finished,
        "percent": percent,
    })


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
        return JsonResponse({
            "id": quiz.pk,
            "title": quiz.title,
            "course_id": quiz.lesson.course_id,
            "signed_in": request.user.is_authenticated,
            "questions": [
                {"id": question.pk, "prompt": question.prompt, "choices": [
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
    if not isinstance(answers, dict) or answers.keys() != {str(question.pk) for question in questions}:
        return JsonResponse({"error": "Answer every question before submitting."}, status=400)

    correct = 0
    for question in questions:
        choice_id = answers[str(question.pk)]
        choices = {str(choice.pk): choice for choice in question.choices.all()}
        if not isinstance(choice_id, str) or choice_id not in choices:
            return JsonResponse({"error": "Choose a valid answer for each question."}, status=400)
        correct += choices[choice_id].is_correct

    with transaction.atomic():
        QuizCompletion.objects.get_or_create(user=request.user, quiz=quiz)
        StudyDay.objects.get_or_create(user=request.user, study_date=timezone.localdate())
    return JsonResponse({"correct": correct, "total": len(questions)})
