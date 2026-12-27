import json
from collections import defaultdict
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from learning.models import Choice, Course, Questions, Quiz

BANK_PATH = Path(__file__).resolve().parents[2] / "course_content" / "lesson_quizzes.json"


def load_bank():
    bank = json.loads(BANK_PATH.read_text(encoding="utf-8"))
    for lessons in bank.values():
        for lesson, questions in lessons.items():
            if len(questions) != 11 or sum(q["kind"] == "mc" for q in questions) != 8:
                raise CommandError(f"Invalid quiz bank for {lesson}")
    return bank


class Command(BaseCommand):
    help = "Load the 8 multiple-choice and 3 coding questions for each ICS 31–33 lesson."

    @transaction.atomic
    def handle(self, *args, **options):
        for number, bank in load_bank().items():
            code = f"ICS{number}"
            try:
                course = Course.objects.select_for_update().get(course_code__iregex=rf"^ics\s*{number}$")
            except (Course.DoesNotExist, Course.MultipleObjectsReturned) as exc:
                raise CommandError(f"Exactly one {code} course must exist. Load the course first.") from exc
            lessons = list(course.lessons.order_by("id"))
            missing = set(bank) - {lesson.lesson_name for lesson in lessons}
            if missing:
                raise CommandError(f"Load revised {code} lessons first: {sorted(missing)}")
            targets = [(index, lesson) for index, lesson in enumerate(lessons, 1)
                       if lesson.lesson_name in bank]
            lesson_ids = [lesson.pk for _, lesson in targets]

            # Preserve existing IDs, including the IDs referenced by quiz completions.
            quizzes = {q.lesson_id: q for q in Quiz.objects.filter(lesson_id__in=lesson_ids)}
            new_quizzes, updated_quizzes = [], []
            for index, lesson in targets:
                quiz = quizzes.get(lesson.pk)
                is_new = quiz is None
                if is_new:
                    quiz = Quiz(lesson_id=lesson.pk)
                    quizzes[lesson.pk] = quiz
                quiz.title = f"{code} Quiz{index}"
                quiz.description = "8 multiple-choice questions and 3 Python coding questions."
                (new_quizzes if is_new else updated_quizzes).append(quiz)
            Quiz.objects.bulk_create(new_quizzes, batch_size=200)
            Quiz.objects.bulk_update(updated_quizzes, ["title", "description"], batch_size=200)

            quiz_ids = [quiz.pk for quiz in quizzes.values()]
            existing_questions = defaultdict(list)
            for question in Questions.objects.filter(quiz_id__in=quiz_ids).order_by("position", "pk"):
                existing_questions[(question.quiz_id, question.position)].append(question)

            new_questions, updated_questions, question_data = [], [], []
            for _, lesson in targets:
                quiz = quizzes[lesson.pk]
                for position, data in enumerate(bank[lesson.lesson_name], 1):
                    matches = existing_questions.get((quiz.pk, position), [])
                    question = matches.pop(0) if matches else Questions(quiz_id=quiz.pk, position=position)
                    question.prompt = data["prompt"]
                    question.kind = data["kind"]
                    question.reference_solution = data.get("solution", "")
                    question.test_code = data.get("tests", "")
                    (new_questions if question.pk is None else updated_questions).append(question)
                    question_data.append((question, data))

            stale_questions = [q.pk for matches in existing_questions.values() for q in matches]
            if stale_questions:
                Questions.objects.filter(pk__in=stale_questions).delete()
            Questions.objects.bulk_create(new_questions, batch_size=200)
            Questions.objects.bulk_update(
                updated_questions, ["prompt", "kind", "reference_solution", "test_code"], batch_size=200
            )

            question_ids = [q.pk for q, _ in question_data]
            choices = Choice.objects.filter(question_id__in=question_ids)
            existing_choices = {(c.question_id, c.position): c for c in choices}
            # Clear existing correct flags before a bulk update changes the correct answer.
            choices.filter(is_correct=True).update(is_correct=False)
            new_choices, updated_choices = [], []
            for question, data in question_data:
                if data["kind"] != "mc":
                    continue
                for position, prompt in enumerate(data["choices"], 1):
                    choice = existing_choices.pop((question.pk, position), None)
                    if choice is None:
                        choice = Choice(question_id=question.pk, position=position)
                    choice.prompt = prompt
                    choice.is_correct = position == data["correct"]
                    (new_choices if choice.pk is None else updated_choices).append(choice)

            if existing_choices:
                Choice.objects.filter(pk__in=[c.pk for c in existing_choices.values()]).delete()
            Choice.objects.bulk_update(updated_choices, ["prompt", "is_correct"], batch_size=200)
            Choice.objects.bulk_create(new_choices, batch_size=200)
            self.stdout.write(self.style.SUCCESS(f"{code}: loaded {len(bank)} lesson quizzes (pending commit)."))
        transaction.on_commit(lambda: self.stdout.write(self.style.SUCCESS("Quiz import committed successfully.")))
