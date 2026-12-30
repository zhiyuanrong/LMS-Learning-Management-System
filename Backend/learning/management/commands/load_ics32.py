from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from learning.models import Course, LessonSection
from learning.course_walkthroughs import add_walkthroughs_v1
from learning.course_walkthroughs_v2 import add_walkthroughs_v2
from learning.course_highlights_v4 import highlight_lessons


CONTENT_PATH = Path(__file__).resolve().parents[2] / "course_content" / "ics32.md"
QUICK_REVIEW_HEADING = "## Quick Review: Common Traps"


def read_lessons(*, highlighted=True):
    if not CONTENT_PATH.exists():
        raise CommandError(f"ICS 32 content file was not found: {CONTENT_PATH}")

    lessons = []
    section = None
    in_code_block = False

    for line in CONTENT_PATH.read_text(encoding="utf-8").splitlines():
        if line.startswith("```"):
            if section is not None:
                section.append(line)
            in_code_block = not in_code_block
        elif not in_code_block and line.startswith("# "):
            lessons.append((line[2:], []))
            section = None
        elif (
            not in_code_block
            and line.startswith("## ")
            and line != QUICK_REVIEW_HEADING
        ):
            if not lessons:
                raise CommandError("An ICS 32 section appears before its lesson.")
            section = []
            lessons[-1][1].append((line[3:], section))
        elif section is not None:
            section.append(line)

    if in_code_block:
        raise CommandError("The ICS 32 content file has an unclosed code block.")
    if not lessons or any(not sections for _, sections in lessons):
        raise CommandError("The ICS 32 content file has an incomplete lesson.")

    parsed = add_walkthroughs_v2("ICS32", add_walkthroughs_v1("ICS32", [
        (name, [(title, "\n".join(lines).strip()) for title, lines in sections])
        for name, sections in lessons
    ]))
    return highlight_lessons("ICS32", parsed) if highlighted else parsed


class Command(BaseCommand):
    help = "Load the complete ICS 32 lessons and sections into the database."

    @transaction.atomic
    def handle(self, *args, **options):
        lessons = read_lessons()
        matching_courses = [
            course
            for course in Course.objects.select_for_update()
            if "".join(course.course_code.split()).upper() == "ICS32"
        ]

        if len(matching_courses) > 1:
            raise CommandError("Multiple courses have the code ICS 32.")

        course = (
            matching_courses[0]
            if matching_courses
            else Course.objects.create(
                course_code="ICS 32",
                course_name="Programming with Software Libraries",
            )
        )

        existing_lessons = {
            lesson.lesson_name: lesson for lesson in course.lessons.all()
        }
        existing_sections = list(
            LessonSection.objects.filter(lesson__course=course)
        )
        used_sections = set()

        for name, sections in lessons:
            lesson = existing_lessons.get(name)
            if lesson is None:
                lesson = course.lessons.create(lesson_name=name)

            for position, (title, body) in enumerate(sections, start=1):
                candidates = [
                    item
                    for item in existing_sections
                    if item.lesson_id == lesson.pk
                    and item.title == title
                    and item.pk not in used_sections
                ]
                if len(candidates) > 1:
                    raise CommandError(
                        f"Multiple existing ICS 32 sections match {title!r}."
                    )

                section = candidates[0] if candidates else LessonSection()
                section.lesson = lesson
                section.position = position
                section.title = title
                section.text = body
                section.save()
                used_sections.add(section.pk)

        self.stdout.write(
            self.style.SUCCESS(
                f"Loaded {len(lessons)} ICS 32 lessons and "
                f"{len(used_sections)} sections."
            )
        )
