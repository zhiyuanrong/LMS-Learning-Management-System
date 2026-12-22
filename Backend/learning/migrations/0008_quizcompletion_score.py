from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("learning", "0007_questions_coding")]

    operations = [
        migrations.AddField(
            model_name="quizcompletion", name="score_correct",
            field=models.PositiveIntegerField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name="quizcompletion", name="score_total",
            field=models.PositiveIntegerField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name="quizcompletion", name="graded_at",
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.AddConstraint(
            model_name="quizcompletion",
            constraint=models.CheckConstraint(
                condition=(
                    models.Q(score_correct__isnull=True, score_total__isnull=True, graded_at__isnull=True)
                    | models.Q(score_correct__isnull=False, score_total__isnull=False,
                               graded_at__isnull=False, score_total__gt=0,
                               score_correct__lte=models.F("score_total"))
                ),
                name="valid_latest_quiz_score",
            ),
        ),
    ]
