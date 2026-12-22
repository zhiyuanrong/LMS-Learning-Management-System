from django.urls import path

from .account_views import account_csrf, account_sign_in, account_sign_out, account_sign_up
from .lesson_progress_views import lesson_quiz, lesson_status, recent_lessons, record_lesson_reading
from .views import (
    course_detail,
    course_list,
    course_progress,
    dashboard_welcome,
    get_recent_sections,
    profile,
    quiz_overview,
    study_activity,
)

urlpatterns = [
    path("quizzes/<int:quiz_id>/", lesson_quiz, name="lesson-quiz"),
    path("lessons/<int:lesson_id>/progress/", lesson_status, name="lesson-status"),
    path("lessons/<int:lesson_id>/reading/", record_lesson_reading, name="lesson-reading"),
    path("dashboard/recent-lessons/", recent_lessons, name="recent-lessons"),
    path("account/csrf/", account_csrf, name="account-csrf"),
    path("account/sign-in/", account_sign_in, name="account-sign-in"),
    path("account/sign-up/", account_sign_up, name="account-sign-up"),
    path("account/sign-out/", account_sign_out, name="account-sign-out"),
    path("courses/", course_list, name="course-list"),
    path("courses/<int:course_id>/", course_detail, name="course-detail"),
    path("me/profile/", profile, name="my-profile"),
    path("me/course-progress/", course_progress, name="my-course-progress"),
    path("dashboard/study-activity/", study_activity, name="study-activity"),
    path("dashboard/welcome/", dashboard_welcome, name="dashboard-welcome"),
    path("dashboard/recent-sections/", get_recent_sections, name="recent-sections"),
    path("quizzes/overview/", quiz_overview, name="quiz-overview"),
]
