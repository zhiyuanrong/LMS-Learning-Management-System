"""Apply audited content and grading improvements in-place; preserve all IDs/history."""
import json
from pathlib import Path

from django.db import migrations

CONTENT = Path(__file__).resolve().parents[1] / "course_content"


def apply_audit(apps, schema_editor):
    Section = apps.get_model("learning", "LessonSection")
    Question = apps.get_model("learning", "Questions")
    db = schema_editor.connection.alias
    sections = {(x["course"], x["lesson"], x["section"]): x
                for x in json.loads((CONTENT / "audit_section_updates_v3.json").read_text(encoding="utf-8"))}
    questions = {(x["course"], x["lesson"], x["position"]): x
                 for x in json.loads((CONTENT / "audit_quiz_updates_v3.json").read_text(encoding="utf-8"))}
    changed_sections = []
    for section in Section.objects.using(db).select_related("lesson__course").select_for_update():
        key = ("".join(section.lesson.course.course_code.split()).upper(), section.lesson.lesson_name, section.title)
        change = sections.get(key)
        if change and section.text != change["new"]:
            # Canonical curriculum source is authoritative for these targeted sections.
            # No other sections or progress rows are touched.
            section.text = change["new"]
            changed_sections.append(section)
    if changed_sections:
        Section.objects.using(db).bulk_update(changed_sections, ["text"], batch_size=20)
    changed_questions = []
    for question in Question.objects.using(db).select_related("quiz__lesson__course").select_for_update():
        lesson = question.quiz.lesson
        key = ("".join(lesson.course.course_code.split()).upper(), lesson.lesson_name, question.position)
        change = questions.get(key)
        if not change:
            continue
        old, new = change["old"], change["new"]
        # A matching prompt or already-updated prompt identifies the seeded question.
        # Never overwrite an unrelated custom replacement at the same position.
        if question.prompt not in (old["prompt"], new["prompt"]):
            continue
        if (question.prompt, question.reference_solution, question.test_code) != (new["prompt"], new["solution"], new["tests"]):
            question.prompt, question.reference_solution, question.test_code = new["prompt"], new["solution"], new["tests"]
            changed_questions.append(question)
    if changed_questions:
        Question.objects.using(db).bulk_update(changed_questions, ["prompt", "reference_solution", "test_code"], batch_size=100)


class Migration(migrations.Migration):
    dependencies = [("learning", "0012_detailed_course_examples")]
    # Existing attempts retain their recorded scores; no schema modification to reverse.
    operations = [migrations.RunPython(apply_audit, migrations.RunPython.noop)]
