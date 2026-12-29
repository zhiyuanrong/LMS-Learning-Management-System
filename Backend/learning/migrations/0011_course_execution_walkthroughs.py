from django.db import migrations

from learning.course_walkthroughs import append_walkthrough_v1, walkthroughs_v1


def add_execution_walkthroughs(apps, schema_editor):
    """Update existing section text only; no lessons, progress or quizzes change."""
    Section = apps.get_model("learning", "LessonSection")
    Course = apps.get_model("learning", "Course")
    db = schema_editor.connection.alias
    examples = walkthroughs_v1()
    course_ids = [
        course.pk for course in Course.objects.using(db).all()
        if "".join(course.course_code.split()).upper() in {"ICS31", "ICS32", "ICS33"}
    ]
    updated = []
    sections = (
        Section.objects.using(db)
        .filter(lesson__course_id__in=course_ids)
        .select_related("lesson__course")
        .select_for_update()
    )
    for section in sections:
        key = (
            "".join(section.lesson.course.course_code.split()).upper(),
            section.lesson.lesson_name,
            section.title,
        )
        body = examples.get(key)
        if body is None:
            continue
        new_text = append_walkthrough_v1(section.text, body)
        if new_text != section.text:
            section.text = new_text
            updated.append(section)
    if updated:
        Section.objects.using(db).bulk_update(updated, ["text"], batch_size=20)


class Migration(migrations.Migration):
    dependencies = [("learning", "0010_quiz_grading_queue")]
    # Leave educational text in place on rollback; no schema changes to undo.
    operations = [migrations.RunPython(add_execution_walkthroughs, migrations.RunPython.noop)]
