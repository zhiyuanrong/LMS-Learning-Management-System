#!/bin/sh
# Local PostgreSQL only. The grading worker remains separate.
set -eu
ROOT=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd)
cd "$ROOT"
ENV_FILE="$ROOT/Database/.env.local"

require_config() {
    if [ ! -f "$ENV_FILE" ]; then
        printf '%s\n' "Run sh Database/dev.sh setup first." >&2
        exit 1
    fi
}

compose() (
    require_config
    # Explicitly prefer this project's local configuration over inherited variables.
    set -a
    . "$ENV_FILE"
    set +a
    docker compose --project-name lms-database --env-file "$ENV_FILE" -f Database/compose.yaml "$@"
)

load_db() {
    require_config
    . "$ENV_FILE"
    export LMS_DB_ENGINE=postgresql
    export LMS_DB_HOST=127.0.0.1
    export LMS_DB_PORT="${POSTGRES_PORT:-5433}"
    export LMS_DB_NAME="$POSTGRES_DB"
    export LMS_DB_USER="$POSTGRES_USER"
    export LMS_DB_PASSWORD="$POSTGRES_PASSWORD"
    export LMS_DB_SSLMODE=disable
}

manage() {
    load_db
    if [ ! -x Backend/.venv/bin/python ]; then
        printf '%s\n' "Create Backend/.venv and install Backend/requirements.txt first." >&2
        exit 1
    fi
    Backend/.venv/bin/python Backend/manage.py "$@"
}

case "${1:-help}" in
    setup)
        if ! docker info >/dev/null; then
            printf '%s\n' "Open Docker Desktop first." >&2
            exit 1
        fi
        if [ ! -f "$ENV_FILE" ]; then
            (umask 077; set -C; python3 -c 'import secrets; print("POSTGRES_DB=lms\nPOSTGRES_USER=lms\nPOSTGRES_PORT=5433\nPOSTGRES_PASSWORD="+secrets.token_hex(32))' > "$ENV_FILE")
        fi
        chmod 600 "$ENV_FILE"
        compose up -d --wait
        ;;
    up)
        compose up -d --wait
        ;;
    status)
        compose ps
        ;;
    down)
        # Never use -v here: the named database volume must persist.
        compose down
        ;;
    transfer)
        # Stop all SQLite writers before making the migration snapshot.
        if command -v lsof >/dev/null 2>&1 && lsof -nP -iTCP:8000 -sTCP:LISTEN >/dev/null 2>&1; then
            printf '%s\n' "Stop the Django server (Ctrl+C) before transferring data." >&2
            exit 1
        fi
        manage migrate
        manage transfer_sqlite --source "$ROOT/Backend/db.sqlite3" --backup-dir "$ROOT/Database/backups"
        ;;
    backend)
        load_db
        exec sh Grader/dev.sh backend
        ;;
    manage)
        shift
        manage "$@"
        ;;
    help)
        printf '%s\n' "Usage: sh Database/dev.sh {setup|up|status|down|transfer|backend|manage <command>}"
        ;;
    *)
        printf '%s\n' "Unknown command. Run sh Database/dev.sh help." >&2
        exit 2
        ;;
esac
