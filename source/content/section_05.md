# Section 5 — Talk Local: Internationalization, Regions and Locale

> **The brief.** Make the stock dashboard feel local without forking it. Present the interface in English and Italian, let a signed-in user choose a region and time zone, show prices in the right currency and with the right number separators, format timestamps in the right zone, and make the JSON API answer in the caller's language. Store one canonical price; localise only at the edge.

An application that only speaks English and only shows dollars is not wrong for an English-speaking US audience. It is simply smaller than it needs to be. Internationalization is the work of making the software *capable* of other languages and conventions; localization is the work of supplying a particular language and its conventions. This section builds both, with one important rule: **do not duplicate the business logic per language**. The price stays a price. The instant stays an instant. Only the representation changes.

![Figure 10 — One request passes through language selection, a translation catalogue, the user's regional preferences and a single formatting layer.](images/fig15_locale_pipeline.png)

*Figure 10 — One request passes through language selection, a translation catalogue, the user's regional preferences and a single formatting layer.*

## 5.1 The challenge: three locale tasks

The working solution is a small, standalone Django project. It reuses the stock-dashboard idea and adds a `LocalePreference` model. The three tasks are cumulative:

1. **Translate the interface.** Provide English and Italian, language-prefixed URLs (`/en/...`, `/it/...`), a language switcher, translated template text, form labels and flash messages. The Italian catalogue must be a real `.po`/`.mo` pair, not a dictionary lookup hidden in a view.
2. **Respect regions and time zones.** Let a signed-in user choose `US`, `EU` or `UK` and a time zone. Display the stored USD price in the regional currency, with locale-correct separators and symbol placement, and display the observation time in the user's zone.
3. **Make the API locale-aware.** Return the same underlying data as JSON, but honour `Accept-Language`, accept `?lang=` and `?region=` overrides, and format the price and timestamp for that locale.

The reference project is in `sourcecode/section_5/working_solution`; the runnable scaffold is in `sourcecode/section_5/skeleton`.

## 5.2 Internationalization, localization and locale

The vocabulary matters because Django uses these words in specific ways.

- **Internationalization (i18n)** is designing the code so text can be translated and formats can change. Django's `gettext` integration, language-aware URLs, `LANGUAGES`, `LOCALE_PATHS` and locale-aware formatting are i18n tools.
- **Localization (l10n)** is the concrete adaptation: the Italian translation, the euro symbol, the comma decimal separator, the `Europe/Rome` time zone.
- **Locale** is a combination of language and regional conventions. `it` is a language; Italy is a region; `it-IT` would be a language-region locale. In this project, language and region are deliberately separate choices: a user may read Italian while preferring UK prices and London time.
- **Time zone** is not a language. `Europe/Malta` and `Europe/Rome` share a clock offset but are different identifiers. Store IANA names such as `Europe/Malta`, never a raw `+01:00` offset; offsets change with daylight saving.

Django separates several concerns:

| Concern | Django setting or tool | In this project |
|---|---|---|
| Available languages | `LANGUAGES` | English, Italian |
| Current language | `LocaleMiddleware`, URL prefix, cookie | `/en/`, `/it/` |
| Translation catalogue | `LOCALE_PATHS`, `.po`, `.mo` | `locale/it/LC_MESSAGES/` |
| Time zone | `TIME_ZONE`, `timezone.activate()` | default UTC, user override |
| Number/date formats | locale format modules, `formats` | `it` comma decimals |
| Currency | application concern | region-to-currency mapping |

Django does not have a built-in currency conversion service. That is application business logic, and this tutorial keeps it explicit, deterministic and labelled as illustrative.

## 5.3 Configure languages, catalogues and middleware

Start with the settings:

```python
LANGUAGE_CODE = "en"
LANGUAGES = [
    ("en", _("English")),
    ("it", _("Italian")),
]
LOCALE_PATHS = [BASE_DIR / "locale"]
USE_I18N = True
USE_TZ = True
TIME_ZONE = "UTC"
LANGUAGE_COOKIE_NAME = "djangofinsim_language"
```

Three details are easy to miss:

- **`LANGUAGES` must list every language you support.** A URL prefix for a language not in this list is not recognised by the language switcher and falls back.
- **`LOCALE_PATHS` points at the directory containing language folders**, not at a single `.po` file.
- **`USE_TZ = True`** makes stored datetimes timezone-aware. A price observed at a moment in time must not become a different moment because a reader is in another country.

Add `LocaleMiddleware` after sessions and before common middleware:

```python
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.locale.LocaleMiddleware",
    "django.middleware.common.CommonMiddleware",
    # ...
]
```

`LocaleMiddleware` chooses the active language from the URL prefix, then the language cookie, then `Accept-Language`, then `LANGUAGE_CODE`. On `/it/stocks/AAPL/`, the prefix wins. On the API, which is outside the prefix, the `Accept-Language` header is the natural signal.

### Prefix the human-facing pages

The stock pages use `i18n_patterns`:

```python
from django.conf.urls.i18n import i18n_patterns

urlpatterns = [
    path("accounts/login/", auth_views.LoginView.as_view(...), name="login"),
    path("i18n/", include("django.conf.urls.i18n")),
    path("api/", include("api.urls")),
    path("", RedirectView.as_view(url="/en/", permanent=False)),
]

urlpatterns += i18n_patterns(
    path("", include("stocks.urls")),
    prefix_default_language=True,
)
```

This produces `/en/`, `/en/preferences/`, `/it/`, `/it/stocks/AAPL/`, and so on. The API and login stay outside the prefix because they are not localized pages: the API negotiates a language, and the login form can use the active cookie.

`prefix_default_language=True` means even English has `/en/`. That makes URLs unambiguous and prevents an Italian cookie from changing what `/` means. The bare `/` redirects to `/en/`.

## 5.4 Challenge 1: translate the interface

Templates use Django's i18n tag library:

```django
{% load i18n %}
<h1>{% translate "Latest prices" %}</h1>
<p>
  {% blocktranslate with region=region_label currency=currency tz=preference.time_zone %}
  Region: {{ region }} · Currency: {{ currency }} · Time zone: {{ tz }}
  {% endblocktranslate %}
</p>
```

The rules:

- **`{% translate %}`** marks a short string for extraction and translation.
- **`{% blocktranslate %}`** is for sentences with variables. The variable names become placeholders such as `%(region)s` in the catalogue. Translators can reorder them without touching code.
- **`{% get_current_language as LANGUAGE_CODE %}`** gives the active language code. Use it for `<html lang="...">`; the working template does.
- **`{% get_available_languages as LANGUAGES %}`** gives the list for the switcher.

Python strings use `gettext` or `gettext_lazy`:

```python
from django.utils.translation import gettext as _
from django.utils.translation import gettext_lazy as _lazy

messages.success(request, _("Preferences saved."))

class Region(models.TextChoices):
    US = "US", _lazy("United States")
```

Use **lazy** translations for strings evaluated at import time, such as model choices, form labels and settings. Use **non-lazy** `gettext` in a request path, where the active language is already known.

### Extract and compile the catalogue

```bash
python manage.py makemessages -l it --no-wrap
# edit locale/it/LC_MESSAGES/django.po
python manage.py compilemessages
```

`makemessages` scans Python and templates for translatable strings. `compilemessages` turns the human-editable `.po` file into the binary `.mo` file Django reads at runtime. The working solution commits both files so a reader does not need gettext installed just to run the project; contributors who change strings do.

A `.po` entry looks like this:

```po
msgid "Latest prices"
msgstr "Prezzi più recenti"

msgid "Showing prices in %(currency)s for %(region)s."
msgstr "Prezzi in %(currency)s per %(region)s."
```

Do not translate variable names or placeholders. Do preserve punctuation that belongs to the sentence. Do not concatenate translated fragments to build a sentence; word order differs. Give the translator a complete sentence.

### The language switcher

The switcher is a POST form:

```django
<form method="post" action="{% url 'set_language' %}">
  {% csrf_token %}
  <input type="hidden" name="next" value="{{ request.get_full_path }}">
  <select name="language" onchange="this.form.submit()">
    {% for code, name in LANGUAGES %}
      <option value="{{ code }}"{% if code == LANGUAGE_CODE %} selected{% endif %}>{{ name }}</option>
    {% endfor %}
  </select>
</form>
```

`set_language` is provided by `django.conf.urls.i18n`. It activates the chosen language, stores it in `LANGUAGE_COOKIE_NAME`, and redirects to `next` if that URL is safe. It is a POST because changing the language is a state change; a GET link could be followed by a crawler or prefetcher. The hidden `next` keeps the reader on the same page when possible.

## 5.5 Regions, currencies and honest rates

The database stores one canonical price in USD. A signed-in user has a `LocalePreference`:

```python
class LocalePreference(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    region = models.CharField(max_length=2, choices=Region.choices, default=Region.EU)
    time_zone = models.CharField(max_length=48, choices=TIMEZONE_CHOICES,
                                 default="Europe/Malta")
```

The region maps to a currency:

```python
REGION_CURRENCY = {"US": "USD", "EU": "EUR", "UK": "GBP"}
RATES = {"USD": Decimal("1.00"), "EUR": Decimal("0.92"), "GBP": Decimal("0.79")}
```

The rates are **illustrative**, not live market data. The working solution says so in code, in the README and in the interface. In a production system you would store a rate with its source and timestamp, refresh it from a provider, and handle stale rates. You would not silently use yesterday's number indefinitely.

The formatting service does the important work:

```python
def display_price(price_usd, currency, language=None):
    amount = (Decimal(price_usd) * RATES[currency]).quantize(Decimal("0.01"))
    return format_money(amount, currency, language)

def format_money(amount, currency, language=None):
    with translation.override(language) if language else nullcontext():
        text = formats.number_format(amount, decimal_pos=2,
                                     use_l10n=True, force_grouping=True)
        active = translation.get_language() or "en"
    symbol = CURRENCY_SYMBOL[currency]
    return f"{text} {symbol}" if active.startswith("it") else f"{symbol}{text}"
```

`number_format()` is the key: it uses the active locale's decimal separator and grouping separator. English produces `€1,234.56`; Italian produces `1.234,56 €`. Symbol placement is a display convention, not part of the number, so it is handled after formatting. The same underlying `Decimal` is used throughout; floats never touch money.

The preference form writes the region and time zone and redirects to the chosen language prefix:

```python
if form.is_valid():
    form.save()
    language = form.cleaned_data["language"]
    translation.activate(language)
    response = redirect(f"/{language}/")
    response.set_cookie(settings.LANGUAGE_COOKIE_NAME, language)
    return response
```

A user can read Italian and choose UK prices. Language and region are independent on purpose.

![Figure 11 — One stored USD price becomes three honest regional representations.](images/fig16_region_matrix.png)

*Figure 11 — One stored USD price becomes three honest regional representations.*

## 5.6 Time zones and locale-aware dates

Every timestamp is stored with a time zone (effectively UTC in PostgreSQL and SQLite with `USE_TZ=True`). The display layer converts it:

```python
from zoneinfo import ZoneInfo
from django.utils import timezone, formats, translation

def format_observed_at(value, zone_name, language=None):
    local = timezone.localtime(value, ZoneInfo(zone_name))
    with translation.override(language) if language else nullcontext():
        return formats.date_format(local, "SHORT_DATETIME_FORMAT")
```

Two separate concepts are happening:

- **The instant** is fixed. The same observation is 16:00 UTC, 17:00 in Malta and 11:00 in New York on that date.
- **The format** is local. `SHORT_DATETIME_FORMAT` resolves to the date and time pattern of the active language, so Italian and English readers see familiar ordering and separators.

For a signed-in user, a small middleware activates the preferred time zone for the request:

```python
class UserTimeZoneMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated:
            timezone.activate(preference_for(request.user).time_zone)
        try:
            return self.get_response(request)
        finally:
            timezone.deactivate()
```

The `finally` matters: worker threads are reused across requests, and a leftover timezone would leak into the next user's page. The API formats each timestamp explicitly instead of relying on request state, so it is correct for anonymous callers too.

> **A word on dates.** Do not store localized strings. Store an instant and a timezone identifier, format at the edge, and pass ISO-8601 in APIs when a machine will consume it. Human-facing strings and machine-facing timestamps are different contracts.

## 5.7 Challenge 3: a locale-aware API

The API endpoint lives outside the language prefix:

```text
GET /api/prices/AAPL/?lang=it&region=EU
```

It uses the same formatting service as the HTML page:

```python
language = request.query_params.get("lang") or request.LANGUAGE_CODE or "en"
language = language.split("-")[0].lower()
region = request.query_params.get("region") or preference.region

with translation.override(language):
    return Response({
        "symbol": ticker.symbol,
        "price": display_price(snapshot.price_usd, currency_for(region), language),
        "currency": currency_for(region),
        "observed_at": format_observed_at(snapshot.observed_at, zone_name, language),
        "language": language,
        "region": region,
    })
```

The response for `lang=it&region=EU` contains values such as:

```json
{
  "symbol": "AAPL",
  "price": "92,00 €",
  "price_usd": "100.0000",
  "currency": "EUR",
  "observed_at": "07/12/2026 17:00",
  "language": "it",
  "region": "EU",
  "time_zone": "Europe/Malta"
}
```

Two contracts are visible: `price` is for humans, `price_usd` is a canonical machine value. In a larger API you would also return an ISO-8601 timestamp field such as `observed_at_iso`, and document that localised fields are for display only. The Swagger page at `/api/docs/` is generated by `drf-spectacular`; it documents the query parameters and response shape.

The API demonstrates the difference between the two language signals:

- `?lang=it` is explicit and wins.
- Without `?lang`, `Accept-Language: it` is used by `LocaleMiddleware`.
- Without either, the fallback is English.

`LocaleMiddleware` is doing the header negotiation; the endpoint only has to read `request.LANGUAGE_CODE`.

## 5.8 Tests and checkpoint

Run:

```bash
cd sourcecode/section_5/working_solution
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo_data --with-demo-user
python manage.py test
```

The suite covers:

- English and Italian dashboard rendering;
- the language switcher setting the language cookie;
- the preference form saving region, time zone and language;
- dollar/euro/pound symbol placement and locale separators;
- grouping and decimal separators (`€1,234.56` versus `1.234,56 €`);
- time-zone conversion for the same instant;
- translation activation with `override()`;
- API `Accept-Language`, explicit `?lang`, explicit `?region`, invalid regions and unknown tickers;
- seed data and demo-user idempotency.

Manual checks:

1. Visit `/en/` and `/it/`; confirm the navigation, labels and flash messages translate.
2. Change the language selector; confirm the cookie and the URL prefix.
3. Open Preferences, choose EU / Europe/Malta / Italian; confirm the redirect to `/it/` and euro formatting.
4. Change to US / New York / English; confirm dollar formatting and a different observation time.
5. Call `/api/prices/AAPL/?lang=it&region=EU`; confirm `price` uses a comma and `€`.
6. Call the same endpoint with header `Accept-Language: it` and no `lang`; confirm Italian.
7. Open `/api/docs/` and inspect the query parameters.
8. Break a `.po` placeholder deliberately; confirm `compilemessages` reports it. Restore it.

> **If you get stuck.** Compare `config/settings.py`, `config/urls.py`, `stocks/models.py`, `stocks/middleware.py`, `stocks/services/formatting.py`, `stocks/views.py`, `api/views.py`, the templates and `locale/it/LC_MESSAGES/django.po` with the working solution. The skeleton has the routes, models and page shells but leaves the catalogue, preference flow and formatting functions as TODOs.

## 5.9 Troubleshooting and extensions

**Every string stays English** — the `.mo` file is missing, stale, or the language is not in `LANGUAGES`. Run `compilemessages`, confirm `LOCALE_PATHS`, and visit `/it/` explicitly.

**The language switcher returns 405** — it is a GET link. Use a POST form with `{% csrf_token %}` and a `next` field.

**The URL prefix is ignored** — `i18n_patterns` is missing, `LocaleMiddleware` is in the wrong position, or a custom URLconf bypasses the prefix.

**Prices look American in Italian** — the code is using `floatformat` or a Python f-string rather than `formats.number_format()`; `floatformat` does not apply territorial separators. Keep formatting in one service and test both locales.

**A timestamp is one hour off** — a fixed offset or the server timezone was used instead of the IANA zone. Store UTC, convert with `zoneinfo`/`timezone.localtime()`, and test a daylight-saving boundary.

**`gettext` at import time shows English** — a non-lazy translation was evaluated before the request language was active. Use `gettext_lazy` for module-level strings.

**The API ignores `Accept-Language`** — `LocaleMiddleware` is missing, the header is absent, or the endpoint overrides the language unconditionally. Keep an explicit precedence order and document it.

**Extend it.** Add a third language and its catalogue. Add a language cookie banner. Localise the admin (Django ships many translations). Add a currency provider with caching and stale-rate warnings. Add `observed_at_iso` to the API and a versioned contract. Add locale-aware sorting with `django.contrib.postgres` collations. Add right-to-left layout for a language such as Arabic and test the whole page, not just one label. Add screenshot tests for the `/en/` and `/it/` pages. Add a translation coverage check to CI.
