from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("learning", "0008_quizcompletion_score")]
    operations = [
        migrations.AddField(
            model_name="quizcompletion", name="latest_review",
            field=models.JSONField(blank=True, null=True),
        ),
    ]
