from django.urls import path

from .views import (
    course_detail,
    course_list,
    course_progress,
    dashboard_welcome,
    get_recent_sections,
    quiz_overview,
    study_activity,
)

urlpatterns = [
    path("courses/", course_list, name="course-list"),
    path("courses/<int:course_id>/", course_detail, name="course-detail"),
    path("me/course-progress/", course_progress, name="my-course-progress"),
    path("dashboard/study-activity/", study_activity, name="study-activity"),
    path("dashboard/welcome/", dashboard_welcome, name="dashboard-welcome"),
    path("dashboard/recent-sections/", get_recent_sections, name="recent-sections"),
    path("quizzes/overview/", quiz_overview, name="quiz-overview"),
]
