from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("learning", "0006_sectionquestion_quizcompletion")]

    operations = [
        migrations.AddField(model_name="questions", name="kind",
            field=models.CharField(choices=[("mc", "Multiple choice"), ("coding", "Coding")], default="mc", max_length=10)),
        migrations.AddField(model_name="questions", name="reference_solution", field=models.TextField(blank=True)),
        migrations.AddField(model_name="questions", name="test_code", field=models.TextField(blank=True)),
    ]
