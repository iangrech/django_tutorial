# DjangoFinSim - Section 7 skeleton (Google Maps exercise)

This is a runnable scaffold. It already has the project structure, models,
migrations, login, demo prices, API and templates - the Section 7 map work is
left as clear TODOs.

## Run it

```bash
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                 # USE_SQLITE=1 by default
python manage.py migrate
python manage.py seed_demo_data --with-demo-user
python manage.py runserver
```

Log in at <http://127.0.0.1:8000/login/> with `demo` / `demo-password-123`.
(Change the scaffold password before using this outside a local demo.)

## Your tasks

1. **Seed headquarters data** in
   `stocks/management/commands/seed_demo_data.py`: add `hq_name`, `hq_address`,
   `latitude`, `longitude` for AAPL, MSFT, GOOGL, AMZN and TSLA. The fields and
   migration already exist on `Ticker`.
2. **Pass map data to the template** in `stocks/views.py`: expose
   `settings.GOOGLE_MAPS_API_KEY` and (optionally) an OpenStreetMap bbox.
3. **Build the map** in `stocks/templates/stocks/ticker_detail.html`:
   - Google Maps JavaScript API branch when a key exists.
   - Clearly labelled OpenStreetMap iframe fallback when it does not.
   - Placeholder when a ticker has no coordinates.
4. **Add tests** in `stocks/tests.py` (map container, both key branches, no
   network calls in tests).

## Useful routes

`/` dashboard, `/stocks/`, `/stocks/<symbol>/`, `/login/`, `/api/tickers/`,
`/api/prices/`, `/api/schema/`, `/api/docs/`, `/admin/`.

## Google Maps key

Create a browser key in Google Cloud with the Maps JavaScript API enabled,
then set `GOOGLE_MAPS_API_KEY` in `.env`. Restrict it by HTTP referrer and to
the Maps JavaScript API; never commit it. Without a key the finished page
should use the fallback.

## Checks

```bash
USE_SQLITE=1 python manage.py check
USE_SQLITE=1 python manage.py test
```
