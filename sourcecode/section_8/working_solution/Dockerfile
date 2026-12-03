# Production image for DjangoFinSim (Section 8).
# Build:  docker build -t djangofinsim:latest .
# Run:    see docker-compose.prod.yml / deploy/README.md

FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    DJANGO_SETTINGS_MODULE=config.settings

WORKDIR /app

# Create an unprivileged runtime user before copying application code.
RUN groupadd --system app \
    && useradd --system --gid app --home-dir /app --shell /usr/sbin/nologin app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# collectstatic runs at build time. It needs importable settings but no
# database, so a throwaway key + SQLite are safe here.
RUN DJANGO_SECRET_KEY=build-only-not-a-runtime-secret \
    USE_SQLITE=1 \
    python manage.py collectstatic --noinput \
    && chmod +x /app/deploy/entrypoint.sh \
    && chown -R app:app /app

USER app

EXPOSE 8000

# Docker marks the container unhealthy if the database is unreachable.
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/healthz/', timeout=3).read()" || exit 1

ENTRYPOINT ["/app/deploy/entrypoint.sh"]
CMD ["gunicorn", "config.wsgi:application", \
     "--bind", "0.0.0.0:8000", \
     "--workers", "3", \
     "--timeout", "60", \
     "--access-logfile", "-", \
     "--error-logfile", "-"]
