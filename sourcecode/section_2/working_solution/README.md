# Section 2 working solution: DjangoFinSim

This project continues the Section 1 data-capture site and adds:

- a Django REST Framework JSON API;
- generated OpenAPI schema and Swagger UI;
- an API-powered four-step capture page (`/api-capture/`);
- a server-rendered ticker quote page (`/quote/`) with a labelled fallback.

Section 1's two challenges still work, including the no-cache hidden-field flow
and the session flow.

## Run it

From this `working_solution` directory:

```bash
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Open <http://127.0.0.1:8000/>.

No environment variable or external service is required. SQLite is the default
database. All core CSS and JavaScript is served from `static/`, so the tutorial
site itself does not need a CDN. The Swagger UI page uses drf-spectacular's
standard Swagger assets; the JSON API works without loading that UI.

## Test and check it

```bash
python manage.py check
python manage.py test
python -m compileall .
```

The test suite deliberately mocks all Yahoo Finance network calls, so it is
fast and repeatable offline.

## Routes

| Route | Purpose |
| --- | --- |
| `/` | Home and links to every challenge |
| `/challenge1/...` | Section 1 Challenge 1, hidden-field capture |
| `/challenge2/...` | Section 1 Challenge 2, session capture |
| `/api-capture/` | Section 2 Challenge 2, JS wizard calling two APIs |
| `/quote/` | Section 2 Challenge 3, server-side ticker lookup |
| `/api/build-string/` | `POST` JSON string/number joiner |
| `/api/age/` | `POST` JSON exact completed age |
| `/api/quote/?ticker=AAPL` | `GET` quote with labelled fallback |
| `/api/schema/` | OpenAPI 3 schema (YAML by default; JSON with `Accept`) |
| `/api/docs/` | Swagger UI |
| `/admin/` | Django admin with completed-capture audit rows |

## API examples

Build a string:

```bash
curl -X POST http://127.0.0.1:8000/api/build-string/ \
  -H 'Content-Type: application/json' \
  -d '{"parts": ["Hello", "world", 42, 3.5]}'
```

```json
{"result": "Hello world 42 3.5"}
```

Calculate an age:

```bash
curl -X POST http://127.0.0.1:8000/api/age/ \
  -H 'Content-Type: application/json' \
  -d '{"birth_date": "2000-01-15"}'
```

The age is exact completed years and months, calculated by `capture/age.py`.
Future dates and invalid ISO dates return `400` with JSON field errors.

Get a quote:

```bash
curl 'http://127.0.0.1:8000/api/quote/?ticker=AAPL'
```

Every quote response has exactly `ticker`, `price`, `currency`, `as_of` and
`source`. A live response is labelled `"Yahoo Finance"`. If Yahoo is offline,
rate-limited or returns an unusable payload, the price falls back to
deterministic demo data with `"source": "Demo data (Yahoo Finance unavailable)"`.
The fallback uses a fixed demo timestamp so screenshots and tests are stable.
The finance service in `api/finance.py` uses a four-second timeout and an
identifying User-Agent.

## How the API capture challenge works

`/api-capture/` is server-rendered but the four steps and the final sentence
are handled by `static/js/api_capture.js`. On the final step it makes two real
`fetch` calls:

1. `POST /api/age/` with `{"birth_date": "..."}`;
2. `POST /api/build-string/` with the name, country, returned age and
   `"old."` as the parts list.

The second API's response is the exact sentence shown on screen. API field
errors are rendered in the form, and a `<noscript>` block points visitors to
the server-rendered Challenge 1 page. The JS sends the CSRF token with each
request.

## Quote fallback and tests

`api/tests.py` covers build-string validation, age validation, live quote
parsing, deterministic fallback data, the three API routes, schema generation
and Swagger. `capture/tests.py` retains the Section 1 tests and adds checks for
both Section 2 pages.

## Layout

```text
djangofinsim/              settings, root URLconf (schema and Swagger routes)
capture/               Section 1 capture app plus /api-capture/ and /quote/
api/
    serializers.py     request validation and response schemas
    views.py           three function-based API views
    finance.py         Yahoo Finance client and deterministic fallback
    tests.py           API and fallback tests
templates/capture/
    api_capture.html   JS wizard markup and noscript notice
    quote.html         quote form and source/fallback display
static/js/api_capture.js
```
