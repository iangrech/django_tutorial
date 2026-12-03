# Section 5 — Matplotlib price charts (working solution)

A small Django stock tracker. Logged-in users browse tickers, select a time
range, and view a server-generated PNG line chart followed by the underlying
price table. The section also includes a PostgreSQL-ready project, management
commands, an authenticated UI, and a read-only DRF API with Swagger docs.

## What this solution demonstrates

- `?period=1d|1w|1m|1y` range selection, defaulting to `1m`.
- Matplotlib chart generation in `stocks/services/charts.py` using the
  **headless Agg backend** and an in-memory `BytesIO` buffer.
- Date-aware x-axis labels, title, axis labels, grid, and a friendly
  no-data placeholder chart.
- `GET /stocks/<symbol>/chart.png` serves `image/png`; no chart files are
  written to disk.
- Page controls preserve the selected range and a data table appears below
  the chart.
- Yahoo Finance chart API fetching with a deterministic, labelled `demo`
  fallback so the tutorial works offline.
- Login-required stock pages, admin, PostgreSQL or SQLite, migrations, and
  tests.

## Project layout

```
config/                 Django project settings and root URLs
stocks/
  services/finance.py   Yahoo fetching + deterministic demo prices
  services/charts.py    Matplotlib Agg rendering into BytesIO
  views.py              dashboard, detail page, chart endpoint
  management/commands/  seed_demo_data, fetch_prices
  templates/            full HTML pages and login page
api/                    DRF serializers/views + drf-spectacular docs
static/css/styles.css   simple custom CSS (no Bootstrap required)
db/schema.sql           PostgreSQL DDL reference
```

## Quick start (SQLite, no Postgres required)

From this `working_solution/` directory:

```bash
source ../../../../.venv/bin/activate      # or your own virtualenv
pip install -r requirements.txt

export USE_SQLITE=1
python manage.py migrate
python manage.py seed_demo_data
python manage.py runserver
```

Open <http://127.0.0.1:8000/>; you will be redirected to the login page.

### Create a test superuser

```bash
export USE_SQLITE=1
DJANGO_SUPERUSER_PASSWORD='change-me-now' \
  python manage.py createsuperuser --noinput \
  --username demo --email demo@example.com
```

Then log in at `/login/` with `demo` / `change-me-now`. Staff users can also
open `/admin/`. For a normal learner account, create one in the admin first;
Section 6 adds a public registration page that collects email addresses.

## Quick start (PostgreSQL)

```bash
cp .env.example .env
docker compose up -d
# edit .env if your database settings differ
python manage.py migrate
python manage.py seed_demo_data
python manage.py runserver
```

Settings read `USE_SQLITE`, `DATABASE_URL`, or the individual `DB_NAME`,
`DB_USER`, `DB_PASSWORD`, `DB_HOST`, and `DB_PORT` variables. A local `.env`
file is loaded automatically and existing environment variables take
precedence. Set `USE_SQLITE=1` for tests and classroom demos.

## Routes

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/` | Redirect to `/stocks/` |
| GET | `/stocks/` | Dashboard (login required) |
| GET | `/stocks/<symbol>/` | Chart page, `?period=1d\|1w\|1m\|1y` |
| GET | `/stocks/<symbol>/chart.png` | Server-rendered PNG (login required) |
| GET/POST | `/login/`, `/logout/` | Django authentication |
| GET | `/admin/` | Ticker, price, and user admin |
| GET | `/api/tickers/` | DRF ticker list with latest price |
| GET | `/api/tickers/<symbol>/prices/` | Price history JSON |
| GET | `/api/docs/` | Swagger UI |
| GET | `/api/schema/` | OpenAPI schema |

## Management commands

```bash
# Deterministic offline demo data (5 tickers, daily + recent hourly prices)
python manage.py seed_demo_data
python manage.py seed_demo_data --days 120

# Try Yahoo Finance; fall back to labelled demo data when offline
python manage.py fetch_prices --range 1mo
python manage.py fetch_prices --symbol AAPL --symbol MSFT
```

## Charts and headless Matplotlib

`stocks/services/charts.py` selects the non-interactive `Agg` backend before
it imports Matplotlib, creates a `Figure`/`FigureCanvasAgg`, writes PNG bytes
into `BytesIO`, and returns the buffer to the view. This is safe on headless
servers, containers, and CI: there is no GUI, no `plt.show()`, and no
server-side image file. Matplotlib's cache directory is redirected to a
writable temp directory so a read-only home directory does not break
rendering.

If Yahoo is unreachable, `finance.py` generates reproducible prices from a
SHA-256 seed of the ticker and labels them with `source="demo"`.

## Tests

Tests use SQLite and never call the network (the seed command is offline and
the fetch command is mocked where needed):

```bash
export USE_SQLITE=1
python manage.py check
python manage.py test
```

The suite checks the PNG response and content type, bad ticker 404s, range
controls and chart image on the page, period fallback, no-data states, seeded
demo data, API JSON, and Swagger availability.

## Notes for learners

- The `period` value is validated against a whitelist; an unknown value falls
  back to the default one-month view.
- Chart endpoints are login-protected along with the stock pages.
- `LoginView` uses `stocks/templates/registration/login.html`; authenticated
  requests to stock pages are required.
- The data model uses a unique constraint on `(ticker, observed_at)` so
  repeated fetches are idempotent.
