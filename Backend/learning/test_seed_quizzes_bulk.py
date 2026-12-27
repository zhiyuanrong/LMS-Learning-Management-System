from io import StringIO

from django.core.management import call_command
from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext

from learning.management.commands.seed_quizzes import load_bank
from learning.models import Choice, Course, Questions, Quiz


class BulkQuizSeedTests(TestCase):
    def test_full_bank_import_and_repeat_preserve_ids(self):
        bank = load_bank()
        for number, lessons in bank.items():
            course = Course.objects.create(course_code=f"ICS {number}", course_name=f"ICS {number}")
            for name in lessons:
                course.lessons.create(lesson_name=name)

        with CaptureQueriesContext(connection) as captured:
            call_command("seed_quizzes", stdout=StringIO())
        self.assertLess(len(captured), 150)
        count = sum(len(lessons) for lessons in bank.values())
        self.assertEqual(Quiz.objects.count(), count)
        self.assertEqual(Questions.objects.count(), count * 11)
        self.assertEqual(Choice.objects.count(), count * 32)
        self.assertEqual(Choice.objects.filter(is_correct=True).count(), count * 8)
        self.assertEqual(Questions.objects.filter(kind="coding").exclude(test_code="").count(), count * 3)

        ids = {model: list(model.objects.order_by("pk").values_list("pk", flat=True))
               for model in (Quiz, Questions, Choice)}
        # Change a correct answer to exercise the partial unique constraint on a second import.
        question = Questions.objects.filter(kind="mc").first()
        original = question.choices.get(is_correct=True)
        question.choices.update(is_correct=False)
        question.choices.exclude(pk=original.pk).filter(position=1 if original.position != 1 else 2).update(is_correct=True)

        with CaptureQueriesContext(connection) as captured:
            call_command("seed_quizzes", stdout=StringIO())
        self.assertLess(len(captured), 150)
        for model, expected in ids.items():
            self.assertEqual(list(model.objects.order_by("pk").values_list("pk", flat=True)), expected)
        self.assertEqual(question.choices.get(is_correct=True).pk, original.pk)
        for number, lessons in bank.items():
            for name, questions in lessons.items():
                quiz = Quiz.objects.get(lesson__course__course_code=f"ICS {number}", lesson__lesson_name=name)
                for actual, expected in zip(quiz.quiz_questions.order_by("position"), questions, strict=True):
                    self.assertEqual(actual.prompt, expected["prompt"])
                    self.assertEqual(actual.kind, expected["kind"])
                    self.assertEqual(actual.test_code, expected.get("tests", ""))
                    self.assertEqual(actual.reference_solution, expected.get("solution", ""))
                    if actual.kind == "mc":
                        self.assertEqual(list(actual.choices.values_list("prompt", flat=True)), expected["choices"])
                        self.assertEqual(actual.choices.get(is_correct=True).position, expected["correct"])
                    else:
                        self.assertFalse(actual.choices.exists())
