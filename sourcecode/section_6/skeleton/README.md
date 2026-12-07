# Section 6 skeleton — Matplotlib price charts

This is a **runnable scaffold**, not the completed solution. Login, ticker
models, demo data, range selection, the detail page, the API, and the chart
endpoint route are wired up. The Matplotlib rendering challenge is left as a
TODO.

## What is already provided

- Django project (`config`), apps `stocks` and `api`, migrations, admin.
- `Ticker` and `PriceSnapshot` models with the unique
  `(ticker, observed_at)` constraint.
- SQLite/PostgreSQL settings, `.env.example`, `docker-compose.yml`, and
  `db/schema.sql`.
- `seed_demo_data` (offline deterministic demo data) and `fetch_prices`
  (Yahoo chart API with a labelled demo fallback).
- Login-required stock dashboard and detail page, working period links
  (`?period=1d|1w|1m|1y`), plain data table, and login template.
- DRF API and Swagger at `/api/docs/`.
- A chart endpoint at `/stocks/<symbol>/chart.png` that currently returns
  HTTP 501 with a TODO message.

## Your challenge

Implement `render_price_chart()` in `stocks/services/charts.py`:

- select the headless **Agg** Matplotlib backend before importing pyplot or
  backend modules;
- plot the snapshot prices with a date-aware x-axis, title, axis labels, and
  grid;
- handle empty snapshot lists gracefully;
- render to an in-memory `BytesIO` buffer and return it;
- never write an image file to disk.

Then update `stocks/templates/stocks/stock_detail.html` to show the chart
image instead of the scaffold panel, and add/restore the tests described in
`stocks/tests.py`.

The completed implementation and full test suite are in
`../working_solution/`.

## Quick start

```bash
source ../../../../.venv/bin/activate      # or use your own environment
pip install -r requirements.txt

export USE_SQLITE=1
python manage.py migrate
python manage.py seed_demo_data
python manage.py runserver
```

Create a test superuser for the login page:

```bash
export USE_SQLITE=1
DJANGO_SUPERUSER_PASSWORD='change-me-now' \
  python manage.py createsuperuser --noinput \
  --username demo --email demo@example.com
```

Log in at `/login/` and open `/stocks/`.

## Routes to explore

| Path | Status |
| --- | --- |
| `/stocks/` | Working dashboard |
| `/stocks/<symbol>/` | Working page; chart panel is TODO |
| `/stocks/<symbol>/chart.png` | Route exists, returns 501 until implemented |
| `/login/` | Working login page |
| `/admin/` | Working admin |
| `/api/docs/` | Working Swagger UI |

## Validation

```bash
export USE_SQLITE=1
python manage.py check
python manage.py test
```

The scaffold has no chart implementation yet; the working solution's README
documents the complete feature set and test coverage.
