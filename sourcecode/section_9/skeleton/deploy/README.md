# Section 9 deploy TODO checklist

This directory is intentionally almost empty: the deployment assets are the
exercise. Create them here (and at the repository root) with the guidance
below, then test each one.

## Tasks

- [ ] **Production settings** (`config/settings.py`)
  - `DEBUG` defaults to `False`.
  - `DJANGO_SECRET_KEY` is required when `DEBUG=0`; raise
    `ImproperlyConfigured` if it is missing.
  - `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS` come from the environment.
  - `SECURE_SSL_REDIRECT`, secure cookies and HSTS are env-driven.
  - `SECURE_PROXY_SSL_HEADER` is set when behind Nginx.
  - WhiteNoise is in `MIDDLEWARE`; `STATIC_ROOT` and the static storage backend
    are configured.
  - Logging goes to stdout for systemd/Docker.
- [ ] **Health check**: `/healthz/` runs `SELECT 1`, returns 200/503 JSON and
      never requires login.
- [ ] **Dockerfile**: Python 3.12-slim, non-root user, `collectstatic` at build,
      gunicorn `config.wsgi:application`.
- [ ] **docker-compose.prod.yml**: PostgreSQL 16 + web, health checks, named
      volume, web bound to `127.0.0.1:8000`.
- [ ] **deploy/nginx.conf**: HTTP->HTTPS redirect, ACME webroot, TLS server
      block, proxy headers (`X-Forwarded-Proto`).
- [ ] **deploy/djangofinsim.service**: systemd unit with
      `EnvironmentFile=/etc/djangofinsim/djangofinsim.env`, gunicorn, restart policy.
- [ ] **.env.production.example**: every variable documented, no secrets.
- [ ] **README/deploy docs**: Linux (Ubuntu/Nginx/gunicorn), Windows
      (Waitress + IIS/Nginx), macOS (launchd or gunicorn + Nginx), backups,
      `collectstatic`, certificate renewal, health checks.
- [ ] **Tests**: healthz smoke test plus settings checks; keep them runnable
      with `USE_SQLITE=1`.

## Useful commands while building

```bash
USE_SQLITE=1 python manage.py check
USE_SQLITE=1 python manage.py test
USE_SQLITE=1 python manage.py collectstatic --noinput
gunicorn config.wsgi:application --bind 127.0.0.1:8000 --workers 3
curl -i http://127.0.0.1:8000/healthz/
```

See the completed `working_solution/` next door if you get stuck, but try the
checklist first.
