#!/usr/bin/env bash
# Render Linux: supervise the web process and the queue consumer together.
set -euo pipefail
python manage.py migrate --noinput
python manage.py run_quiz_queue &
worker_pid=$!
gunicorn config.wsgi:application --bind "0.0.0.0:${PORT:-10000}" --workers 1 --threads 4 --timeout 60 &
web_pid=$!
shutdown() {
    kill -TERM "$worker_pid" "$web_pid" 2>/dev/null || true
    wait "$worker_pid" "$web_pid" 2>/dev/null || true
}
trap shutdown EXIT
trap 'exit 143' TERM INT
# If either process dies, stop the other so Render restarts the service.
wait -n "$worker_pid" "$web_pid"
exit 1
