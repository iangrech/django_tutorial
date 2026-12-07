# DjangoFinSim - Section 9: public deployment

A production-ready version of the cumulative DjangoFinSim app. It keeps the
Section 8 headquarters map and API, hardens Django settings, serves static
files with WhiteNoise and ships the assets needed to run it behind Nginx on
Linux, Windows or macOS.

## Features

- Environment-driven settings with **DEBUG off by default**.
- `DJANGO_SECRET_KEY` is mandatory whenever `DEBUG=0` (the app fails fast).
- `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, secure cookies, HSTS, SSL redirect
  and proxy-header toggles.
- WhiteNoise static serving, PostgreSQL by default, gunicorn in production.
- Public health check at `/healthz/` (runs `SELECT 1`; 503 if the DB is down).
- Dockerfile + `docker-compose.prod.yml` (Postgres + web).
- `deploy/nginx.conf` (TLS + HTTP->HTTPS + ACME), `deploy/djangofinsim.service`
  (systemd), `deploy/README.md` (Linux/Windows/macOS, backups, renewals).
- Tests still run with `USE_SQLITE=1`.

Deployment instructions live in **[`deploy/README.md`](deploy/README.md)**.

## Local development

```bash
python -m venv .venv
source .venv/bin/activate             # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env                  # SQLite + DEBUG for local work
python manage.py migrate
python manage.py seed_demo_data --with-demo-user
python manage.py runserver
```

Log in with `demo` / `demo-password-123` (change or remove it afterwards).
To use PostgreSQL locally, run `docker compose up -d`, disable `USE_SQLITE` in
`.env`, then `python manage.py migrate`.

## Production quick start

```bash
cp .env.production.example .env.production
chmod 600 .env.production
# edit it: secret key, domain, DB password, ALLOWED_HOSTS, CSRF origins
docker compose -f docker-compose.prod.yml up -d --build
curl -i http://127.0.0.1:8000/healthz/
```

Then install `deploy/nginx.conf` on the host and obtain a certificate (see
`deploy/README.md` and Section 10). For bare metal, follow the Ubuntu steps in
`deploy/README.md`: venv, `/etc/djangofinsim/djangofinsim.env`, `migrate`,
`collectstatic`, systemd, Nginx.

Generate the secret with:

```bash
python -c "import secrets; print(secrets.token_urlsafe(64))"
```

## Routes

| URL | Auth | Purpose |
| --- | --- | --- |
| `/` | login | Dashboard |
| `/stocks/`, `/stocks/<symbol>/` | login | Tickers + HQ map |
| `/login/`, `/logout/` | - | Authentication |
| `/api/tickers/`, `/api/prices/` | public read | Read-only API |
| `/api/schema/`, `/api/docs/` | public | OpenAPI schema + local explorer |
| `/healthz/` | public | Liveness/readiness (DB check) |
| `/admin/` | staff | Django admin |

## Commands

```bash
python manage.py seed_demo_data [--days N] [--with-demo-user]
python manage.py fetch_prices [--symbols AAPL,MSFT]
python manage.py collectstatic --noinput
python manage.py migrate
```

## Validation

```bash
USE_SQLITE=1 python manage.py check
USE_SQLITE=1 python manage.py test
USE_SQLITE=1 python manage.py collectstatic --noinput --dry-run
```

Production defaults are exercised by `ProductionSettingsTests`; health checks
by `HealthCheckTests`. The full suite never calls the network.

## Layout

```
config/                 settings, URLs, WSGI/ASGI
stocks/                 models, views (incl. healthz), commands, templates, tests
api/                    DRF viewsets + OpenAPI explorer
deploy/                 nginx.conf, djangofinsim.service, entrypoint.sh, README.md
Dockerfile              production image (non-root, collectstatic, gunicorn)
docker-compose.prod.yml Postgres + web
.env.production.example production environment template
```
