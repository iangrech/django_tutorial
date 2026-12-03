# Section 6 — Email alerts and emailed price lists (working solution)

This cumulative project keeps everything from Section 5 (Matplotlib price
charts, range controls, authentication, API, Swagger) and adds transactional
email:

1. **Price alerts** — a signed-in user creates a threshold alert for a ticker.
   `check_alerts` fetches the current quote, emails the user when the
   threshold is crossed, and records `last_triggered_at` to enforce a 24-hour
   cooldown.
2. **“Email me the latest prices”** — a CSRF-protected POST button on the
   stock dashboard sends the signed-in user a plain-text list of the latest
   stored prices.

Both features use Django's `send_mail`. The default development backend is
the console backend; SMTP is configurable entirely through environment
variables. Users register with a required email address, and staff can inspect
all alerts in the Django admin.

## Routes

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/stocks/` | Dashboard (login required) with email-prices button |
| POST | `/stocks/email-prices/` | Email latest prices; CSRF protected |
| GET/POST | `/alerts/` | List and create the current user's alerts |
| POST | `/alerts/<pk>/delete/` | Delete the current user's alert |
| GET/POST | `/register/` | Public registration, email required |
| GET/POST | `/login/`, `/logout/` | Django authentication |
| GET | `/stocks/<symbol>/` | Chart page (Section 5) |
| GET | `/stocks/<symbol>/chart.png` | PNG chart (Section 5) |
| GET | `/admin/` | Staff admin: all tickers, prices, alerts, users |
| GET | `/api/tickers/`, `/api/tickers/<symbol>/prices/` | Read-only DRF API |
| GET | `/api/docs/` | Swagger UI |

## Data model

`PriceAlert`:

- `user` — owner, FK to Django's auth user.
- `ticker` — FK to `Ticker`.
- `threshold` — decimal price.
- `direction` — `above` or `below`.
- `active` — paused alerts are ignored by the command.
- `last_triggered_at` — nullable; drives the cooldown.
- `created_at` — automatic timestamp.

All alert pages filter by `request.user`. Only staff see every user's alerts in
the admin. Email always goes to `request.user.email`; alerts cannot be created
or read for another user through the web views.

## Setup

```bash
cd working_solution
source ../../../../.venv/bin/activate      # or your own virtualenv
pip install -r requirements.txt

# Fast local start (tests use this automatically)
export USE_SQLITE=1
python manage.py migrate
python manage.py seed_demo_data
python manage.py runserver
```

### Create a test superuser

```bash
export USE_SQLITE=1
DJANGO_SUPERUSER_PASSWORD='change-me-now' \
  python manage.py createsuperuser --noinput \
  --username demo --email demo@example.com
```

Log in at `/login/` with `demo` / `change-me-now`. To create a regular learner
account, either use `/register/` (recommended; it requires an email) or add a
user in `/admin/` and make sure the email field is filled in. The email-prices
button and alert notifications need that address.

### PostgreSQL

```bash
cp .env.example .env
docker compose up -d
python manage.py migrate
python manage.py seed_demo_data
python manage.py runserver
```

Settings support `USE_SQLITE=1`, `DATABASE_URL`, or `DB_NAME`, `DB_USER`,
`DB_PASSWORD`, `DB_HOST`, and `DB_PORT`. `.env` is loaded automatically;
existing environment variables win.

## Email configuration

The safe default writes messages to the terminal:

```env
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
DEFAULT_FROM_EMAIL=Stock Tracker <noreply@example.com>
```

For a real SMTP provider:

```env
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.example.com
EMAIL_PORT=587
EMAIL_USE_TLS=1
EMAIL_HOST_USER=your-smtp-user
EMAIL_HOST_PASSWORD=your-smtp-password
DEFAULT_FROM_EMAIL=Stock Tracker <alerts@your-domain.example>
```

For development without an external provider, the console backend is ideal
and requires no credentials. Tests override the backend with Django's
`locmem` backend and inspect `mail.outbox`.

## Checking alerts

```bash
export USE_SQLITE=1
python manage.py check_alerts
python manage.py check_alerts --dry-run
```

The command:

- loads only active alerts and their users/tickers;
- skips alerts triggered within `ALERT_COOLDOWN_HOURS` (default 24);
- fetches a current quote with `stocks.services.finance.get_current_quote`
  (Yahoo first, deterministic labelled demo fallback offline);
- emails a plain-text message containing the ticker, current price,
  threshold, direction, and timestamp;
- records `last_triggered_at` only after a successful send;
- catches quote and email-provider failures per alert, prints them to stderr,
  continues with other alerts, and finishes with a summary.

Schedule it with cron, systemd, or your platform's scheduler. Example cron
entry (every 15 minutes):

```cron
*/15 * * * * cd /path/to/section_6/working_solution && USE_SQLITE=1 /path/to/.venv/bin/python manage.py check_alerts >> check_alerts.log 2>&1
```

## Emailing the latest prices

The button on `/stocks/` submits a POST form with a CSRF token to
`/stocks/email-prices/`. `stocks/services/mailer.py` formats the latest stored
price for each ticker and sends plain text. The view returns redirects with
Django messages for success, missing email addresses, and provider failures.
A GET request is rejected with 405. Anonymous POSTs are redirected to login.

Because this reads snapshots from the database, run `fetch_prices` or
`seed_demo_data` first for data to email.

## Project layout (email additions)

```
stocks/
  models.py                    Ticker, PriceSnapshot, PriceAlert
  admin.py                     staff view of every alert
  forms.py                     RegisterForm (required email), PriceAlertForm
  services/mailer.py           send_stock_prices_email, send_price_alert_email
  management/commands/check_alerts.py
  templates/stocks/alerts.html
  templates/stocks/register.html
  tests.py                     39 tests across charts, API, alerts, email
```

Section 5's `stocks/services/charts.py` still uses Matplotlib's headless Agg
backend and `BytesIO`; it never writes image files to disk.

## Tests

```bash
export USE_SQLITE=1
python manage.py check
python manage.py test
```

Coverage includes:

- alert crossing for `above` and `below`;
- no email when the threshold is not met;
- 24-hour cooldown suppression and expiry;
- quote-provider and email-provider failures reported without crashing;
- inactive alerts and `--dry-run`;
- alert page rendering, create/delete ownership, and POST-only deletion;
- email-prices POST sending a message, anonymous rejection, GET rejection,
  missing email, CSRF protection, and provider failure messaging;
- registration collecting and normalising a required email;
- all Section 5 chart, page, API, Swagger, and seed-command tests.
