from django.contrib import admin

from .models import (
    Course,
    Lesson,
    LessonSection,
    SectionQuestion,
    QuizCompletion,
    Quiz,
    Questions,
    LessonProgress,
    StudyDay,
)

admin.site.register([
    Course,
    Lesson,
    LessonSection,
    SectionQuestion,
    QuizCompletion,
    Quiz,
    Questions,
    LessonProgress,
    StudyDay,
])
