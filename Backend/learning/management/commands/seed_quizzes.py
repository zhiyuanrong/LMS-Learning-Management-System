import json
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
            for index, lesson in enumerate(lessons, 1):
                if lesson.lesson_name not in bank:
                    continue
                quiz, _ = Quiz.objects.get_or_create(lesson=lesson, defaults={"title": f"{code} Quiz{index}"})
                quiz.title = f"{code} Quiz{index}"
                quiz.description = "8 multiple-choice questions and 3 Python coding questions."
                quiz.save(update_fields=["title", "description"])
                existing = list(quiz.quiz_questions.order_by("position", "pk"))
                used = set()
                for position, data in enumerate(bank[lesson.lesson_name], 1):
                    # Update each existing question in place when its position is unique.
                    matches = [q for q in existing if q.position == position and q.pk not in used]
                    question = matches[0] if matches else Questions(quiz=quiz, position=position)
                    question.prompt = data["prompt"]
                    question.kind = data["kind"]
                    question.reference_solution = data.get("solution", "")
                    question.test_code = data.get("tests", "")
                    question.save()
                    used.add(question.pk)
                    if data["kind"] == "mc":
                        # Clear old flags first to avoid violating one-correct-choice uniqueness.
                        question.choices.update(is_correct=False)
                        for i, choice in enumerate(data["choices"], 1):
                            Choice.objects.update_or_create(question=question, position=i,
                                defaults={"prompt": choice, "is_correct": i == data["correct"]})
                        question.choices.exclude(position__in=[1,2,3,4]).delete()
                    else:
                        question.choices.all().delete()
                quiz.quiz_questions.exclude(pk__in=used).delete()
            self.stdout.write(self.style.SUCCESS(f"{code}: loaded {len(bank)} lesson quizzes."))
