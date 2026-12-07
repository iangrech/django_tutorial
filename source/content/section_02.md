# Section 2 — Contracts: Building and Consuming APIs

> **The brief.** Turn the age calculator and sentence builder into a small JSON API, document it with Swagger, then use that API from a web page. Finally, connect to a public finance endpoint and show the current price of a stock the user types in.

An API is a contract. It says: send me this shape, and I will return that shape, with these status codes when something goes wrong. Once the contract is stable, the browser, a mobile app, a notebook or another service can all use it without knowing how the server is built. In this section the contract is small enough to read in one sitting, which makes it a good place to learn.

## 2.1 Why an API on top of a website?

In Section 1, the view built HTML directly. That is efficient for a human-facing page. It is a poor fit for a phone app or a JavaScript widget, which need data, not a finished page. An API returns data — usually JSON — and lets the client decide how to present it.

The two APIs in Challenge 1 are deliberately simple:

| Endpoint | Method | Input | Output |
|---|---|---|---|
| `/api/build-string/` | POST | `{"parts": ["Ada", "Lovelace", 42]}` | `{"result": "Ada Lovelace 42"}` |
| `/api/age/` | POST | `{"birth_date": "1990-05-20"}` | `{"age": "36 yrs and 6 months"}` |

The third endpoint, `/api/quote/`, reads a public finance source and returns the current price for a ticker. It has a different failure profile from the first two: the network can time out, the provider can rate-limit, and the payload can change. That is the point of the challenge.

![Figure 6 — The API layers: view, serializer, service and response.](images/fig04_api_layers.png)

*Figure 6 — The API layers: view, serializer, service and response.*

## 2.2 The shape of a JSON API

HTTP has **methods** (also called verbs). The ones you need are:

- **GET** — read something. Should not change server state.
- **POST** — create something or trigger an action. Used here to submit a list or a date.
- **PUT / PATCH** — replace or partially update something (Section 3).
- **DELETE** — remove something.

HTTP also has **status codes**. The useful subset:

| Code | Meaning | When we return it |
|---|---|---|
| 200 | OK | Valid request, valid result |
| 201 | Created | A new database row was created |
| 400 | Bad Request | Missing field, wrong type, invalid date |
| 401 | Unauthorized | Not logged in |
| 403 | Forbidden | Logged in, but not allowed |
| 404 | Not Found | No such ticker or page |
| 405 | Method Not Allowed | A GET on a POST-only endpoint |
| 429 | Too Many Requests | Rate limit exceeded (Section 9) |
| 500 | Server Error | A bug or an unhandled dependency failure |

A well-behaved API uses these codes instead of returning `200 OK` with an error message buried in the body. Clients, proxies and monitoring tools all understand status codes.

A **serializer** is the boundary between untyped input and trusted Python. It validates the JSON, converts types, and produces the response shape. In Django REST Framework (DRF), serializers look similar to Django forms but work with dictionaries and JSON.

## 2.3 Install DRF and wire Swagger

Install the API dependencies:

```bash
pip install djangorestframework drf-spectacular
```

Add them to `INSTALLED_APPS`:

```python
INSTALLED_APPS = [
    # ... Django apps ...
    "rest_framework",
    "drf_spectacular",
    "capture",
    "api",
]
```

Configure DRF and the schema generator in `djangofinsim/settings.py`:

```python
REST_FRAMEWORK = {
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.AllowAny",
    ],
    "DEFAULT_RENDERER_CLASSES": [
        "rest_framework.renderers.JSONRenderer",
        "rest_framework.renderers.BrowsableAPIRenderer",
    ],
}

SPECTACULAR_SETTINGS = {
    "TITLE": "DjangoFinSim API",
    "DESCRIPTION": "Teaching API for strings, ages and market quotes.",
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
}
```

Create the app:

```bash
python manage.py startapp api
```

Wire the API into `djangofinsim/urls.py`:

```python
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/schema/", SpectacularAPIView.as_view(), name="api-schema"),
    path(
        "api/docs/",
        SpectacularSwaggerView.as_view(url_name="api-schema"),
        name="api-docs",
    ),
    path("api/", include("api.urls")),
    path("", include("capture.urls")),
]
```

**What Swagger is.** OpenAPI is a machine-readable description of an HTTP API: paths, methods, parameters, request bodies, response schemas and authentication. Swagger UI is a web page that reads that description and lets a human browse it and press **Try it out**. `drf-spectacular` generates the OpenAPI document from your DRF views and serializers; `SpectacularSwaggerView` serves the UI. You are not writing documentation by hand and hoping it stays true. The documentation is generated from the same code that serves the requests.

Open `http://127.0.0.1:8000/api/docs/` after you create the endpoints. You should see the three operations, their request bodies and their response shapes.

## 2.4 Challenge 1a: build a sentence from a mixed list

Create `api/serializers.py`. The request serializer is the contract for the body:

```python
import math
from rest_framework import serializers

class BuildStringRequestSerializer(serializers.Serializer):
    parts = serializers.ListField(
        child=serializers.JSONField(),
        allow_empty=False,
    )

    def validate_parts(self, parts):
        for part in parts:
            if isinstance(part, bool) or not isinstance(part, (str, int, float)):
                raise serializers.ValidationError(
                    "Each part must be a string or a number."
                )
            if isinstance(part, float) and not math.isfinite(part):
                raise serializers.ValidationError(
                    "Numbers must be finite (not NaN or infinity)."
                )
        return parts
```

`ListField(child=JSONField())` accepts any JSON value in the list; `validate_parts` narrows that to strings and finite numbers. Why reject booleans explicitly? In Python, `bool` is a subclass of `int`, so `True` would sneak through an `isinstance(part, (int, float))` check. JSON `true` is not a number, and the contract says strings and numbers, so it is rejected.

The view is tiny:

```python
from rest_framework.decorators import api_view
from rest_framework.response import Response

@api_view(["POST"])
def build_string(request):
    serializer = BuildStringRequestSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    result = " ".join(str(part) for part in serializer.validated_data["parts"])
    return Response({"result": result})
```

`@api_view(["POST"])` does three jobs: it restricts the HTTP method, gives you a DRF `request` with parsed JSON, and makes sure the function returns a DRF `Response`. `is_valid(raise_exception=True)` raises a `ValidationError`, which DRF converts into a `400` response with field-level JSON errors. You do not write a manual `if not valid: return Response(..., status=400)`.

The response contract is expressed in a second serializer:

```python
class BuildStringResponseSerializer(serializers.Serializer):
    result = serializers.CharField()
```

It is not used to validate the outgoing value at runtime, but it tells Swagger what the response looks like. Accurate response schemas are part of the API contract, not decoration.

## 2.5 Challenge 1b: the age endpoint

The age endpoint reuses `capture/age.py` from Section 1. That sharing is the point: business logic belongs in a plain Python module, not duplicated inside views.

```python
from capture.age import completed_age

class AgeRequestSerializer(serializers.Serializer):
    birth_date = serializers.DateField()

    def validate_birth_date(self, value):
        if value > timezone.localdate():
            raise serializers.ValidationError("Birth date cannot be in the future.")
        return value

@api_view(["POST"])
def age(request):
    serializer = AgeRequestSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    value = completed_age(serializer.validated_data["birth_date"])
    return Response({"age": f"{value.years} yrs and {value.months} months"})
```

`serializers.DateField` accepts an ISO date such as `"1990-05-20"` and converts it to a `datetime.date`. An impossible date such as `"1990-02-31"` produces a 400 without any custom code. The custom validator adds the future-date rule. The response is a string, exactly as specified: `"36 yrs and 6 months"`.

Test it with `curl`:

```bash
curl -s -X POST http://127.0.0.1:8000/api/build-string/ \
  -H "Content-Type: application/json" \
  -d '{"parts": ["Hello", "world", 42, 3.5]}'
```

Expected:

```json
{"result": "Hello world 42 3.5"}
```

```bash
curl -s -X POST http://127.0.0.1:8000/api/age/ \
  -H "Content-Type: application/json" \
  -d '{"birth_date": "1990-05-20"}'
```

Expected, depending on today's date:

```json
{"age": "36 yrs and 6 months"}
```

A malformed body should return 400, not 500:

```bash
curl -i -X POST http://127.0.0.1:8000/api/age/ \
  -H "Content-Type: application/json" \
  -d '{"birth_date": "not-a-date"}'
```

Read the status line and the JSON error. This is how a client knows what to fix.

## 2.6 Challenge 2: consuming the API from a web page

Challenge 2 repeats Section 1's no-cache capture, but the final sentence is produced by calling the two APIs from JavaScript. The page is a single HTML document with four steps. The answers live in a JavaScript object in memory, not in a Django session and not in hidden inputs. Reloading the page starts again, which matches the "no cache" spirit.

The flow is:

1. The user enters a first name and surname; JavaScript stores them in an object.
2. The country is added.
3. The date of birth is added.
4. JavaScript calls `POST /api/build-string/` with the name, surname and country parts.
5. JavaScript calls `POST /api/age/` with the birth date.
6. The page composes: `<result of build-string> is <age> old.`

The fetch calls look like this:

```javascript
function getCookie(name) {
  const match = document.cookie.match(new RegExp("(^|;\\s*)" + name + "=([^;]*)"));
  return match ? decodeURIComponent(match[2]) : "";
}

async function postJSON(url, body) {
  const response = await fetch(url, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "X-CSRFToken": getCookie("csrftoken"),
    },
    body: JSON.stringify(body),
  });
  const data = await response.json();
  if (!response.ok) {
    throw new Error(JSON.stringify(data));
  }
  return data;
}
```

Why the CSRF token? Django's CSRF protection applies to unsafe methods, including `POST`, even when the body is JSON. The JavaScript sends the token in the `X-CSRFToken` header. The token is available in the `csrftoken` cookie once the page has rendered `{% csrf_token %}` (or the view has called `ensure_csrf_cookie`). Without it, the request is rejected with 403.

The final calculation in the page:

```javascript
const built = await postJSON("/api/build-string/", {
  parts: [state.firstName, state.surname, "from", state.country],
});
const aged = await postJSON("/api/age/", { birth_date: state.dob });
result.textContent = `${built.result} is ${aged.age} old.`;
```

The page must handle failures. A network error, a 400 validation error or a provider outage should show a friendly message and a retry button, not a frozen spinner. This is a recurring theme: an API has more failure modes than a server-rendered page because two systems can fail.

> **Why use the API from the same Django project?** In a real system the page and API might be on different hosts. Doing it here demonstrates the separation without adding CORS, an extra server or a deployment problem. The browser still makes real HTTP requests and still has to handle real JSON.

## 2.7 Challenge 3: a current stock quote

The finance endpoint uses Yahoo Finance's public chart endpoint:

```text
https://query1.finance.yahoo.com/v8/finance/chart/AAPL?interval=1d&range=1d
```

The relevant fields are in `chart.result[0].meta`: `regularMarketPrice`, `currency` and `regularMarketTime`. The adapter in `api/finance.py` parses them, converts the timestamp to UTC ISO-8601, and returns a small dictionary:

```python
{
    "ticker": "AAPL",
    "price": 232.18,
    "currency": "USD",
    "as_of": "2026-12-03T21:00:00Z",
    "source": "Yahoo Finance",
}
```

The adapter has a **demo fallback**:

```python
def get_quote(ticker):
    ticker = ticker.upper()
    try:
        return fetch_live_quote(ticker)
    except (requests.RequestException, ValueError, KeyError, TypeError, IndexError):
        return demo_quote(ticker)
```

`demo_quote()` returns a stable price derived from the ticker's SHA-256 digest, a fixed timestamp, and `source: "Demo data (Yahoo Finance unavailable)"`. Stable matters: tests and screenshots do not change every time the network is down. A visible source field matters more: the user must never mistake a fallback for a live quote.

The endpoint validates the ticker with a regex before it touches the network:

```python
ticker = serializers.RegexField(regex=r"^[A-Za-z0-9.^=-]{1,20}$", max_length=20)
```

This is input validation, not security theatre. It prevents a user from injecting arbitrary path segments into the URL and keeps the upstream request predictable. It does not guarantee the ticker exists; Yahoo returns an error for that, and the fallback catches it.

The quote page at `/quote/` has a small form:

```django
<form method="get" action="{% url 'capture:quote' %}">
  <label for="ticker">Ticker</label>
  <input id="ticker" name="ticker" value="{{ ticker }}" placeholder="AAPL">
  <button type="submit">Get quote</button>
</form>
```

A GET form is correct here because the operation is a read. The view reads `request.GET.get("ticker")`, calls `get_quote()`, and renders the result with its source and timestamp. Using a GET also makes the result linkable and bookmarkable.

Try these:

```bash
curl -s "http://127.0.0.1:8000/api/quote/?ticker=AAPL"
curl -s "http://127.0.0.1:8000/api/quote/?ticker=NOTATICKER"
```

The second request still returns 200 with fallback data, because this tutorial treats an unavailable provider as a degraded success. In a production trading system you would choose differently: a 503 with `Retry-After` might be safer than fabricated prices. The correct behaviour depends on the contract and on what the client will do with the data. Document the choice.

> **Never treat this quote as executable market data.** Yahoo's public endpoint is not a licensed trading feed, may be delayed, and has no SLA. The fallback exists for learning, not for decisions.

## 2.8 Documenting the quote operation

Swagger should show the `ticker` query parameter and the five response fields. The `@extend_schema` decorator adds that metadata:

```python
@extend_schema(
    tags=["Market data"],
    summary="Get a current quote, with a labelled demo fallback",
    parameters=[OpenApiParameter(
        name="ticker", type=str,
        location=OpenApiParameter.QUERY, required=True,
    )],
    responses={200: QuoteResponseSerializer},
)
@api_view(["GET"])
def quote(request):
    ...
```

Run `python manage.py spectacular --file schema.yaml --validate` to check the generated document. A schema that validates is not proof that the API behaves, but it catches missing response declarations and malformed metadata early. In a larger project this command belongs in continuous integration.

## 2.9 Error handling, retries and timeouts

The finance call sets a four-second timeout and a descriptive `User-Agent`. Both are basic manners and basic resilience:

```python
requests.get(url, timeout=4, headers={"User-Agent": "djangofinsim-tutorial/1.0"})
```

Without a timeout, one slow provider can tie up a web worker indefinitely. A retry with exponential backoff is appropriate for transient failures, but only when the operation is safe to repeat. Reading a quote is safe; charging a credit card is not. If you add retries, cap them (for example three attempts) and add jitter so every client does not retry at the same instant.

Distinguish these cases in logs:

- **Network failure** — DNS, connection refused, timeout.
- **HTTP error** — 401, 403, 429, 500 from the provider.
- **Payload error** — JSON shape changed or the price is missing.
- **Business error** — the ticker does not exist.

The tutorial's single fallback is a teaching simplification. A production adapter would probably raise a typed exception and let the view decide between a stale cache, a 503 and a clear error page.

## 2.10 Tests and checkpoint

Run:

```bash
cd sourcecode/section_2/working_solution
python manage.py check
python manage.py test
```

The tests cover:

- a valid build-string request and its exact output;
- booleans, nulls and empty lists rejected with 400;
- a valid age request, an impossible date and a future date;
- the quote fallback when the provider fails, without making a real network call;
- the API capture page and quote page rendering.

Manual checks:

1. Open Swagger at `/api/docs/` and use **Try it out** on both POST endpoints.
2. Send a valid and an invalid request with `curl`; compare status codes.
3. Open `/api-capture/`, complete the four steps, and confirm the final sentence uses both APIs. Use the browser's Network tab to see the JSON requests.
4. Reload `/api-capture/`; confirm it starts again.
5. Open `/quote/`, try `AAPL`, then a nonsense ticker. Confirm the source field tells you when fallback data is being used.
6. Stop your network connection and retry the quote. Confirm the page still works with a clearly labelled fallback.

> **If you get stuck.** Compare `api/serializers.py`, `api/views.py`, `api/finance.py`, the API templates and the JavaScript with the working solution. The skeleton contains the URL wiring and the page shells, with TODO markers where the logic belongs.

## 2.11 Troubleshooting and extensions

**Swagger shows no endpoints** — check `DEFAULT_SCHEMA_CLASS`, that `api` is in `INSTALLED_APPS`, and that `api/urls.py` is included before the catch-all URLconf. Visit `/api/schema/` directly.

**403 on the JavaScript POST** — the CSRF cookie is missing or the header name is wrong. Render `{% csrf_token %}` in the page, read the `csrftoken` cookie, and send `X-CSRFToken`. Do not add `@csrf_exempt` to "fix" it.

**The quote is always demo data** — check your network, the provider's status, the response shape and the server logs. The fallback logs a warning with a traceback. Set `DEBUG=True` and inspect the terminal.

**Numbers come back as strings** — `build-string` deliberately stringifies every part with `str()`. If you need typed output, define a richer response contract.

**Extend it.** Add a `/api/health/` endpoint. Add a batch quote endpoint that accepts several tickers but is rate-limited. Return a 404 for an unknown ticker and update the Swagger schema. Add an API version prefix (`/api/v1/`) and explain what would break if you removed it. Add a unit test that mocks `requests.get` and asserts that the request URL and headers are correct.
