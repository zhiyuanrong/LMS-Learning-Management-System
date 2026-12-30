from importlib import import_module
from types import SimpleNamespace

from django.apps import apps
from django.db import connection
from django.test import SimpleTestCase, TestCase

from learning.course_highlights_v4 import (
    highlight_section, section_terms, strip_highlights,
)
from learning.models import Course, LessonSection


class HighlightTests(SimpleTestCase):
    def test_all_sections_are_reviewed_and_preserve_original_content(self):
        keys = set()
        for number, expected in [(31, 42), (32, 22), (33, 25)]:
            loader = import_module(f"learning.management.commands.load_ics{number}")
            before = loader.read_lessons(highlighted=False)
            after = loader.read_lessons()
            count = 0
            for (old_lesson, old_sections), (new_lesson, new_sections) in zip(before, after, strict=True):
                self.assertEqual(old_lesson, new_lesson)
                for (title, old), (new_title, new) in zip(old_sections, new_sections, strict=True):
                    self.assertEqual(title, new_title)
                    key = (f"ICS{number}", title)
                    keys.add(key)
                    count += 1
                    with self.subTest(course=number, section=title):
                        self.assertEqual(strip_highlights(old), strip_highlights(new))
                        self.assertEqual(highlight_section(*key, new), new)
                        self.assertNotEqual(new, strip_highlights(new))
                        self.assertNotIn("**How it works.**", new)
                        self.assertNotIn("**Follow the execution**", new)
            self.assertEqual(count, expected)
        self.assertEqual(keys, set(section_terms()))

    def test_examples_requested_by_user(self):
        from learning.management.commands.load_ics31 import read_lessons
        sections = dict(section for _, sections in read_lessons() for section in sections)
        for term in ("range(stop)", "range(start, stop)", "range(start, stop, step)",
                     "exclusive stop", "negative step"):
            self.assertIn(f"**{term}**", sections["Introduction to Loops"])
        for term in ("int", "whole numbers", "float", "real numbers", "bool", "True", "False"):
            self.assertIn(f"**{term}**", sections["Numbers and Booleans"])


class HighlightMigrationTests(TestCase):
    def test_in_place_idempotent_and_excludes_other_courses(self):
        course = Course.objects.create(course_code="ICS 31", course_name="Python")
        lesson = course.lessons.create(lesson_name="Loops")
        original = "**How it works.** A for loop uses range(stop).\n\n```python\nprint(2 ** 3)\n```"
        section = lesson.sections.create(title="Introduction to Loops", text=original)
        custom = lesson.sections.create(title="Custom", text="**Keep this**")
        other = Course.objects.create(course_code="CUSTOM", course_name="Custom")
        other_section = other.lessons.create(lesson_name="Loops").sections.create(
            title=section.title, text=original)
        pk = section.pk
        migration = import_module("learning.migrations.0014_course_highlights")
        schema = SimpleNamespace(connection=connection)
        migration.update_highlights(apps, schema)
        section.refresh_from_db()
        self.assertEqual(section.pk, pk)
        self.assertIn("**range(stop)**", section.text)
        self.assertEqual(strip_highlights(section.text), strip_highlights(original))
        updated = section.text
        migration.update_highlights(apps, schema)
        self.assertEqual(LessonSection.objects.get(pk=pk).text, updated)
        custom.refresh_from_db()
        other_section.refresh_from_db()
        self.assertEqual(custom.text, "**Keep this**")
        self.assertEqual(other_section.text, original)
