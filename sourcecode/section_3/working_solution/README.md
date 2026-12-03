# Section 3 — Stocks browser and API (working solution)

A standalone Django 5 project that stores tickers and price snapshots, renders
server-side pages, and exposes a documented DRF API. Finance data comes from
Yahoo's public chart endpoint with a deterministic demo fallback.

## What is inside

| Area | Location |
| --- | --- |
| Project settings/routes | `config/` |
| `Ticker` / `PriceSnapshot` models, admin, pages | `stocks/` |
| Yahoo + demo finance service | `stocks/services/finance.py` |
| Commands | `stocks/management/commands/` |
| DRF serializers/views/schema | `api/` |
| PostgreSQL DDL | `db/schema.sql` |
| Tests | `stocks/tests.py`, `api/tests.py` |

## Quick start with SQLite (no server required)

```bash
cd working_solution
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env      # optional; SQLite ignores the Postgres values
USE_SQLITE=1 python manage.py migrate
USE_SQLITE=1 python manage.py seed_demo_data
USE_SQLITE=1 python manage.py runserver
```

Open <http://127.0.0.1:8000/>. API docs are at <http://127.0.0.1:8000/api/docs/>.

Run the checks used for this companion:

```bash
USE_SQLITE=1 python manage.py check
USE_SQLITE=1 python manage.py test
```

## Quick start with PostgreSQL

1. Start the database with the bundled Compose file:

   ```bash
   cp .env.example .env
   docker compose up -d db
   ```

2. Make sure `.env` has `USE_SQLITE=0` and the Postgres values (defaults match
   `docker-compose.yml`: database/user/password `stocks` on port 5432).

3. Install, migrate, and run:

   ```bash
   pip install -r requirements.txt
   python manage.py migrate
   python manage.py seed_demo_data
   python manage.py createsuperuser
   python manage.py runserver
   ```

You can use `DATABASE_URL=postgresql://stocks:stocks@127.0.0.1:5432/stocks`
instead of `DB_NAME`/`DB_USER`/`DB_PASSWORD`/`DB_HOST`/`DB_PORT`. `DATABASE_URL`
takes precedence; `USE_SQLITE=1` takes precedence over both.

`db/schema.sql` is the plain PostgreSQL equivalent of the app tables. Normal
setup should use migrations. If you provision those tables manually, run
`python manage.py migrate --fake-initial` so Django records the initial stocks
migration.

## Environment variables

Copy `.env.example` to `.env`. Key settings:

- `SECRET_KEY` — required when `DEBUG=False`; a dev-only fallback is used under DEBUG.
- `DEBUG` — `1` by default; set `0` for production.
- `ALLOWED_HOSTS` — comma-separated.
- `USE_SQLITE` — `1` for a local SQLite file.
- `DB_*` — Postgres connection.
- `DATABASE_URL` — optional Postgres/sqlite URL.

## Models

- `Ticker`: unique `symbol`, `name`, `created_at`, ordered by symbol.
- `PriceSnapshot`: ticker FK (`related_name="prices"`), `Decimal(12,4)` price,
  timezone-aware `observed_at`, `source`; unique on ticker + observed_at,
  newest-first ordering, and history indexes.

Admin is enabled for both models at `/admin/`.

## Commands

```bash
# Five familiar tickers, 30 business days of deterministic demo history.
python manage.py seed_demo_data
python manage.py seed_demo_data --days 90

# Fetch and upsert current quotes. Both forms can be combined.
python manage.py fetch_prices AAPL MSFT
python manage.py fetch_prices --tickers AAPL,MSFT,TSLA
```

Yahoo requests use a short timeout and a User-Agent. If the network is
unavailable, the service returns generated demo data and labels it
`source="demo"`, `is_demo=true`; the command prints `DEMO` for those rows.

## Routes

Server-rendered (Django ORM):

- `GET /` — home with ticker dropdown and latest stored price.
  `/?symbol=AAPL` redirects to the detail page.
- `GET /stocks/<symbol>/` — history table, newest first, optional `?limit=`.
- `/admin/`.

REST API (DRF + drf-spectacular):

- `GET /api/tickers/`
- `GET /api/prices/<symbol>/?limit=30` (limit 1–500; returns a JSON array)
- `GET /api/quote/<symbol>/` (live quote, or labelled demo fallback)
- `GET /api/schema/` and interactive `GET /api/docs/`

The tutorial's two ways to read the same data are real:

```bash
# Server-side ORM route (renders HTML)
curl -s http://127.0.0.1:8000/stocks/AAPL/ | head

# API route (returns JSON)
curl -s 'http://127.0.0.1:8000/api/prices/AAPL/?limit=5'
curl -s http://127.0.0.1:8000/api/quote/AAPL/
```

## Tests

The suite uses SQLite, mocks all network calls, and covers model constraints,
management commands, pages, API filters/errors, and schema/docs:

```bash
USE_SQLITE=1 python manage.py test
```
