from importlib import import_module
from types import SimpleNamespace

from django.apps import apps
from django.core.management import call_command
from django.db import connection
from django.test import TestCase

from learning.course_walkthroughs import append_walkthrough_v1, walkthroughs_v1
from learning.course_audit_v3 import correct_walkthrough
from learning.course_highlights_v4 import strip_highlights
from learning.models import Course, LessonSection, Quiz


class CourseWalkthroughTests(TestCase):
    def test_all_course_loaders_preserve_sections_and_add_walkthroughs(self):
        for code in (31, 32, 33):
            call_command(f"load_ics{code}", verbosity=0)
        sections = list(LessonSection.objects.select_related("lesson__course"))
        self.assertEqual(len(sections), 89)
        examples = walkthroughs_v1()
        found = set()
        found_keys = set()
        for section in sections:
            key = (
                "".join(section.lesson.course.course_code.split()).upper(),
                section.lesson.lesson_name,
                section.title,
            )
            if key in examples:
                body = correct_walkthrough(examples[key])
                self.assertIn(strip_highlights(body), strip_highlights(section.text))
                self.assertEqual(strip_highlights(section.text).count(strip_highlights(body)), 1)
                if "## Quick Review: Common Traps" in section.text:
                    self.assertLess(strip_highlights(section.text).index(strip_highlights(body)), strip_highlights(section.text).index("## Quick Review: Common Traps"))
                found.add((key[0], key[1]))
                found_keys.add(key)
        self.assertEqual(len(found), 25)
        self.assertEqual(found_keys, set(examples))
        before = set(LessonSection.objects.values_list("pk", flat=True))
        for code in (31, 32, 33):
            call_command(f"load_ics{code}", verbosity=0)
        self.assertEqual(before, set(LessonSection.objects.values_list("pk", flat=True)))

    def test_migration_updates_existing_text_in_place_and_is_idempotent(self):
        course = Course.objects.create(course_code="ICS 31", course_name="Python")
        lesson = course.lessons.create(lesson_name="Python Fundamentals")
        review = "## Quick Review: Common Traps\n\nKeep this."
        section = lesson.sections.create(title="Lists and List Methods", text="Existing material.\n\n" + review)
        other = lesson.sections.create(title="Custom section", text="Do not change")
        quiz = Quiz.objects.create(lesson=lesson, title="Existing quiz")
        migrate = import_module("learning.migrations.0011_course_execution_walkthroughs").add_execution_walkthroughs
        schema = SimpleNamespace(connection=connection)
        migrate(apps, schema)
        section.refresh_from_db()
        first_text = section.text
        self.assertTrue(first_text.startswith("Existing material."))
        self.assertTrue(first_text.endswith(review))
        self.assertIn("### Execution walkthrough: Append, pop, and the return value", first_text)
        migrate(apps, schema)
        section.refresh_from_db()
        other.refresh_from_db()
        self.assertEqual(section.text, first_text)
        self.assertEqual(other.text, "Do not change")
        self.assertEqual(Quiz.objects.get(pk=quiz.pk).lesson_id, lesson.pk)
        self.assertEqual(lesson.sections.count(), 2)

    def test_append_walkthrough_keeps_review_last(self):
        body = "### Execution walkthrough: Test\n\nExample"
        text = "Original\n\n## Quick Review: Common Traps\nReview"
        result = append_walkthrough_v1(text, body)
        self.assertEqual(result, "Original\n\n" + body + "\n\n## Quick Review: Common Traps\nReview")
        self.assertEqual(append_walkthrough_v1(result, body), result)
