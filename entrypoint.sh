#!/bin/sh
# Apply migrations, then replace this shell with gunicorn so it receives SIGTERM.
set -eu

debug_value=$(printf '%s' "${DEBUG:-}" | tr '[:upper:]' '[:lower:]')
case "$debug_value" in
  false|0|no|off)
    if [ -z "${DATABASE_URL:-}" ] && [ -z "${DATABASE_NAME:-}" ]; then
      echo "DATABASE_URL or DATABASE_NAME is required when DEBUG is false." >&2
      exit 1
    fi
    ;;
esac

python manage.py migrate --noinput

# Render sets WEB_CONCURRENCY / RENDER_WEB_CONCURRENCY from the compute plan.
# The free plan has 512 MB, so fall back to one worker when those are absent.
if [ -n "${WEB_CONCURRENCY:-}" ]; then
  workers=$WEB_CONCURRENCY
elif [ -n "${RENDER_WEB_CONCURRENCY:-}" ]; then
  workers=$RENDER_WEB_CONCURRENCY
elif [ "${RENDER:-}" = "true" ]; then
  workers=1
else
  workers=2
fi
case "$workers" in
  ''|*[!0-9]*)
    workers=1
    ;;
esac
if [ "$workers" -lt 1 ]; then
  workers=1
fi

exec gunicorn healthcare_backend.wsgi:application \
  --bind "0.0.0.0:${PORT:-8000}" \
  --workers "$workers" \
  --timeout "${GUNICORN_TIMEOUT:-120}" \
  --forwarded-allow-ips="*" \
  --access-logfile - \
  --error-logfile -
