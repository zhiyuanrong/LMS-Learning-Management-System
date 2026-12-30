import contextlib
import io
import re
from importlib import import_module
from types import SimpleNamespace

from django.apps import apps
from django.core.management import call_command
from django.db import connection
from django.test import TestCase, SimpleTestCase

from learning.course_walkthroughs import walkthroughs_v1
from learning.course_walkthroughs_v2 import walkthroughs_v2
from learning.course_highlights_v4 import strip_highlights
from learning.models import Course, LessonSection


class DetailedExampleTests(SimpleTestCase):
    def test_all_new_examples_produce_the_documented_output(self):
        count = 0
        for bodies in walkthroughs_v2().values():
            for body in bodies:
                count += 1
                code = re.search(r"```python\n(.*?)\n```", body, re.S).group(1)
                expected = re.search(r"```text\n(.*?)\n```", body, re.S).group(1)
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    exec(compile(code, "<course example>", "exec"), {"__name__": "__main__"})
                self.assertEqual(out.getvalue().rstrip("\n"), expected, body.splitlines()[0])
        self.assertEqual(count, 41)


class DetailedContentTests(TestCase):
    def test_every_section_has_specific_walkthrough(self):
        for code in (31, 32, 33):
            call_command(f"load_ics{code}", verbosity=0)
        v1, v2 = walkthroughs_v1(), walkthroughs_v2()
        actual = set()
        for section in LessonSection.objects.select_related("lesson__course"):
            key = ("".join(section.lesson.course.course_code.split()).upper(),
                   section.lesson.lesson_name, section.title)
            actual.add(key)
            self.assertIn(key, v1.keys() | v2.keys())
            for body in v2.get(key, []):
                self.assertEqual(strip_highlights(section.text).count(strip_highlights(body)), 1)
        self.assertEqual(actual, v1.keys() | v2.keys())
        self.assertEqual(len(actual), 89)

    def test_existing_content_is_augmented_without_changing_progress_ids(self):
        course = Course.objects.create(course_code="ICS 31", course_name="Python")
        lesson = course.lessons.create(lesson_name="Python Fundamentals")
        section = lesson.sections.create(title="Expressions and Operators", text="Original text.")
        original_id = section.pk
        migration = import_module("learning.migrations.0012_detailed_course_examples")
        schema = SimpleNamespace(connection=connection)
        migration.add_detailed_examples(apps, schema)
        section.refresh_from_db()
        content = section.text
        self.assertIn("Original text.", content)
        self.assertIn("Round a number to a useful precision", content)
        self.assertIn("Rounding up, ties, and formatting", content)
        migration.add_detailed_examples(apps, schema)
        section.refresh_from_db()
        self.assertEqual(section.pk, original_id)
        self.assertEqual(section.text, content)
