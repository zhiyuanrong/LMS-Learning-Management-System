from secrets import token_urlsafe

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import IntegrityError, connections, transaction


class Command(BaseCommand):
    help = "Create a local SQLite test admin and print its generated password once."

    def handle(self, *args, **options):
        if connections["default"].vendor != "sqlite":
            raise CommandError("Use this command only with the local SQLite database.")

        user_model = get_user_model()
        username = "lms_test_admin"
        email = "lms-test-admin@example.test"
        if user_model.objects.filter(email__iexact=email).exists():
            raise CommandError("The test admin email is already in use. Existing credentials were preserved.")

        password = token_urlsafe(24)
        try:
            with transaction.atomic():
                user_model.objects.create_superuser(username=username, email=email, password=password)
        except IntegrityError as error:
            raise CommandError("The test admin username is already in use. Existing credentials were preserved.") from error

        self.stdout.write(self.style.SUCCESS("Local test admin created."))
        self.stdout.write(f"Django admin username: {username}")
        self.stdout.write(f"LMS sign-in email: {email}")
        self.stdout.write(f"Password: {password}")
