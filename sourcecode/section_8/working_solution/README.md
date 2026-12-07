# DjangoFinSim - Section 8: Google Maps company headquarters

A small, cumulative Django project for the tutorial. It tracks five companies,
stores daily price snapshots and shows each company's headquarters on a map.

## What this section adds

- `Ticker` headquarters fields: `hq_name`, `hq_address`, `latitude`, `longitude`
  (migration `stocks/0002_ticker_hq_location.py`, with a data backfill).
- A Google Maps JavaScript API map with a pin on `/stocks/<symbol>/`.
- A no-key fallback using an OpenStreetMap embed, clearly labelled on the page.
- Login-protected stock pages, a seeded demo dataset and a read-only API.

## Quick start (SQLite, no PostgreSQL)

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env             # USE_SQLITE=1 is already set
python manage.py migrate
python manage.py seed_demo_data --with-demo-user
python manage.py runserver
```

Open <http://127.0.0.1:8000/> and log in with `demo` /
`demo-password-123`. Change that password or remove the demo user outside a
local demo.

To use PostgreSQL instead, see "PostgreSQL" below and unset `USE_SQLITE`.

## Routes

| URL | Purpose |
| --- | --- |
| `/` | Dashboard (login required) |
| `/stocks/` | Ticker list (login required) |
| `/stocks/<symbol>/` | Company detail + headquarters map (login required) |
| `/login/`, `/logout/` | Django authentication |
| `/api/tickers/`, `/api/tickers/<symbol>/` | Read-only ticker API |
| `/api/prices/?ticker=AAPL` | Read-only price snapshots |
| `/api/schema/` | OpenAPI 3 schema (drf-spectacular) |
| `/api/docs/` | Self-contained API explorer (no CDN) |
| `/admin/` | Django admin |

The API is read-only and public; the HTML stock pages require a login.

## Models

`Ticker`: `symbol` (unique), `name`, `hq_name`, `hq_address`, `latitude`,
`longitude`, timestamps. Coordinates use `DecimalField(max_digits=9,
decimal_places=6)` so they display exactly as stored.

`PriceSnapshot`: `ticker`, `price`, `observed_at`, `source`; unique on
`(ticker, observed_at, source)` and indexed for newest-first history.

## Management commands

```bash
# Five tickers with real HQ addresses/coordinates + 30 deterministic days.
python manage.py seed_demo_data
python manage.py seed_demo_data --days 45 --with-demo-user

# Optional live quote fetch from Stooq (uses the network; not used by tests).
python manage.py fetch_prices
python manage.py fetch_prices --symbols AAPL,MSFT
```

Demo data uses these headquarters:

| Symbol | HQ | Coordinates |
| --- | --- | --- |
| AAPL | Apple Park, One Apple Park Way, Cupertino, CA | 37.334900, -122.009000 |
| MSFT | One Microsoft Way, Redmond, WA | 47.639600, -122.128400 |
| GOOGL | 1600 Amphitheatre Parkway, Mountain View, CA | 37.422000, -122.084100 |
| AMZN | 410 Terry Avenue North, Seattle, WA | 47.622500, -122.336200 |
| TSLA | 1 Tesla Road, Austin, TX | 30.223400, -97.617300 |

## Google Maps setup and key restriction

1. In the Google Cloud console create (or select) a project.
2. Enable **Maps JavaScript API** and set up billing/alerts.
3. Create an API key, then restrict it:
   - **Application restrictions:** HTTP referrers. Add only the hosts that
     serve this app, e.g. `http://127.0.0.1:8000/*` for local development and
     `https://stocks.example.com/*` in production.
   - **API restrictions:** limit the key to *Maps JavaScript API* only.
   - Keep quotas and billing alerts low; rotate the key if it leaks.
4. Put it in `.env` (never in Git):

   ```dotenv
   GOOGLE_MAPS_API_KEY=your-browser-key
   ```

   `.env.example` contains an empty placeholder, and `.env` is ignored by
   `.gitignore`.

The key is necessarily visible to browsers, so restrictions - not secrecy - are
what protect it. Do not reuse a server-side key here.

Without a key the detail page shows the headquarters address and an
OpenStreetMap iframe with a pin, plus a visible note explaining how to enable
Google Maps. No Google request is made in that branch. Server-side tests never
make map/network calls.

## PostgreSQL

```bash
docker compose up -d          # starts postgres:16 with the djangofinsim database
cp .env.example .env
# edit .env: remove/disable USE_SQLITE, keep the POSTGRES_* values
python manage.py migrate
python manage.py seed_demo_data --with-demo-user
python manage.py runserver
```

`db/schema.sql` is a reference version of the two tables; Django migrations
remain the source of truth.

## Tests

```bash
USE_SQLITE=1 python manage.py check
USE_SQLITE=1 python manage.py test
```

The suite covers the model, login protection, map container/HQ content, the
Google-key branch, the OpenStreetMap fallback, no-network rendering, command
idempotency and the API/docs routes.

## Project layout

```
config/                 settings, URLs, WSGI/ASGI
stocks/                 Ticker/PriceSnapshot models, views, commands, templates, tests
api/                    DRF serializers, viewsets, local API explorer
db/schema.sql           reference PostgreSQL schema
docker-compose.yml      local PostgreSQL
.env.example            safe environment template
```
