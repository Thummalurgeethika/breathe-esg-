#!/usr/bin/env bash
set -euo pipefail

python manage.py migrate --noinput

if [[ "${SEED_DEMO:-false}" == "true" ]]; then
  python manage.py seed_demo
fi

exec gunicorn esg_backend.wsgi:application --bind 0.0.0.0:8000 --workers "${WEB_CONCURRENCY:-2}"

