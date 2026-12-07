# Section 5 — Internationalization, Regions and Locale (skeleton)

A runnable scaffold for the locale-customization challenge. It contains the
project structure, models, URL prefixes, pages, API route, seed command and
English UI. The localization work is deliberately left as TODOs:

- Add the Italian translation catalogue and compile it.
- Complete `stocks/services/formatting.py`:
  - map regions to currencies;
  - convert USD to EUR/GBP;
  - format money with the active locale;
  - format timestamps in the user's time zone.
- Make the API negotiate `Accept-Language` and support `?lang=`/`?region=`.
- Finish the preference flow and translated messages.

## Run

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo_data --with-demo-user
python manage.py runserver
```

The demo user is `demo` / `demo-password-123`.

`/en/` works. `/it/` exists but falls back to English until you create and
compile `locale/it/LC_MESSAGES/django.po` — see `locale/README.md`.

## Check

```bash
python manage.py check
python manage.py test
```
