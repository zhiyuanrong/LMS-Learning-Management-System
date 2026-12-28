import logging
import time
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.db import OperationalError, connection
from django.utils import timezone

from learning.models import QuizGradingJob
from learning.quiz_queue import run_one

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = "Consume durable quiz jobs sequentially on a trusted backend process."

    def add_arguments(self, parser):
        parser.add_argument("--once", action="store_true")

    def handle(self, *args, **options):
        delay = 1
        next_cleanup = 0
        self.stdout.write("Quiz grading queue worker ready.")
        while True:
            worked = False
            try:
                # Keep latest results in QuizCompletion, not an unbounded history of job payloads.
                if time.monotonic() >= next_cleanup:
                    cutoff = timezone.now() - timedelta(days=7)
                    ids = list(QuizGradingJob.objects.filter(status__in=["completed", "failed"],
                               updated_at__lt=cutoff).values_list("pk", flat=True)[:500])
                    QuizGradingJob.objects.filter(pk__in=ids, status__in=["completed", "failed"]).delete()
                    next_cleanup = time.monotonic() + 3600
                worked = run_one()
                delay = 1 if worked else min(5, delay + 1)
            except OperationalError:
                connection.close()
                logger.warning("Quiz queue database unavailable; retrying.")
                delay = min(15, delay * 2)
            if options["once"]:
                return
            if not worked:
                time.sleep(delay)
