"""Re-emphasize lesson prose in place; retain IDs, code, quizzes and progress."""
from django.db import migrations

from learning.course_highlights_v4 import highlight_section


def update_highlights(apps, schema_editor):
    Section = apps.get_model("learning", "LessonSection")
    db = schema_editor.connection.alias
    changes = []
    for section in Section.objects.using(db).select_related("lesson__course").select_for_update():
        course = "".join(section.lesson.course.course_code.split()).upper()
        updated = highlight_section(course, section.title, section.text)
        if updated != section.text:
            section.text = updated
            changes.append(section)
    if changes:
        Section.objects.using(db).bulk_update(changes, ["text"], batch_size=20)


class Migration(migrations.Migration):
    dependencies = [("learning", "0013_course_quiz_audit")]
    operations = [migrations.RunPython(update_highlights, migrations.RunPython.noop)]
