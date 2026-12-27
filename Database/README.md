# Local PostgreSQL for 999 HUB

`Database/compose.yaml` runs PostgreSQL 17 as a separate development service.
The database uses a named volume, `lms-database_lms_pgdata`, so recreating the
container does not erase records. It binds to 127.0.0.1:5433 only. The code grader
remains a separate service and never receives database credentials.

## Connect the backend and preserve data

With Docker Desktop open, from the LMS root:

```sh
Backend/.venv/bin/python -m pip install -r Backend/requirements.txt
sh Database/dev.sh setup
sh Database/dev.sh status
```

Setup generates `Database/.env.local` with a random local password, restricted
permissions, and a git-ignored path. Keep this file and the named volume.
The local bootstrap database user is for development, not production.

**Stop all Django processes and other SQLite writers before switching databases.**
Keep Next.js and the grader running if desired. Take the existing data into the
new, empty PostgreSQL database:

```sh
sh Database/dev.sh transfer
```

The command applies Django migrations, refuses to import over existing application
records, creates a consistent SQLite backup in the private git-ignored
`Database/backups/` directory, imports the data and verifies the exact serialized
records. It preserves primary keys, user password hashes, verification records,
courses, lessons, quiz results, forum posts, groups, bookmarks and admin logs.
Generated content types and permissions are matched against Django migrations;
unexpected source metadata causes a refusal rather than silent loss. Django
sessions are intentionally not copied; sign in again. The original SQLite database
is not modified. A temporary fixture is removed automatically.

Start Django using PostgreSQL and the existing configured grading worker:

```sh
sh Database/dev.sh backend
```

Keep this terminal running. In another terminal:

```sh
sh Database/dev.sh manage check
sh Database/dev.sh manage shell -c 'from django.db import connection; print(connection.vendor)'
```

The second command should print `postgresql`. Sign in, check the dashboard,
submit a quiz, make a test forum post and ensure they persist after a restart.
You may run the full Django suite against PostgreSQL:

```sh
sh Database/dev.sh manage test
```

The tests create a separate test database. They do not use live student records.

## Restart, stop and rollback

- `sh Database/dev.sh up`: start the existing database again.
- `sh Database/dev.sh down`: stop and remove the container, **without removing the volume**.
- `sh Database/dev.sh status`: check the container state.
- `sh Database/dev.sh manage migrate`: apply future Django migrations on PostgreSQL.
- If the initial transfer fails, stop the PostgreSQL-backed Django process and use
  `LMS_DB_ENGINE=sqlite sh Grader/dev.sh backend` to return to the original data.
  Later changes on PostgreSQL do not automatically sync back to SQLite.
- Do not run `docker compose down -v` or delete a database volume to troubleshoot.

## Production

The local container does not make the app publicly deployed. Prefer a managed
PostgreSQL service with backups and private access for launch. Set the backend
host's environment variables:

```sh
LMS_DB_ENGINE=postgresql
LMS_DB_HOST=<managed database hostname>
LMS_DB_PORT=5432
LMS_DB_NAME=<database name>
LMS_DB_USER=<database role>
LMS_DB_PASSWORD=<database password>
LMS_DB_SSLMODE=verify-full
```

Configure the provider's certificate/trust settings and a dedicated least-privilege
application role; never commit credentials or use the local bootstrap superuser
in production. Using verify-full requires server certificate validation and the
provider's CA setup, where applicable. Apply migrations and rehearse a migration
with non-production data before copying real records. Take and test backups.
The current local code grader is not a production security boundary; public
untrusted code execution requires a separately secured worker before launch.
