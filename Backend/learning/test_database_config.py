from pathlib import Path
from django.core.exceptions import ImproperlyConfigured
from django.test import SimpleTestCase

from config.database import database_config


class DatabaseConfigTests(SimpleTestCase):
    def test_default_sqlite(self):
        path = Path("/tmp/lms-test")
        db = database_config(path, {})
        self.assertEqual(db["ENGINE"], "django.db.backends.sqlite3")
        self.assertEqual(db["NAME"], path / "db.sqlite3")

    def test_postgres_is_explicit_and_requires_credentials(self):
        with self.assertRaises(ImproperlyConfigured):
            database_config(Path("."), {"LMS_DB_ENGINE": "postgresql"})
        with self.assertRaises(ImproperlyConfigured):
            database_config(Path("."), {"LMS_DB_ENGINE": "postgress"})

    def test_postgres_config(self):
        db = database_config(Path("."), {
            "LMS_DB_ENGINE": "postgresql", "LMS_DB_HOST": "127.0.0.1",
            "LMS_DB_NAME": "lms", "LMS_DB_USER": "test", "LMS_DB_PASSWORD": "not-real",
            "LMS_DB_PORT": "5433", "LMS_DB_SSLMODE": "disable",
        })
        self.assertEqual(db["ENGINE"], "django.db.backends.postgresql")
        self.assertEqual(db["PORT"], "5433")
        self.assertEqual(db["OPTIONS"]["sslmode"], "disable")
