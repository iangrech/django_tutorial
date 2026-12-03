# DjangoFinSim - Section 8 skeleton (production deployment exercise)

A runnable starting point for making the DjangoFinSim app public. The app is the
cumulative Section 7 project (with the map exercise still marked TODO); this
section is about deployment, security settings, static files and health checks.

## Run the scaffold

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py seed_demo_data --with-demo-user
python manage.py runserver
```

## Tasks

1. Harden `config/settings.py` (DEBUG, secret key, hosts, cookies, HSTS,
   proxy headers, WhiteNoise, logging).
2. Implement `/healthz/` (currently a placeholder returning `"todo"`).
3. Add the deployment assets listed in [`deploy/README.md`](deploy/README.md):
   Dockerfile, compose file, Nginx, systemd, production env template and docs.
4. Add smoke tests for healthz and production settings.

## Routes

`/`, `/stocks/`, `/stocks/<symbol>/`, `/login/`, `/api/tickers/`,
`/api/prices/`, `/api/schema/`, `/api/docs/`, `/admin/`, plus the `/healthz/`
placeholder.

## Checks

```bash
USE_SQLITE=1 python manage.py check
USE_SQLITE=1 python manage.py test
```
