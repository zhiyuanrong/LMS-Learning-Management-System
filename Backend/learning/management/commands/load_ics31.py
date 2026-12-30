from pathlib import Path
import re

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from learning.models import Course, LessonSection
from learning.course_walkthroughs import add_walkthroughs_v1
from learning.course_walkthroughs_v2 import add_walkthroughs_v2
from learning.course_highlights_v4 import highlight_lessons


CONTENT_PATH = Path(__file__).resolve().parents[2] / "course_content" / "ics31.md"
QUICK_REVIEW_HEADING = "## Quick Review: Common Traps"
LEGACY_LESSONS = {
    "Loops, Data Types, and Conditionals": "Python Data Types",
    "Files and Dictionaries": "Strings, Files, and Dictionaries",
}
LEGACY_SECTIONS = {
    "Variables and Assignment": "What is variables?",
    "Strings and Indexing": "Strings and Lists",
}


def read_lessons(*, highlighted=True):
    lessons = []
    section = None
    in_code_block = False
    for line in CONTENT_PATH.read_text(encoding="utf-8").splitlines():
        if not in_code_block and line.startswith("# "):
            lessons.append((line[2:], []))
            section = None
        elif not in_code_block and line.startswith("## ") and line != QUICK_REVIEW_HEADING:
            section = []
            lessons[-1][1].append((line[3:], section))
        elif section is not None:
            section.append(line)
            if re.fullmatch(r"```(?:python|bash|text)?", line):
                in_code_block = not in_code_block

    if in_code_block or not lessons or any(not sections for _, sections in lessons):
        raise CommandError("The ICS 31 content file has an incomplete lesson or code block.")

    parsed = add_walkthroughs_v2("ICS31", add_walkthroughs_v1("ICS31", [
        (name, [(title, "\n".join(lines).strip()) for title, lines in sections])
        for name, sections in lessons
    ]))
    return highlight_lessons("ICS31", parsed) if highlighted else parsed


class Command(BaseCommand):
    help = "Load the slide-based ICS 31 lessons and sections."

    @transaction.atomic
    def handle(self, *args, **options):
        lessons = read_lessons()
        matching_courses = [
            course for course in Course.objects.select_for_update()
            if "".join(course.course_code.split()).upper() == "ICS31"
        ]
        if len(matching_courses) > 1:
            raise CommandError("Multiple courses have the code ICS 31.")

        course = matching_courses[0] if matching_courses else Course.objects.create(
            course_code="ICS 31", course_name="Introduction to Programming"
        )
        existing_lessons = {lesson.lesson_name: lesson for lesson in course.lessons.all()}
        existing_sections = list(LessonSection.objects.filter(lesson__course=course))
        used_sections = set()
        last_lesson_id = 0
        placed_sections = []

        for name, sections in lessons:
            lesson = existing_lessons.get(name) or existing_lessons.get(LEGACY_LESSONS.get(name))
            if lesson is None:
                lesson = course.lessons.create(lesson_name=name)
            elif lesson.lesson_name != name:
                lesson.lesson_name = name
                lesson.save(update_fields=["lesson_name"])
            if lesson.pk <= last_lesson_id:
                raise CommandError("Existing ICS 31 lessons are in a different order.")
            last_lesson_id = lesson.pk
            placed_sections.append((lesson, len(sections)))

            for position, (title, body) in enumerate(sections, start=1):
                titles = {title, LEGACY_SECTIONS.get(title)}
                matches = [
                    item for item in existing_sections
                    if item.title in titles and item.pk not in used_sections
                ]
                local = [item for item in matches if item.lesson_id == lesson.pk]
                candidates = local or matches
                if len(candidates) > 1:
                    raise CommandError(f"Multiple existing ICS 31 sections match {title!r}.")
                section = candidates[0] if candidates else LessonSection()
                section.lesson = lesson
                section.position = position
                section.title = title
                section.text = body
                section.save()
                used_sections.add(section.pk)

        # Keep any extra sections after the slide-based ones in their original order.
        for lesson, position in placed_sections:
            extras = sorted(
                (item for item in existing_sections if item.pk not in used_sections and item.lesson_id == lesson.pk),
                key=lambda item: (item.position, item.pk),
            )
            for index, item in enumerate(extras, start=position + 1):
                if item.position != index:
                    item.position = index
                    item.save(update_fields=["position"])

        self.stdout.write(self.style.SUCCESS(
            f"Loaded {len(lessons)} ICS 31 lessons and {len(used_sections)} sections."
        ))
