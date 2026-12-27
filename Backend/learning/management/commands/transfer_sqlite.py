"""Copy a consistent SQLite snapshot into a fresh PostgreSQL schema."""
import io
import json
import os
import sqlite3
import tempfile
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path

from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType
from django.core.management import BaseCommand, CommandError, call_command
from django.db import connections, transaction

EXCLUDED = ["contenttypes.contenttype", "auth.permission", "sessions.session"]
SOURCE_ALIAS = "sqlite_transfer"


def create_snapshot(source, backup_dir):
    source = Path(source).resolve()
    if not source.is_file():
        raise CommandError("The SQLite source database does not exist.")
    backup_dir = Path(backup_dir).resolve()
    backup_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
    os.chmod(backup_dir, 0o700)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    snapshot = backup_dir / f"lms-before-postgres-{stamp}.sqlite3"
    fd = os.open(snapshot, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    os.close(fd)
    from contextlib import closing
    with closing(sqlite3.connect(source.as_uri() + "?mode=ro", uri=True)) as original:
        with closing(sqlite3.connect(snapshot)) as backup:
            original.backup(backup)
    return snapshot


def add_source_connection(snapshot):
    config = deepcopy(connections.databases["default"])
    config.update({
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": snapshot.as_uri() + "?mode=ro",
        "USER": "", "PASSWORD": "", "HOST": "", "PORT": "",
        "OPTIONS": {"uri": True},
        "CONN_MAX_AGE": 0,
    })
    connections.databases[SOURCE_ALIAS] = config


def dump_rows(alias):
    buffer = io.StringIO()
    call_command(
        "dumpdata", database=alias, exclude=EXCLUDED,
        use_natural_foreign_keys=True, use_base_manager=True,
        stdout=buffer, verbosity=0,
    )
    return json.loads(buffer.getvalue())


def index_rows(rows):
    # Primary keys are intentionally kept explicit in the fixture.
    return {(row["model"], row["pk"]): row["fields"] for row in rows}


def check_generated_metadata(source, target):
    # Content types and permissions are recreated by migrate, not copied with
    # possibly conflicting IDs. Refuse to lose any non-regenerated metadata.
    for model, fields in (
        (ContentType, ("app_label", "model")),
        (Permission, ("content_type__app_label", "content_type__model", "codename")),
    ):
        original = set(model.objects.using(source).values_list(*fields))
        regenerated = set(model.objects.using(target).values_list(*fields))
        if not original <= regenerated:
            raise CommandError(f"Source has {model.__name__} entries missing in target; review before importing.")


def import_snapshot(snapshot, target="default"):
    add_source_connection(snapshot)
    try:
        if dump_rows(target):
            raise CommandError("Target database already contains application data. No data was overwritten.")
        check_generated_metadata(SOURCE_ALIAS, target)
        source_rows = dump_rows(SOURCE_ALIAS)
        if not source_rows:
            raise CommandError("Source contains no application data.")
        # A private temporary fixture is removed automatically. No data in Git.
        with tempfile.TemporaryDirectory(prefix="lms-db-transfer-") as temp:
            fixture = Path(temp) / "transfer.json"
            fd = os.open(fixture, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
            with os.fdopen(fd, "w", encoding="utf-8") as output:
                json.dump(source_rows, output)
            with transaction.atomic(using=target):
                call_command("loaddata", str(fixture), database=target, verbosity=0)
                if index_rows(dump_rows(target)) != index_rows(source_rows):
                    raise CommandError("Imported data did not match the source; transaction rolled back.")
        return len(source_rows)
    finally:
        connections[SOURCE_ALIAS].close()
        del connections.databases[SOURCE_ALIAS]
        del connections[SOURCE_ALIAS]


class Command(BaseCommand):
    help = "Safely snapshot and transfer SQLite data to an empty PostgreSQL database."

    def add_arguments(self, parser):
        parser.add_argument("--source", required=True)
        parser.add_argument("--backup-dir", required=True)

    def handle(self, *args, **options):
        if connections["default"].vendor != "postgresql":
            raise CommandError("Configure the default database as PostgreSQL before transferring.")
        if dump_rows("default"):
            raise CommandError("Target database already contains application data. No data was overwritten.")
        snapshot = create_snapshot(options["source"], options["backup_dir"])
        self.stdout.write(f"SQLite snapshot saved: {snapshot}")
        count = import_snapshot(snapshot)
        self.stdout.write(self.style.SUCCESS(f"Imported and matched {count} model records. Existing sessions are not transferred."))
