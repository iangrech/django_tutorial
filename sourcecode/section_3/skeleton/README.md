# Section 3 — Stocks browser and API (skeleton)

A runnable scaffold for the Section 3 project. Infrastructure (settings, env
handling, Postgres/SQLite switching, Docker Compose, URLs, CSS) is ready; the
learning tasks are left as `TODO` comments.

## Start

```bash
cd skeleton
cp .env.example .env
USE_SQLITE=1 python manage.py migrate
USE_SQLITE=1 python manage.py runserver
```

The home page renders (empty until you add data). Use Postgres with
`docker compose up -d db` and `USE_SQLITE=0`, or set `DATABASE_URL`.

## TODO checklist

- [ ] Models: ordering, unique `(ticker, observed_at)`, history index, admin.
- [ ] `stocks/services/finance.py`: Yahoo quote/history + demo fallback.
- [ ] Commands: `seed_demo_data`, `fetch_prices` (positional and `--tickers`).
- [ ] Pages: latest-price annotation, dropdown redirect, limit clamping.
- [ ] API serializers/views and drf-spectacular docs (`/api/docs/`).
- [ ] Tests for models, commands, API, and pages with `USE_SQLITE=1`.

Run `USE_SQLITE=1 python manage.py check` as you work, and generate migrations
after changing models (`python manage.py makemigrations stocks`). The included
initial migration matches the scaffold models. Compare with
`../working_solution/` when you are done.
