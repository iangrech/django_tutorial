# Section 4 — Authentication, registration, and administration (working solution)

A standalone Django 5 project that builds on Section 3: the stock pages now
require login, visitors can register, staff can block users immediately, and
the admin has custom list views and actions. It still includes the ticker
models, Yahoo/demo finance service, commands, and documented DRF API.

## What is inside

| Area | Location |
| --- | --- |
| Project settings/routes | `config/` |
| Login/logout/register/block routes | `config/urls.py`, `stocks/views.py` |
| Models, admin, pages, middleware, forms | `stocks/` |
| Finance service and commands | `stocks/services/`, `stocks/management/commands/` |
| DRF serializers/views/schema | `api/` |
| PostgreSQL DDL | `db/schema.sql` |
| Tests | `stocks/tests.py`, `stocks/tests_auth.py`, `api/tests.py` |

## Quick start with SQLite

```bash
cd working_solution
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
USE_SQLITE=1 python manage.py migrate
USE_SQLITE=1 python manage.py seed_demo_data
USE_SQLITE=1 python manage.py createsuperuser
USE_SQLITE=1 python manage.py runserver
```

Open <http://127.0.0.1:8000/>. You are redirected to login. Create an account
at <http://127.0.0.1:8000/accounts/register/>, or use the superuser you just
created. API docs are public at <http://127.0.0.1:8000/api/docs/>.

Validation commands used for this companion:

```bash
USE_SQLITE=1 python manage.py check
USE_SQLITE=1 python manage.py test
```

## Quick start with PostgreSQL

```bash
cp .env.example .env
docker compose up -d db
# keep USE_SQLITE=0 in .env; defaults match docker-compose.yml
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo_data
python manage.py createsuperuser
python manage.py runserver
```

Use `DATABASE_URL=postgresql://stocks:stocks@127.0.0.1:5432/stocks` instead of
the individual `DB_*` variables if you prefer. `DATABASE_URL` takes precedence;
`USE_SQLITE=1` takes precedence over both. `db/schema.sql` is the plain DDL
equivalent of the app tables for readers/provisioning; normal setup uses
migrations. If you create those tables by hand, use
`python manage.py migrate --fake-initial`.

## Environment and security

Copy `.env.example` to `.env`. Never commit `.env` (it is gitignored).

- `SECRET_KEY` — required when `DEBUG=False`; a clearly marked development-only
  fallback is used under DEBUG.
- `DEBUG` — on by default for the tutorial.
- `ALLOWED_HOSTS` — comma-separated host names.
- `USE_SQLITE`, `DB_*`, `DATABASE_URL` — database selection.
- `SESSION_COOKIE_SECURE` / `CSRF_COOKIE_SECURE` — default to on when
  `DEBUG=False`; set for your TLS deployment.
- `SECURE_SSL_REDIRECT`, `SECURE_HSTS_SECONDS`, `SECURE_HSTS_INCLUDE_SUBDOMAINS`,
  `SECURE_HSTS_PRELOAD`, `CSRF_TRUSTED_ORIGINS` — production HTTPS options.

Security defaults in `config/settings.py`:

- CSRF middleware is enabled; every POST form in the templates includes
  `{% csrf_token %}`.
- Session and CSRF cookies are `HttpOnly`, `SameSite=Lax`, and secure outside
  DEBUG. Clickjacking protection is `DENY`.
- All four Django password validators are enabled. Registration uses
  `UserCreationForm`, so validation runs server-side before the user is saved.
- `LOGIN_URL`/`LOGIN_REDIRECT_URL` and Django's `@login_required` decorator
  keep anonymous visitors out of the stock pages.
- No production secret is stored in the repository.

## Authentication flows and routes

| Route | Method | Access | Purpose |
| --- | --- | --- | --- |
| `/accounts/login/` | GET/POST | public | Django `LoginView` |
| `/accounts/logout/` | POST | authenticated | Django `LogoutView`, clears session and shows `registration/logout.html` |
| `/accounts/register/` | GET/POST | public | `UserCreationForm`; creates active user, logs them in, success message |
| `/accounts/block/` | GET/POST | staff only | block/unblock a username; non-staff receive 403 |
| `/` | GET | login required | ticker home/dropdown |
| `/stocks/<symbol>/` | GET | login required | history table |
| `/admin/` | — | staff | ticker/user admin |

Login required is implemented with Django's `@login_required` decorator on both
page views. Registration logs the new user in immediately with `login()`;
the success message is rendered on the next page. Logout is a POST form in the
navigation bar.

### Blocking behavior

- Blocking sets `User.is_active = False`. Django's `ModelBackend` already
  refuses login for inactive users.
- `stocks.middleware.DeactivatedUserLogoutMiddleware` catches the stale
  `_auth_user_id` left in an existing session when the account's backend user
  becomes unavailable. It calls `logout()` immediately, clears the session, and
  adds a warning message. The user cannot keep browsing an open tab.
- Staff can block/unblock from `/accounts/block/`, the admin user changelist
  actions (custom `CustomUserAdmin`), or the shell commands below.
- Staff cannot block themselves from the web page; only superusers can change
  staff or superuser accounts there.

## Commands

```bash
python manage.py seed_demo_data          # 5 demo tickers, 30 business days
python manage.py seed_demo_data --days 90
python manage.py fetch_prices AAPL MSFT
python manage.py fetch_prices --tickers AAPL,MSFT,TSLA
python manage.py block_user ada          # is_active=False
python manage.py unblock_user ada        # is_active=True
```

All quote network calls use a short timeout and User-Agent. On failure the
finance service falls back to deterministic demo data labelled
`source="demo"`, `is_demo=true`; the API and HTML show that label.

## Routes, models, and API

Server-rendered (Django ORM):

- `GET /` — dropdown plus latest stored price per ticker (`/?symbol=AAPL`
  redirects to detail).
- `GET /stocks/<symbol>/?limit=30` — history table, newest first (1–200).
- `/admin/` — custom ticker and user admin.

REST API (public; DRF + drf-spectacular):

- `GET /api/tickers/`
- `GET /api/prices/<symbol>/?limit=30` (limit 1–500; JSON array)
- `GET /api/quote/<symbol>/` (live quote or labelled demo fallback)
- `GET /api/schema/`, `GET /api/docs/`

The tutorial's two ways to read the same stock data are real:

```bash
# Server-side ORM route (login-protected; render HTML in a browser)
curl -b cookies.txt http://127.0.0.1:8000/stocks/AAPL/

# API route (JSON)
curl -s 'http://127.0.0.1:8000/api/prices/AAPL/?limit=5'
curl -s http://127.0.0.1:8000/api/quote/AAPL/
```

Models are unchanged from Section 3: `Ticker` (unique symbol, name, created_at)
and `PriceSnapshot` (ticker FK `prices`, decimal price, observed_at, source,
unique ticker + observed_at, newest-first ordering, indexes). Migrations and
`.env.example`, `docker-compose.yml`, and `db/schema.sql` are included.

## Tests

The suite uses SQLite and mocks network operations. It covers model
constraints, commands, pages, API filters/schema, anonymous redirects, login,
registration validation, blocked login, active-session invalidation,
staff-only blocking, admin actions, and block/unblock commands:

```bash
USE_SQLITE=1 python manage.py test
```
