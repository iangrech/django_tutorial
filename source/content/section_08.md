# Section 8 — The Atlas: Putting Headquarters on a Map

> **The brief.** When a visitor opens a stock, show the company's head office on a Google Map with a pin at its coordinates. Store the address and coordinates with the ticker. Make the page work even when no map API key is configured.

A price is a number. A location is a story. The head office tells you where the company is anchored, which regulator and timezone apply, and what the commute looks like. This section adds geospatial data to the model, renders a map, and treats the map key as the secret it is.

![Figure 14 — The stock page with a head-office pin and address card.](images/fig10_map.png)

*Figure 14 — The stock page with a head-office pin and address card.*

## 8.1 What maps need

To put a pin on a map you need three things:

1. **Coordinates** — latitude and longitude. A pin is a point, not an address.
2. **A map provider** — Google Maps, OpenStreetMap, Mapbox, Apple MapKit and others.
3. **A client-side key or a server-side proxy** — Google Maps JavaScript API requires a key; OpenStreetMap tiles generally do not.

Addresses and coordinates are different kinds of data. An address is human-readable and may change; a coordinate is a precise point (within the accuracy of the geocoder). Store both. The address is what you show; the coordinates are what you plot. Do not geocode on every page view: it costs money, adds latency, and produces a different point if the provider's data changes. Geocode once, review it, store it.

Google Maps has two relevant products:

- **Maps JavaScript API** — an interactive map rendered by JavaScript in the browser. It supports markers, info windows, gestures and custom styling. This is what the tutorial uses when a key is present.
- **Maps Embed API / Static Maps API** — an iframe URL or a static image. Simpler, but less interactive and still typically keyed/billed.

The fallback in the working solution is an OpenStreetMap embed. It is not a Google Map, and the page says so. That honesty is important: a map that silently changes provider can mislead a user about coverage, data and terms.

## 8.2 Add headquarters fields to the model

The migration `0002_ticker_hq_location.py` adds four fields:

```python
class Ticker(models.Model):
    symbol = models.CharField(max_length=12, unique=True)
    name = models.CharField(max_length=120)

    hq_name = models.CharField(max_length=160, blank=True)
    hq_address = models.CharField(max_length=255, blank=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
```

Why `Decimal` rather than `FloatField`? Latitude and longitude are not money, but decimal storage gives you exact round-tripping and predictable display. A six-decimal longitude is precise to roughly 10 centimetres at the equator; that is plenty for a headquarters. `max_digits=9, decimal_places=6` allows values from -999.999999 to 999.999999, which comfortably covers -180 to 180 and -90 to 90. Validation at the application boundary is still needed:

```python
def clean(self):
    if self.latitude is not None and not -90 <= self.latitude <= 90:
        raise ValidationError({"latitude": "Latitude must be between -90 and 90."})
    if self.longitude is not None and not -180 <= self.longitude <= 180:
        raise ValidationError({"longitude": "Longitude must be between -180 and 180."})
```

Model `clean()` is not called automatically by `save()`. Call `full_clean()` in forms, admin or a data import, or implement database check constraints. Add the constraint in a migration if the data must be valid at the database level.

A helper property keeps templates readable:

```python
@property
def has_hq_location(self):
    return self.latitude is not None and self.longitude is not None
```

The seed command fills five real head offices:

| Ticker | Headquarters | Coordinates |
|---|---|---|
| AAPL | Apple Park, Cupertino | 37.334900, -122.009000 |
| MSFT | Microsoft Redmond Campus | 47.639600, -122.128400 |
| GOOGL | Googleplex, Mountain View | 37.422000, -122.084100 |
| AMZN | Amazon HQ, Seattle | 47.622500, -122.336200 |
| TSLA | Tesla Giga Texas, Austin | 30.223400, -97.617300 |

Run:

```bash
python manage.py seed_demo_data
```

The command uses `update_or_create`, so running it twice does not duplicate tickers and keeps the coordinates current.

## 8.3 Configure the Google Maps key

Create an API key in the Google Cloud Console:

1. Create or select a project.
2. Enable **Maps JavaScript API**.
3. Create an API key under **Credentials**.
4. **Restrict the key** to your site's HTTP referrers: `http://127.0.0.1:8000/*` for development and `https://your-domain.example/*` for production.
5. Restrict the key to the Maps JavaScript API only.
6. Set a budget and quota alert. A leaked unrestricted key can generate a large bill.

Put the key in `.env`, never in Git:

```env
GOOGLE_MAPS_API_KEY=your-restricted-key
```

`settings.py` reads it:

```python
GOOGLE_MAPS_API_KEY = os.environ.get("GOOGLE_MAPS_API_KEY", "")
```

The template branches on the key and on the presence of coordinates. If either is missing, it does not emit the Google script tag at all.

> **A browser key is public by design.** It will be visible in the page source. Restrictions, quotas and billing alerts are the controls. Do not try to "hide" it in JavaScript; that is not possible. Do not use a server key for the JavaScript API.

## 8.4 The map template

The page provides a container with the coordinates in data attributes:

```django
<div id="hq-map" class="map"
     data-latitude="{{ ticker.latitude|default:'' }}"
     data-longitude="{{ ticker.longitude|default:'' }}"
     data-label="{{ ticker.hq_name|default:ticker.symbol|escapejs }}"></div>
```

When a key and coordinates exist, the page initialises the map:

```html
<script>
  function initHqMap() {
    const node = document.getElementById("hq-map");
    const position = {
      lat: parseFloat(node.dataset.latitude),
      lng: parseFloat(node.dataset.longitude)
    };
    const map = new google.maps.Map(node, {
      center: position,
      zoom: 14,
      mapTypeControl: false,
      streetViewControl: false
    });
    new google.maps.Marker({
      position: position,
      map: map,
      title: node.dataset.label
    });
  }
</script>
<script async defer
  src="https://maps.googleapis.com/maps/api/js?key={{ google_maps_api_key|urlencode }}&callback=initHqMap&loading=async"></script>
```

What each part does:

- **`google.maps.Map`** attaches a map to the `div`. `center` and `zoom` are required.
- **`google.maps.Marker`** places the pin. `title` becomes the hover tooltip.
- **`callback=initHqMap`** tells the Maps loader to call your function when the API is ready. Without it, `google` may be undefined.
- **`loading=async`** lets the browser load the script without blocking the rest of the page.
- **`|urlencode`** escapes the key. **`|escapejs`** makes the label safe inside a JavaScript string. These filters matter; a quote in an address should not break the page.
- **`async defer`** are HTML attributes. `async` downloads in parallel; `defer` runs after parsing. The callback is the reliable synchronisation point.

The API key is rendered into the page. If the template is cached and shared between users, that is fine — it is the same public key. Do not put a server-side secret in a cached page.

## 8.5 The no-key and no-coordinate fallbacks

The template has three branches:

1. **Key + coordinates** → Google Maps JavaScript API.
2. **Coordinates, no key** → an OpenStreetMap embed with a marker, plus a visible note: "Google Maps key not configured."
3. **No coordinates** → a placeholder explaining that the location has not been recorded.

The fallback uses an iframe:

```django
<iframe
  class="map"
  title="OpenStreetMap location of {{ ticker.hq_name|escape }}"
  src="https://www.openstreetmap.org/export/embed.html?bbox={{ map_bbox|urlencode }}&amp;layer=mapnik&amp;marker={{ ticker.latitude }},{{ ticker.longitude }}"
  loading="lazy"></iframe>
```

`map_bbox` is built in the view as a small box around the point:

```python
context["map_bbox"] = (
    f"{lng - 0.01:.4f},{lat - 0.01:.4f},{lng + 0.01:.4f},{lat + 0.01:.4f}"
)
```

OpenStreetMap's embed uses `west,south,east,north`, not the more familiar `south,west,north,east`. The order is easy to get wrong; the map appears in the wrong place or zooms to the ocean. Read the provider's documentation, and test with a known point.

The iframe `title` is required for accessibility. `loading="lazy"` defers loading until the map is near the viewport, which improves page speed. The fallback still makes a request to `openstreetmap.org` when it is displayed; mention that in a privacy notice if your site has one.

Why not silently use Google without a key? Because the JavaScript API will fail, often with a console error or a grey box. A clear fallback is a better user experience and a better teaching example.

## 8.6 Server-side vs client-side geocoding

The tutorial stores coordinates, so no geocoding happens at request time. If you need to turn an address into coordinates:

- **Geocode once, at data-entry time.** Review the result, store it, and record the provider and accuracy.
- **Do not geocode in a page view.** It is a network call, often billed, and can fail.
- **Do not geocode in a template.** Templates are for presentation.
- **Cache and rate-limit** any geocoding API you use.
- **Respect terms of service.** Google's geocoding results have caching and display restrictions; read them before storing coordinates long-term.

A management command is the right place:

```python
class Command(BaseCommand):
    def handle(self, *args, **options):
        for ticker in Ticker.objects.filter(latitude__isnull=True):
            result = geocode(ticker.hq_address)
            ticker.latitude = result.lat
            ticker.longitude = result.lng
            ticker.save(update_fields=["latitude", "longitude"])
```

Add a `--dry-run`, logging, retries and a review step. A wrong coordinate is worse than no coordinate because it looks authoritative.

## 8.7 Privacy, cost and reliability

Maps are third-party content. When a visitor loads the page, their browser contacts Google or OpenStreetMap, sending the page URL, IP address and browser details. That may be personal data under privacy laws. Disclose it in your privacy policy, and consider a click-to-load map so the request happens only after consent.

Cost control for Google Maps:

- restrict the key by HTTP referrer and API;
- set quotas and budget alerts;
- don't load the API on pages that do not show a map;
- consider a static map image for simple pins;
- cache the map page, not the key;
- monitor usage.

Reliability:

- the map script can be blocked by an ad blocker or a corporate proxy;
- the page must remain usable without it — the address and coordinates are already visible;
- a JavaScript error in the map initialiser must not break the rest of the page;
- test the no-key branch in CI (the working tests do).

The tests assert that rendering the page makes **no server-side network calls**. The template emits URLs; the browser fetches them. This is an important distinction: your Django tests should not depend on Google being reachable, and your server should not proxy map tiles unless you have a reason.

## 8.8 Tests and checkpoint

Run:

```bash
cd sourcecode/section_8/working_solution
USE_SQLITE=1 python manage.py check
USE_SQLITE=1 python manage.py test
```

The tests cover:

- headquarters fields and the `has_hq_location` property;
- the map container and address in the page;
- the OpenStreetMap fallback when no key is set;
- the Google script tag when a key is present;
- the placeholder when coordinates are missing;
- no server-side network request when rendering;
- case-insensitive symbol lookup;
- the seed command creating realistic locations and remaining idempotent;
- the API exposing the headquarters fields.

Manual checks:

1. Run the server with no key and open `/stocks/AAPL/`; confirm the address, coordinates and OSM fallback.
2. Add a restricted key to `.env`, restart, and confirm the Google map and pin.
3. Open the browser console; confirm there are no map errors.
4. Open a ticker with no coordinates; confirm the placeholder.
5. Check the page source for `maps.googleapis.com` only when the key is configured.
6. Test on a narrow screen; confirm the map has a usable height and does not overflow.

> **If you get stuck.** Compare the model and migration, the seed command, `TickerDetailView`, `ticker_detail.html` and the map tests with the working solution. The skeleton leaves the HQ fields and the map container in place but marks the view context and script branches as TODOs.

## 8.9 Troubleshooting and extensions

**The map is grey** — the key is invalid, restricted to the wrong referrer, or the Maps JavaScript API is not enabled. Open the browser console and the Network tab. Check the Google Cloud project.

**`RefererNotAllowedMapError`** — add `http://127.0.0.1:8000/*` and your production origin to the key restrictions. Do not remove restrictions to "fix" it.

**The pin is in the ocean** — latitude and longitude are swapped, or the bbox order for OSM is wrong. Latitude is -90 to 90; longitude is -180 to 180. Check a known point.

**The map code runs before `google` exists** — the callback is missing or the script is not actually loaded because the key was empty. Use the callback, and do not initialise on `DOMContentLoaded` alone.

**The iframe is blocked** — a Content Security Policy or an iframe-embedding header is preventing it. Add the provider to `frame-src` if you have a CSP, and check the provider's embedding terms.

**Extend it.** Add a "Open in Google Maps" link. Add a second pin for a data centre. Cluster multiple offices. Replace the marker with a custom SVG. Add a "use my location" button (with permission). Add a click-to-load consent wrapper. Add a management command that geocodes missing addresses with a dry-run and stores the provider. Add a static fallback image from a tile server you control.
