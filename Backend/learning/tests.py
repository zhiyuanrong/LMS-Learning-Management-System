from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse

from .models import (
    Course,
    Lesson,
    LessonProgress,
    LessonSection,
    Quiz,
    Questions,
    StudyDay,
    Choice,
)


User = get_user_model()


class CourseAndLessonTests(TestCase):
    def setUp(self):
        self.course = Course.objects.create(
            course_code="ICS 33",
            course_name="Intermediate Programming",
        )
        self.lesson = Lesson.objects.create(
            course=self.course,
            lesson_name="Chapter 1",
        )
        self.section = LessonSection.objects.create(
            lesson=self.lesson,
            title="Introduction",
            text="Lesson introduction text.",
            position=1,
        )

    def test_lesson_belongs_to_course(self):
        self.assertEqual(self.lesson.course, self.course)
        self.assertIn(self.lesson, self.course.lessons.all())

    def test_section_belongs_to_lesson(self):
        self.assertEqual(self.section.lesson, self.lesson)
        self.assertIn(self.section, self.lesson.sections.all())


class QuizTests(TestCase):
    def setUp(self):
        self.course = Course.objects.create(
            course_code="ICS 33",
            course_name="Intermediate Programming",
        )
        self.lesson = Lesson.objects.create(
            course=self.course,
            lesson_name="Chapter 1",
        )
        self.quiz = Quiz.objects.create(
            lesson=self.lesson,
            title="Chapter 1 Quiz",
        )
        self.question = Questions.objects.create(
            quiz=self.quiz,
            prompt="What does this function return?",
        )

    def test_quiz_belongs_to_lesson(self):
        self.assertEqual(self.quiz.lesson, self.lesson)
        self.assertEqual(self.lesson.quiz, self.quiz)

    def test_question_belongs_to_quiz(self):
        self.assertEqual(self.question.quiz, self.quiz)
        self.assertIn(self.question, self.quiz.quiz_questions.all())


class StudentProgressTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="student123",
            password="test-password-123",
        )
        self.course = Course.objects.create(
            course_code="ICS 33",
            course_name="Intermediate Programming",
        )
        self.lesson = Lesson.objects.create(
            course=self.course,
            lesson_name="Chapter 1",
        )
        self.section = LessonSection.objects.create(
            lesson=self.lesson,
            title="Introduction",
            text="Lesson introduction text.",
            position=1,
        )

    def test_section_completion_is_saved_for_user(self):
        progress = LessonProgress.objects.create(
            user=self.user,
            section=self.section,
        )

        self.assertEqual(progress.user, self.user)
        self.assertEqual(progress.section, self.section)
        self.assertEqual(self.user.section_progress.count(), 1)

    def test_user_cannot_complete_same_section_twice(self):
        LessonProgress.objects.create(user=self.user, section=self.section)

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                LessonProgress.objects.create(
                    user=self.user,
                    section=self.section,
                )

    def test_study_day_is_saved_for_user(self):
        study_day = StudyDay.objects.create(
            user=self.user,
            study_date=date(2026, 12, 9),
        )

        self.assertEqual(study_day.user, self.user)
        self.assertEqual(study_day.study_date, date(2026, 12, 9))

    def test_user_cannot_have_duplicate_record_for_same_study_day(self):
        StudyDay.objects.create(
            user=self.user,
            study_date=date(2026, 12, 9),
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                StudyDay.objects.create(
                    user=self.user,
                    study_date=date(2026, 12, 9),
                )

class ChoiceTestCases(TestCase):
    @classmethod
    def setUpTestData(cls):
        course = Course.objects.create(
            course_code="ICS 33",
            course_name="Intermediate Programming",
        )
        lesson = Lesson.objects.create(
            course=course,
            lesson_name="Python Collections",
        )
        cls.quiz = Quiz.objects.create(
            lesson=lesson,
            title="Python Collections Quiz",
        )


    def test_choices_are_returned_in_position_order(self):
        question = Questions.objects.create(quiz=self.quiz, prompt="What is 2 + 2?")
        Choice.objects.create(question=question, position=3, prompt="5")
        Choice.objects.create(question=question, position=1, prompt="3")
        Choice.objects.create(question=question, position=2, prompt="4")

        positions = list(question.choices.values_list("position", flat=True))

        self.assertEqual(positions, [1, 2, 3])


    def test_duplicate_position_is_rejected_for_same_question(self):
        question = Questions.objects.create(quiz=self.quiz, prompt="What is 2 + 2?")
        Choice.objects.create(question=question, position=1, prompt="3")

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Choice.objects.create(question=question, position=1, prompt="4")


    def test_different_questions_can_share_a_position(self):
        first_question = Questions.objects.create(
            quiz=self.quiz, prompt="What is 2 + 2?", position=1
        )
        second_question = Questions.objects.create(
            quiz=self.quiz, prompt="What is 3 + 3?", position=2
        )

        Choice.objects.create(question=first_question, position=1, prompt="4")
        Choice.objects.create(question=second_question, position=1, prompt="6")

        self.assertEqual(Choice.objects.filter(
            question__in=[first_question, second_question], position=1
        ).count(), 2)


    def test_second_correct_choice_is_rejected_for_same_question(self):
        question = Questions.objects.create(quiz=self.quiz, prompt="What is 2 + 2?")
        Choice.objects.create(
            question=question, position=1, prompt="4", is_correct=True
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Choice.objects.create(
                    question=question, position=2, prompt="5", is_correct=True
                )


class DashboardAPITests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.student = User.objects.create_user(username="dashboard-student")
        cls.other_student = User.objects.create_user(username="other-student")
        cls.course = Course.objects.create(
            course_code="ics31", course_name="Introduction to Programming"
        )
        lesson = Lesson.objects.create(course=cls.course, lesson_name="Variables")
        cls.sections = {
            position: LessonSection.objects.create(
                lesson=lesson, title=f"Section {position}", position=position
            )
            for position in (4, 2, 3, 1)
        }
        other_course = Course.objects.create(
            course_code="ICS 32", course_name="Programming with Libraries"
        )
        other_lesson = Lesson.objects.create(
            course=other_course, lesson_name="Files"
        )
        cls.other_section = LessonSection.objects.create(
            lesson=other_lesson, title="Reading files", position=1
        )

    def test_guest_gets_first_three_ics31_sections_in_position_order(self):
        response = self.client.get(reverse("recent-sections"))

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["mode"], "preview")
        self.assertEqual(
            [row["section_id"] for row in data["sections"]],
            [self.sections[position].pk for position in (1, 2, 3)],
        )

    def test_signed_in_student_gets_only_own_completions_newest_first(self):
        first = LessonProgress.objects.create(
            user=self.student, section=self.sections[1]
        )
        second = LessonProgress.objects.create(
            user=self.student, section=self.sections[2]
        )
        LessonProgress.objects.filter(pk=first.pk).update(
            completed_at=second.completed_at - timedelta(days=1)
        )
        LessonProgress.objects.create(
            user=self.other_student, section=self.other_section
        )
        self.client.force_login(self.student)

        response = self.client.get(reverse("recent-sections"))

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["mode"], "completed")
        self.assertEqual(
            [row["section_id"] for row in data["sections"]],
            [self.sections[2].pk, self.sections[1].pk],
        )

    def test_signed_in_student_with_no_completions_gets_an_empty_list(self):
        self.client.force_login(self.student)

        response = self.client.get(reverse("recent-sections"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"mode": "completed", "sections": []})

    def test_course_progress_requires_login(self):
        response = self.client.get(reverse("my-course-progress"))

        self.assertEqual(response.status_code, 401)

    def test_course_progress_counts_only_the_students_completions(self):
        LessonProgress.objects.create(
            user=self.student, section=self.sections[1]
        )
        for position in (1, 2):
            LessonProgress.objects.create(
                user=self.other_student, section=self.sections[position]
            )
        self.client.force_login(self.student)

        response = self.client.get(reverse("my-course-progress"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            {
                row["id"]: (row["completed"], row["total"])
                for row in response.json()["courses"]
            },
            {self.course.pk: (1, 4), self.other_section.lesson.course_id: (0, 1)},
        )


class CourseDetailSectionsTests(TestCase):
    def test_course_detail_lists_sections_in_lesson_order(self):
        course = Course.objects.create(course_code="ICS31", course_name="Intro")
        lesson = Lesson.objects.create(course=course, lesson_name="Variables")
        LessonSection.objects.create(lesson=lesson, title="Second", text="Two", position=2)
        first = LessonSection.objects.create(lesson=lesson, title="First", text="One", position=1)
        Lesson.objects.create(course=course, lesson_name="Empty")

        response = self.client.get(f"/api/courses/{course.pk}/")
        self.assertEqual(response.status_code, 200)
        lessons = response.json()["lessons"]
        self.assertEqual([entry["title"] for entry in lessons[0]["sections"]], ["First", "Second"])
        self.assertEqual(lessons[0]["sections"][0], {"id": first.pk, "title": "First", "text": "One"})
        self.assertEqual(lessons[1]["sections"], [])


class ProfileTests(TestCase):
    def test_profile_requires_a_session(self):
        response = self.client.get("/api/me/profile/")
        self.assertEqual(response.status_code, 401)

    def test_profile_only_returns_the_signed_in_students_activity(self):
        users = User.objects
        student = users.create_user(username="student", first_name="Test", last_name="Student")
        other = users.create_user(username="other")
        course = Course.objects.create(course_code="ICS 33", course_name="Intermediate Programming")
        lesson = Lesson.objects.create(course=course, lesson_name="Modules")
        completed = LessonSection.objects.create(lesson=lesson, title="Imports", text="")
        other_section = LessonSection.objects.create(lesson=lesson, title="Scope", text="")
        LessonProgress.objects.create(user=student, section=completed)
        LessonProgress.objects.create(user=other, section=other_section)
        StudyDay.objects.create(user=student)

        self.client.force_login(student)
        response = self.client.get("/api/me/profile/")
        self.assertEqual(response.status_code, 200)
        profile = response.json()
        self.assertEqual(profile["username"], "student")
        self.assertEqual(profile["display_name"], "Test Student")
        self.assertEqual(profile["completed_sections"], 1)
        self.assertEqual(profile["study_days"], 1)
        self.assertEqual(profile["courses"][0]["completed"], 1)
        self.assertEqual(profile["courses"][0]["total"], 2)
        self.assertEqual([entry["section_id"] for entry in profile["recent_sections"]], [completed.pk])
