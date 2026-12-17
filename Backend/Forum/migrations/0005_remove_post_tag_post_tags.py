from django.db import migrations, models


def copy_tags(apps, schema_editor):
    posts = apps.get_model("Forum", "Post").objects.using(schema_editor.connection.alias)
    for tag in posts.order_by().values_list("tag", flat=True).distinct().iterator():
        posts.filter(tag=tag).update(tags=[tag] if tag else [])


def restore_primary_tag(apps, schema_editor):
    posts = apps.get_model("Forum", "Post").objects.using(schema_editor.connection.alias)
    for post in posts.only("pk", "tags").iterator():
        posts.filter(pk=post.pk).update(tag=post.tags[0] if post.tags else "General")


class Migration(migrations.Migration):
    dependencies = [("Forum", "0004_bookmark")]

    operations = [
        migrations.AddField("post", "tags", models.JSONField(blank=True, default=list)),
        migrations.RunPython(copy_tags, restore_primary_tag),
        migrations.RemoveField("post", "tag"),
    ]
