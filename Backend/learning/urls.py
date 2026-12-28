from django.urls import path

from .lesson_progress_views import lesson_quiz, lesson_status, recent_lessons, record_lesson_reading, quiz_job_status
from .views import (
    course_detail,
    course_list,
    lesson_detail,
    course_progress,
    dashboard_welcome,
    get_recent_sections,
    profile,
    quiz_overview,
    study_activity,
)

urlpatterns = [
    path("quizzes/<int:quiz_id>/jobs/<int:job_id>/", quiz_job_status, name="quiz-job-status"),
    path("quizzes/<int:quiz_id>/", lesson_quiz, name="lesson-quiz"),
    path("lessons/<int:lesson_id>/progress/", lesson_status, name="lesson-status"),
    path("lessons/<int:lesson_id>/reading/", record_lesson_reading, name="lesson-reading"),
    path("dashboard/recent-lessons/", recent_lessons, name="recent-lessons"),
    path("courses/", course_list, name="course-list"),
    path("courses/<int:course_id>/", course_detail, name="course-detail"),
    path("courses/<int:course_id>/lessons/<int:lesson_id>/", lesson_detail, name="lesson-detail"),
    path("me/profile/", profile, name="my-profile"),
    path("me/course-progress/", course_progress, name="my-course-progress"),
    path("dashboard/study-activity/", study_activity, name="study-activity"),
    path("dashboard/welcome/", dashboard_welcome, name="dashboard-welcome"),
    path("dashboard/recent-sections/", get_recent_sections, name="recent-sections"),
    path("quizzes/overview/", quiz_overview, name="quiz-overview"),
]
