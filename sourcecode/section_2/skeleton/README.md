# Section 2 skeleton: DjangoFinSim

A runnable scaffold for the Section 2 project. The Django project, Section 1
capture stubs, DRF/drf-spectacular wiring, API stubs, finance stub, page
templates, JavaScript stub and styles are present. The challenge logic is not.

## Run it

From this `skeleton` directory:

```bash
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Open <http://127.0.0.1:8000/>.

Verify the scaffold is healthy:

```bash
python manage.py check
```

There is no skeleton test suite; write tests while implementing each feature.

## What is already here

```text
djangofinsim/               settings, schema/docs routes, root URLconf
capture/                Section 1 scaffolds plus /api-capture/ and /quote/
api/
    urls.py             the three API routes
    views.py            HTTP 501 stubs (excluded from Swagger while TODO)
    serializers.py      serializer stubs
    finance.py          quote service stub
    migrations/         empty app migrations package
templates/capture/
    api_capture.html    wizard TODO markup and noscript notice
    quote.html          quote form and result TODO
static/js/api_capture.js  wizard TODO scaffold
static/css/styles.css     complete styling
```

Skeleton API endpoints return a JSON `501 Not Implemented` until you replace
them. `/api/docs/` and `/api/schema/` already resolve.

## TODOs by challenge

### API

1. Implement `BuildStringRequestSerializer` with a non-empty `parts` list
   containing only strings and numbers.
2. Implement `AgeRequestSerializer` with an ISO birth date and reject future
   dates.
3. Return `{"result": ...}` and `{"age": "YY yrs and MM months"}` from the
   matching views.
4. Add proper `@extend_schema` request/response documentation and remove the
   `exclude=True` placeholders.
5. Implement ticker validation and the quote response schema.

### Finance service

1. Build the Yahoo Finance chart URL and call `requests.get` with a short
   timeout and a User-Agent.
2. Parse `chart.result[0].meta` defensively.
3. Return `ticker`, `price`, `currency`, `as_of`, `source`.
4. On network/parse failure return deterministic demo data with an obvious
   source label. Keep the demo `as_of` and price stable.

### API capture page

1. Replace the placeholder with four one-field wizard steps.
2. Validate each step in the browser and show errors in the page.
3. Call `POST /api/age/` and then `POST /api/build-string/` with `fetch`,
   sending the CSRF token.
4. Show the returned sentence and provide a start-over button.
5. Keep the `<noscript>` fallback pointing to the server-rendered Challenge 1.

### Quote page

1. Validate/normalise the ticker.
2. Call the finance service from the server-side view.
3. Render price, currency, timestamp, source and a clear demo-data warning.

### Section 1

The two original capture flows are still stubs in this scaffold. Implement (or
copy in) the Section 1 solution before wiring the API pages; the API-powered
capture assumes the same age logic exists in `capture/age.py`.

## Routes

`/`, `/challenge1/...`, `/challenge2/...`, `/api-capture/`, `/quote/`,
`/api/build-string/`, `/api/age/`, `/api/quote/?ticker=AAPL`,
`/api/schema/`, `/api/docs/`, and `/admin/`.
