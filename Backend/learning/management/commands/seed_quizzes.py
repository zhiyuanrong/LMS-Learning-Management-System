from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from learning.models import Course, Quiz


class Command(BaseCommand):
    help = "Create and name one quiz per existing lesson in ICS 31, 32, and 33."

    @transaction.atomic
    def handle(self, *args, **options):
        for number in (31, 32, 33):
            code = f"ICS{number}"
            try:
                course = Course.objects.select_for_update().get(course_code__iregex=rf"^ics\s*{number}$")
            except Course.DoesNotExist:
                self.stdout.write(f"{code} has no course record. Skipped.")
                continue
            except Course.MultipleObjectsReturned as error:
                raise CommandError(f"Multiple course records match {code}.") from error

            lessons = course.lessons.order_by("id")
            created = renamed = 0
            for index, lesson in enumerate(lessons, start=1):
                title = f"{code} Quiz{index}"
                quiz, is_new = Quiz.objects.get_or_create(lesson=lesson, defaults={"title": title})
                if is_new:
                    created += 1
                elif quiz.title != title:
                    quiz.title = title
                    quiz.save(update_fields=["title"])
                    renamed += 1

            self.stdout.write(self.style.SUCCESS(
                f"{code}: {len(lessons)} quizzes ({created} added, {renamed} renamed)."
            ))
