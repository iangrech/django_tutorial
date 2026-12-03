# Section 6 skeleton — email alerts and price emails

This is a **runnable scaffold**, not the completed solution. It contains the
cumulative Section 5 foundation plus the Section 6 data model, routes, forms,
templates, and UI hooks. The chart service, alert save/delete behaviour, email
services, and `check_alerts` command are deliberately left as TODOs.

## Provided foundation

- Django project with `stocks` and `api`, migrations, admin, and login.
- `Ticker`, `PriceSnapshot`, and **`PriceAlert`** models + migration 0002.
- Staff admin registration for every alert.
- Required-email registration page (`/register/`, `/login/`).
- Stock dashboard with a POST "Email prices" button and CSRF token.
- `/alerts/` page with a create form, existing alerts, and delete buttons;
  the view stubs print TODO messages instead of persisting changes.
- `/stocks/<symbol>/chart.png` route currently returns HTTP 501.
- `/stocks/email-prices/` POST route currently redirects with a TODO message.
- Email environment settings and `.env.example` SMTP variables.
- `seed_demo_data` and `fetch_prices` commands; deterministic demo fallback.
- `db/schema.sql` includes the `stocks_pricealert` table.

## TODO challenges

1. **Charts** — implement `render_price_chart()` in
   `stocks/services/charts.py` with headless Matplotlib `Agg` and `BytesIO`,
   then replace the scaffold panel in `stocks/templates/stocks/stock_detail.html`.
2. **Alerts** — in `stocks/views.py`, save new alerts for
   `request.user`, complete owner-safe deletion, and keep POST-only/CSRF
   protections.
3. **Email service** — implement both functions in
   `stocks/services/mailer.py` using Django `send_mail`, plain text, and
   `settings.DEFAULT_FROM_EMAIL`.
4. **Email-prices view** — call the mailer from `email_prices`, handle missing
   email addresses and provider errors, and use Django messages.
5. **check_alerts command** — implement threshold checks, the
   `ALERT_COOLDOWN_HOURS` cooldown, graceful provider failures, stdout
   reporting, and successful-send cooldown updates.
6. **Tests** — follow the checklist in `stocks/tests.py`; the complete suite is
   in `../working_solution/stocks/tests.py`.

## Quick start

```bash
source ../../../../.venv/bin/activate
pip install -r requirements.txt

export USE_SQLITE=1
python manage.py migrate
python manage.py seed_demo_data
python manage.py runserver
```

Create a test superuser:

```bash
export USE_SQLITE=1
DJANGO_SUPERUSER_PASSWORD='change-me-now' \
  python manage.py createsuperuser --noinput \
  --username demo --email demo@example.com
```

Log in at `/login/` or create a user at `/register/`.

## Routes

| Method | Path | Scaffold status |
| --- | --- | --- |
| GET | `/stocks/` | Working dashboard + email button |
| POST | `/stocks/email-prices/` | TODO message (POST + login required) |
| GET/POST | `/alerts/` | Page renders; saving is TODO |
| POST | `/alerts/<pk>/delete/` | Ownership lookup done; delete is TODO |
| GET/POST | `/register/` | Working; email required |
| GET | `/stocks/<symbol>/` | Page renders; chart panel is TODO |
| GET | `/stocks/<symbol>/chart.png` | 501 TODO |
| GET | `/admin/` | Working |
| GET | `/api/docs/` | Working Swagger UI |

## Email settings

The scaffold's `.env.example` already defines the console backend, SMTP
variables (`EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_USE_TLS`, `EMAIL_HOST_USER`,
`EMAIL_HOST_PASSWORD`, `DEFAULT_FROM_EMAIL`), and
`ALERT_COOLDOWN_HOURS=24`. Implement the mailer and command against those
settings. Use the console backend for development and Django's locmem backend
in tests.

## Validation

```bash
export USE_SQLITE=1
python manage.py check
python manage.py test
```

The completed implementation, README, and 39-test suite are in
`../working_solution/`.
