from django.db import migrations

from learning.course_walkthroughs_v2 import append_examples, walkthroughs_v2


def add_detailed_examples(apps, schema_editor):
    Section = apps.get_model("learning", "LessonSection")
    db = schema_editor.connection.alias
    examples = walkthroughs_v2()
    changed = []
    for section in Section.objects.using(db).select_related("lesson__course").select_for_update():
        course = "".join(section.lesson.course.course_code.split()).upper()
        key = (course, section.lesson.lesson_name, section.title)
        body = append_examples(section.text, examples.get(key, []))
        if body != section.text:
            section.text = body
            changed.append(section)
    if changed:
        Section.objects.using(db).bulk_update(changed, ["text"], batch_size=20)


class Migration(migrations.Migration):
    dependencies = [("learning", "0011_course_execution_walkthroughs")]
    operations = [migrations.RunPython(add_detailed_examples, migrations.RunPython.noop)]
