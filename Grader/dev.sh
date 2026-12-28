#!/bin/sh
# Local development only. Run the worker on the host, not with a mounted Docker socket.
set -eu

ROOT=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd)
cd "$ROOT"
ENV_FILE="$ROOT/Grader/.env.local"
export LMS_GRADER_IMAGE="${LMS_GRADER_IMAGE:-lms-python-grader:local}"

require_docker() {
    if ! command -v docker >/dev/null 2>&1 || ! docker info >/dev/null; then
        printf '%s\n' "Start Docker Desktop and confirm docker info works, then try again." >&2
        exit 1
    fi
}

load_config() {
    if [ ! -f "$ENV_FILE" ]; then
        printf '%s\n' "Run sh Grader/dev.sh setup first." >&2
        exit 1
    fi
    # Generated locally by setup, contains one random secret. Never commit it.
    . "$ENV_FILE"
    export LMS_GRADER_TOKEN
    export LMS_DOCKER_GRADER_URL="http://127.0.0.1:8765"
}

case "${1:-help}" in
    setup)
        require_docker
        if [ ! -f "$ENV_FILE" ]; then
            (umask 077; set -C; python3 -c 'import secrets; print("LMS_GRADER_TOKEN=" + secrets.token_hex(32))' > "$ENV_FILE")
        fi
        chmod 600 "$ENV_FILE"
        docker build --pull -t "$LMS_GRADER_IMAGE" Grader
        printf '%s\n' "Ready. Start the worker: sh Grader/dev.sh worker"
        ;;
    worker)
        require_docker
        load_config
        exec python3 Grader/server.py
        ;;
    backend|manage|queue)
        load_config
        cd Backend
        if [ ! -x .venv/bin/python ]; then
            printf '%s\n' "Create and install dependencies in Backend/.venv first." >&2
            exit 1
        fi
        if [ "$1" = manage ]; then
            shift
            exec .venv/bin/python manage.py "$@"
        fi
        if [ "$1" = queue ]; then
            exec .venv/bin/python manage.py run_quiz_queue
        fi
        exec .venv/bin/python manage.py runserver
        ;;
    smoke)
        load_config
        shift
        exec python3 Grader/smoke.py --http "$@"
        ;;
    smoke-direct)
        require_docker
        shift
        exec python3 Grader/smoke.py "$@"
        ;;
    test)
        exec python3 -m unittest discover -s Grader -p 'test_*.py'
        ;;
    image)
        require_docker
        docker image inspect "$LMS_GRADER_IMAGE" --format '{{.Id}} {{.Config.User}}'
        ;;
    containers)
        require_docker
        docker ps -a --filter label=lms.local-grader=true
        ;;
    help)
        printf '%s\n' "Usage: sh Grader/dev.sh {setup|worker|backend|queue|manage <command>|smoke [--quick]|smoke-direct [--quick]|test|image|containers}"
        ;;
    *)
        printf '%s\n' "Unknown command. Run sh Grader/dev.sh help." >&2
        exit 2
        ;;
esac
