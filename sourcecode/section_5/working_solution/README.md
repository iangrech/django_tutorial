# Section 5 — Internationalization, Regions and Locale (working solution)

A standalone Django 5 project that turns the stock dashboard into a
locale-aware application:

- English and Italian UI, with `/en/` and `/it/` URL prefixes.
- A language switcher using Django's `set_language` view.
- Translated templates, form labels, flash messages and validation messages.
- Per-user region and time-zone preferences.
- USD base prices converted to EUR/GBP/USD for display using clearly labelled
  illustrative rates.
- Locale-aware number formatting (`€1,234.56` versus `1.234,56 €`) and
  time-zone-aware dates.
- A JSON API that respects `Accept-Language` and accepts `?lang=`/`?region=`
  overrides.

No external APIs or credentials are required.

## Run it

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo_data --with-demo-user
python manage.py runserver
```

Open <http://127.0.0.1:8000/>. The demo account is `demo` /
`demo-password-123`. Visit:

- `/en/` — English dashboard
- `/it/` — Italian dashboard
- `/en/preferences/` — region, time zone and language
- `/api/prices/AAPL/?region=EU&lang=it` — localized JSON
- `/api/docs/` — Swagger UI

## Translation catalog

The Italian catalogue lives at `locale/it/LC_MESSAGES/django.po`. After changing
strings, regenerate and compile it:

```bash
python manage.py makemessages -l it --no-wrap
# edit the new msgstr entries
python manage.py compilemessages
```

`django.mo` is committed so the project works without gettext installed on the
reader's machine. If you add a language, add it to `LANGUAGES`, create the
catalogue, and translate the strings.

## Routes

| Method | Path | Purpose |
|---|---|---|
| GET | `/` | Redirect to `/en/` |
| GET | `/en/`, `/it/` | Localized dashboard (login required) |
| GET | `/en/stocks/<symbol>/`, `/it/stocks/<symbol>/` | Localized history |
| GET/POST | `/en/preferences/`, `/it/preferences/` | Region/time-zone/language form |
| POST | `/i18n/setlang/` | Django language switch |
| GET/POST | `/accounts/login/` | Login |
| POST | `/accounts/logout/` | Logout |
| GET | `/api/prices/<symbol>/` | Localized price JSON |
| GET | `/api/health/` | Health check |
| GET | `/api/schema/`, `/api/docs/` | OpenAPI schema and Swagger UI |

## Locale design

- **Language** is selected by the URL prefix (`/en/`, `/it/`) and stored in the
  `djangofinsim_language` cookie by Django's language switch.
- **Region** is a user preference: `US` → USD, `EU` → EUR, `UK` → GBP.
- **Currency** conversion uses fixed demonstration rates in
  `stocks/services/formatting.py`. They are not live market rates.
- **Time zone** is a user preference. `UserTimeZoneMiddleware` activates it for
  authenticated requests; the API formats each timestamp explicitly.
- **Number and date formats** come from Django's locale data (`it` uses comma
  decimals and a different short datetime format).

## Tests

```bash
python manage.py check
python manage.py test
```

The suite covers translation activation, the language switch, currency
conversion and symbols, localized separators, time-zone conversion, preference
ownership, the API's `Accept-Language`/region negotiation, the seed command and
the dashboard/detail pages.

## Layout

```text
config/                 settings, URL prefixes, WSGI/ASGI
stocks/                 models, forms, views, middleware, formatting service
  management/commands/  seed_demo_data
  templates/stocks/     localized dashboard, detail, preferences, login
api/                    localized JSON endpoint and Swagger docs
locale/it/LC_MESSAGES/  Italian .po and compiled .mo
```
