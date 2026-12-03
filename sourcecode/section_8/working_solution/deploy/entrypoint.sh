#!/bin/sh
# Container entrypoint: apply migrations, then exec the CMD (gunicorn).
# Keeping migrations here makes `docker compose up` a one-step deployment.
# For multiple web replicas, run migrations once as a separate job instead.
set -eu

echo "Applying database migrations..."
python manage.py migrate --noinput

echo "Starting: $*"
exec "$@"
