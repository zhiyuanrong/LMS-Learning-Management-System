from django.test import TestCase

from learning.models import Course, Quiz


class CourseLoadingTests(TestCase):
    def setUp(self):
        self.course = Course.objects.create(course_code="ICS 31", course_name="Python")
        self.first = self.course.lessons.create(lesson_name="First")
        self.second = self.course.lessons.create(lesson_name="Second")
        self.first.sections.create(title="Private to first lesson", text="First content")
        self.second.sections.create(title="Later", text="Later content", position=2)
        self.second.sections.create(title="Earlier", text="Earlier content", position=1)
        self.quiz = Quiz.objects.create(lesson=self.second, title="Quiz")

    def test_outline_excludes_section_text_and_keeps_quiz_links(self):
        with self.assertNumQueries(2):
            response = self.client.get(f"/api/courses/{self.course.pk}/?outline=1")
        body = response.json()
        self.assertEqual(body["lessons"], [
            {"id": self.first.pk, "lesson_name": "First"},
            {"id": self.second.pk, "lesson_name": "Second"},
        ])
        self.assertEqual(body["quizzes"], [{"id": self.quiz.pk, "title": "Quiz"}])

    def test_lesson_fetch_returns_only_requested_ordered_content(self):
        with self.assertNumQueries(2):
            response = self.client.get(f"/api/courses/{self.course.pk}/lessons/{self.second.pk}/")
        body = response.json()
        self.assertEqual(body["lesson_number"], 2)
        self.assertEqual([s["title"] for s in body["lesson"]["sections"]], ["Earlier", "Later"])
        self.assertNotContains(response, "First content")

    def test_lesson_must_belong_to_course(self):
        other = Course.objects.create(course_code="ICS 32", course_name="Other")
        self.assertEqual(self.client.get(f"/api/courses/{other.pk}/lessons/{self.second.pk}/").status_code, 404)
