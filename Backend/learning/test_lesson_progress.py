from django.contrib.auth import get_user_model
from django.test import TestCase

from .models import Choice, Course, Lesson, LessonProgress, LessonSection, Questions, Quiz, QuizCompletion


class LessonCompletionTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="student")
        self.course = Course.objects.create(course_code="ICS 33", course_name="Intermediate")

    def test_quiz_completion_unlocks_100_percent(self):
        lesson = Lesson.objects.create(course=self.course, lesson_name="Modules")
        first = LessonSection.objects.create(lesson=lesson, title="Imports")
        LessonSection.objects.create(lesson=lesson, title="Scope")
        quiz = Quiz.objects.create(lesson=lesson, title="Quiz")
        question = Questions.objects.create(quiz=quiz, prompt="Which keyword imports a module?")
        choice = Choice.objects.create(question=question, prompt="import", position=1, is_correct=True)
        url = f"/api/quizzes/{quiz.pk}/"
        progress = f"/api/lessons/{lesson.pk}/progress/"

        self.assertEqual(self.client.post(url, {}, content_type="application/json").status_code, 401)
        self.client.force_login(self.user)
        LessonProgress.objects.create(user=self.user, section=first)
        self.assertEqual(self.client.get(progress).json()["percent"], 45)
        self.assertNotIn("is_correct", self.client.get(url).json()["questions"][0]["choices"][0])
        self.assertEqual(self.client.post(url, {"invalid": "answer"}, content_type="application/json").status_code, 400)
        blank = self.client.post(url, {}, content_type="application/json").json()
        self.assertEqual({k: blank[k] for k in ("correct", "total", "unanswered")}, {"correct": 0, "total": 1, "unanswered": 1})
        self.assertEqual(blank["question_results"][0]["status"], "unanswered")
        answers = {str(question.pk): str(choice.pk)}
        for _ in range(2):
            response = self.client.post(url, answers, content_type="application/json")
            data = response.json()
            self.assertEqual({k: data[k] for k in ("correct", "total", "unanswered")}, {"correct": 1, "total": 1, "unanswered": 0})
            self.assertEqual(data["question_results"][0]["status"], "correct")
        self.assertEqual(QuizCompletion.objects.count(), 1)
        self.assertEqual(self.client.get(progress).json()["percent"], 100)

    def test_recent_lessons_are_limited_to_current_users_latest_three(self):
        other = get_user_model().objects.create_user(username="other")
        expected = []
        for index in range(5):
            lesson = Lesson.objects.create(course=self.course, lesson_name=f"Lesson {index}")
            quiz = Quiz.objects.create(lesson=lesson, title=f"Quiz {index}")
            QuizCompletion.objects.create(user=other if index == 4 else self.user, quiz=quiz)
            if index != 4:
                expected.append(lesson.pk)

        url = "/api/dashboard/recent-lessons/"
        self.assertEqual(self.client.get(url).json()["lessons"], [])
        self.client.force_login(self.user)
        self.assertEqual(
            [lesson["id"] for lesson in self.client.get(url).json()["lessons"]],
            expected[-3:][::-1],
        )
