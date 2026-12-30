from datetime import timedelta

from accounts.models import ProfilePicture

from django.shortcuts import get_object_or_404
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.http import require_GET
from .models import Course, Lesson, LessonProgress, LessonSection, Quiz, QuizCompletion, StudyDay
from django.db.models import Avg, Prefetch, Count, F, OuterRef, Q, Subquery, Value
from django.db.models.functions import Coalesce, Lower, Replace
from django.views.decorators.cache import never_cache


ICS31_COURSE_FILTER = (
    Q(lesson__course__course_code__iexact="ICS31")
    | Q(lesson__course__course_code__iexact="ICS 31")
)


@require_GET
def course_list(request):
    normalized_code = Lower(Replace("course_code", Value(" "), Value("")))
    courses = Course.objects.order_by(normalized_code, "id").values(
        "id", "course_code", "course_name"
    )
    return JsonResponse({"courses": list(courses)})


@require_GET
def course_detail(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    if request.GET.get("outline") == "1":
        # The catalog needs only lesson titles and quiz links, never section text.
        rows = list(course.lessons.order_by("id").values(
            "id", "lesson_name", "quiz__id", "quiz__title"
        ))
        return JsonResponse({
            "id": course.pk,
            "course_code": course.course_code,
            "course_name": course.course_name,
            "lessons": [{"id": row["id"], "lesson_name": row["lesson_name"]} for row in rows],
            "quizzes": [{"id": row["quiz__id"], "title": row["quiz__title"]}
                        for row in rows if row["quiz__id"] is not None],
        })

    lessons = course.lessons.order_by("id").prefetch_related(
        Prefetch("sections", queryset=LessonSection.objects.order_by("position", "id"))
    )
    return JsonResponse({
        "id": course.pk,
        "course_code": course.course_code,
        "course_name": course.course_name,
        "quizzes": list(
            Quiz.objects.filter(lesson__course=course)
            .order_by("lesson_id", "id")
            .values("id", "title")
        ),
        "lessons": [
            {
                "id": lesson.pk,
                "lesson_name": lesson.lesson_name,
                "sections": [
                    {"id": section.pk, "title": section.title, "text": section.text}
                    for section in lesson.sections.all()
                ],
            }
            for lesson in lessons
        ],
    })



@require_GET
def lesson_detail(request, course_id, lesson_id):
    # Scope the lesson to the requested course and calculate its original position.
    earlier = (Lesson.objects.filter(course_id=OuterRef("course_id"), pk__lt=OuterRef("pk"))
               .order_by().values("course_id").annotate(total=Count("pk")).values("total"))
    lesson = get_object_or_404(
        Lesson.objects.select_related("course", "quiz")
        .annotate(lesson_number=Coalesce(Subquery(earlier), Value(0)) + 1)
        .prefetch_related(Prefetch("sections", queryset=LessonSection.objects.order_by("position", "id"))),
        course_id=course_id, pk=lesson_id,
    )
    return JsonResponse({
        "course": {"id": lesson.course_id, "course_code": lesson.course.course_code,
                   "course_name": lesson.course.course_name},
        "lesson": {"id": lesson.pk, "lesson_name": lesson.lesson_name,
                   "sections": [{"id": section.pk, "title": section.title, "text": section.text}
                                for section in lesson.sections.all()]},
        "lesson_number": lesson.lesson_number,
        "quiz_id": lesson.quiz.pk if hasattr(lesson, "quiz") else None,
    })


def course_progress_rows(user):
    normalized_code = Lower(Replace("course_code", Value(" "), Value("")))
    return Course.objects.annotate(
        total=Count("lessons__sections", distinct=True),
        completed=Count(
            "lessons__sections",
            filter=(Q(lessons__sections__student_progress__user=user)
                    | Q(lessons__quiz__completions__user=user)),
            distinct=True,
        ),
    ).order_by(normalized_code, "id").values(
        "id", "course_code", "course_name", "total", "completed"
    )


@never_cache
@require_GET
def course_progress(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "sign in to see your progress."}, status=401)

    next_sections = (
        LessonSection.objects.filter(lesson__course_id=OuterRef("pk"))
        .exclude(student_progress__user=request.user)
        .exclude(lesson__quiz__completions__user=request.user)
        .order_by("lesson_id", "position", "id")
    )
    courses = course_progress_rows(request.user).annotate(
        next_section=Subquery(next_sections.values("title")[:1])
    ).order_by("course_code")
    return JsonResponse({"courses": list(courses)})


def completed_sections(user):
    return (
        LessonProgress.objects.filter(user=user)
        .order_by("-completed_at", "id")
        .values(
            "section_id",
            "section__title",
            "section__lesson__course__course_code",
            "completed_at",
            lesson_id=F("section__lesson_id"),
            course_id=F("section__lesson__course_id"),
        )[:10]
    )


@never_cache
@require_GET
def profile(request):
    user = request.user
    if not user.is_authenticated:
        return JsonResponse({"error": "Sign in to view your profile."}, status=401)

    courses = list(course_progress_rows(user))
    # One completion per user/quiz stores the latest graded attempt.
    # Aggregate separately from section joins so every quiz has equal weight.
    grades = {
        row["quiz__lesson__course_id"]: row
        for row in QuizCompletion.objects.filter(
            user=user, score_correct__isnull=False, score_total__gt=0,
            graded_at__isnull=False,
        ).order_by().values("quiz__lesson__course_id").annotate(
            quizzes_taken=Count("id"),
            course_average=Avg(100.0 * F("score_correct") / F("score_total")),
        )
    }
    for course in courses:
        grade = grades.get(course["id"])
        course["quizzes_taken"] = grade["quizzes_taken"] if grade else 0
        course["course_average"] = round(grade["course_average"], 2) if grade else None
    return JsonResponse({
        "user_id": user.pk,
        "avatar_version": ProfilePicture.version_for(user),
        "username": user.get_username(),
        "display_name": user.get_full_name(),
        "email": user.email,
        "joined_at": user.date_joined,
        "completed_sections": sum(course["completed"] for course in courses),
        "study_days": StudyDay.objects.filter(user=user, study_date__lte=timezone.localdate()).count(),
        "courses": courses,
        "recent_sections": list(completed_sections(user)[:5]),
    })


@never_cache
@require_GET
def quiz_overview(request):
    quizzes = Quiz.objects.annotate(
        question_count=Count("quiz_questions")
    )

    if not request.user.is_authenticated:
        quizzes = quizzes.filter(ICS31_COURSE_FILTER).order_by("lesson_id", "id")[:3]
        rows = list(quizzes.values("id", "title", "lesson__course__course_code", "question_count"))
        for row in rows:
            row.update(completed=False, score_correct=None, score_total=None,
                       graded_at=None, completed_at=None)
    else:
        quizzes = quizzes.order_by("lesson__course__course_code", "lesson_id", "id")
        rows = list(quizzes.values("id", "title", "lesson__course__course_code", "question_count"))
        completions = {
            completion.quiz_id: completion
            for completion in QuizCompletion.objects.filter(user=request.user)
        }
        for row in rows:
            completion = completions.get(row["id"])
            row.update(
                completed=completion is not None,
                score_correct=completion.score_correct if completion else None,
                score_total=completion.score_total if completion else None,
                graded_at=completion.graded_at if completion else None,
                completed_at=completion.completed_at if completion else None,
            )
    return JsonResponse({"quizzes": rows})


def ics31_preview_sections():
    return (
        LessonSection.objects
        .filter(ICS31_COURSE_FILTER)
        .order_by("lesson_id", "position", "id")
        .values(
            "lesson_id",
            section_id=F("id"),
            course_id=F("lesson__course_id"),
            section__title=F("title"),
            section__lesson__course__course_code=F("lesson__course__course_code"),
        )[:3]
    )


@never_cache
@require_GET
def get_recent_sections(request):
    user = request.user
    if user.is_authenticated:
        mode = "completed"
        sections = list(completed_sections(user))
    else:
        mode = "preview"
        sections = list(ics31_preview_sections())

    lessons = Lesson.objects.filter(
        pk__in={section["lesson_id"] for section in sections}
    ).annotate(lesson_total=Count("sections", distinct=True))
    if user.is_authenticated:
        lessons = lessons.annotate(
            lesson_completed=Count(
                "sections",
                filter=Q(sections__student_progress__user=user),
                distinct=True,
            )
        )

    progress = {
        lesson.pk: (lesson.lesson_total, getattr(lesson, "lesson_completed", 0))
        for lesson in lessons
    }
    for section in sections:
        section["lesson_total"], section["lesson_completed"] = progress.get(
            section["lesson_id"], (0, 0)
        )

    return JsonResponse({"mode": mode, "sections": sections})


@never_cache
@require_GET
def dashboard_welcome(request):
    username = request.user.get_username() if request.user.is_authenticated else None
    return JsonResponse({"username": username, "avatar_version": ProfilePicture.version_for(request.user)})


@never_cache
@require_GET
def study_activity(request):
    today = timezone.localdate()
    start = today - timedelta(days=(today.weekday() + 1) % 7 + 19 * 7)
    user = request.user
    dates = []
    streak = 0

    if user.is_authenticated:
        records = StudyDay.objects.filter(user=user, study_date__lte=today)
        dates = list(
            records.filter(study_date__gte=start)
            .order_by("study_date")
            .values_list("study_date", flat=True)
        )

        expected = today if dates and dates[-1] == today else today - timedelta(days=1)
        for study_date in records.order_by("-study_date").values_list("study_date", flat=True).iterator():
            if study_date != expected:
                break
            streak += 1
            expected -= timedelta(days=1)

    return JsonResponse({
        "start_date": start.isoformat(),
        "end_date": today.isoformat(),
        "study_dates": [day.isoformat() for day in dates],
        "current_streak": streak,
        "is_signed_in": user.is_authenticated,
    })
