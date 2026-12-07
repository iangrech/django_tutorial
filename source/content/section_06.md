# Section 6 — Seeing the Shape: Charts with Matplotlib

> **The brief.** On the stock page, draw a line chart of stored prices. Let the visitor choose the last day, week, month or year. The chart must be generated on the server, returned as an image, and work even when there is no data.

Numbers in a table are precise but hard to read. A chart is a compression algorithm for the eye: it turns hundreds of observations into a shape. The challenge is not "call a plotting library". It is choosing an honest range, handling missing data, keeping the endpoint fast enough, and making the image accessible.

![Figure 12 — The chart page: range controls, a server-generated line, and recent values.](images/fig08_chart.png)

*Figure 12 — The chart page: range controls, a server-generated line, and recent values.*

## 6.1 Why generate the chart on the server?

There are two common approaches.

**Client-side charts** (Chart.js, D3, Plotly) send the data as JSON and draw in the browser. They are interactive, can show tooltips on hover, and offload work to the visitor's machine. They also require JavaScript, expose the raw data to the page, and add a large dependency.

**Server-side charts** (Matplotlib, Plotly static export) render a PNG or SVG on the server. They work without JavaScript, are easy to email or include in a report, and keep the rendering logic in Python. They are static images: no hover tooltips unless you add an image map or overlay.

This section uses server-side Matplotlib because it fits the book's progression: the same price table that feeds the HTML page can feed an image endpoint, and the chart is immediately usable in an email (Section 7) or a PDF. In a dashboard with heavy interaction, a client-side library is often the better choice. The architecture question is more important than the library.

## 6.2 Matplotlib in a web process

Matplotlib is designed for scripts and notebooks, not web workers. Three rules keep it safe:

1. **Use the `Agg` backend.** It renders to a buffer without needing a display. Set it before importing `pyplot`:
   ```python
   import matplotlib
   matplotlib.use("Agg")
   ```
   The working solution imports `Figure` and `FigureCanvasAgg` directly and never imports `pyplot`, which avoids global state and is the cleanest choice in a server process.

2. **Set a writable config directory.** Matplotlib wants a font cache. In a container or a service with a read-only home directory, set `MPLCONFIGDIR` before importing Matplotlib:
   ```python
   os.environ.setdefault("MPLCONFIGDIR", os.path.join(tempfile.gettempdir(), "stock_tracker_matplotlib"))
   ```

3. **Never write per-request files to disk.** Render into a `BytesIO` and return the bytes. A file per request is a cleanup bug waiting to happen, and concurrent requests would collide on the same filename:
   ```python
   buffer = BytesIO()
   canvas.print_png(buffer)
   return buffer.getvalue()
   ```

Matplotlib objects are not thread-safe in every respect. Each request creates its own `Figure` and `Canvas`; do not reuse a global figure across requests. If chart generation becomes CPU-heavy, move it to a queue and cache the result (see 6.6).

Install it:

```bash
pip install "matplotlib>=3.8,<4"
```

On a minimal Linux server you may also need the `libfreetype` and font packages. The `python:3.12-slim` Docker image in Section 9 includes a note about this.

## 6.3 The chart service

The service lives at `stocks/services/charts.py`. It has one public job: turn a symbol, a set of snapshots and a period into a PNG buffer. The view does not know about colours; the service does not know about HTTP.

```python
PERIODS = {
    "1d": {"label": "Last day", "days": 1, "date_format": "%H:%M"},
    "1w": {"label": "Last week", "days": 7, "date_format": "%a %d %b"},
    "1m": {"label": "Last month", "days": 30, "date_format": "%d %b"},
    "1y": {"label": "Last year", "days": 365, "date_format": "%b %Y"},
}
```

`normalise_period()` is a tiny allow-list:

```python
def normalise_period(value):
    return value if value in PERIODS else DEFAULT_PERIOD
```

Never pass a user-supplied period directly into a date calculation or a template without validating it. An allow-list is simpler and safer than trying to parse arbitrary values.

`period_start()` returns the inclusive start of the range:

```python
def period_start(period, now=None):
    reference = now or timezone.now()
    return reference - timedelta(days=PERIODS[normalise_period(period)]["days"])
```

The view filters in the database, not in Python:

```python
snapshots = ticker.prices.filter(
    observed_at__gte=period_start(period)
).order_by("observed_at")
```

This matters. Loading every snapshot in the table and slicing in Python works in a tutorial with 30 rows and fails in production with 3 million. Let the database do the range filter; the index on `(ticker_id, observed_at)` is built for exactly this query.

The renderer sorts the rows by time (even though the database query is already ordered, the service is reusable), converts `Decimal` to `float`, and draws:

```python
times = [...]
prices = [float(snapshot.price) for snapshot in snapshots]

figure = Figure(figsize=(9, 4.2), dpi=110, facecolor="#ffffff")
canvas = FigureCanvasAgg(figure)
ax = figure.add_subplot(111)
ax.plot(times, prices, color="#2563eb", linewidth=2)
ax.fill_between(times, prices, min(prices), color="#2563eb", alpha=0.08)
```

The `min(prices)` baseline is a subtle choice. Filling down to zero would exaggerate changes for a stock that trades around $200; filling down to the minimum shows the shape of the range. Label the y-axis so the reader knows the scale. A chart that starts at a non-zero baseline can mislead, but a $200 stock chart starting at zero is a flat line. Financial charts conventionally use a zoomed y-axis; the title and labels must make that clear. There is no neutral choice; there is only an honest one.

Date formatting changes by period:

```python
ax.xaxis.set_major_locator(AutoDateLocator(minticks=3, maxticks=7))
ax.xaxis.set_major_formatter(DateFormatter(PERIODS[period]["date_format"]))
ax.yaxis.set_major_formatter(StrMethodFormatter("${x:,.2f}"))
```

`AutoDateLocator` chooses sensible tick positions; `DateFormatter` controls the label format. The y-axis uses a dollar format with thousands separators. These small details make a chart look professional and prevent misreading `232.1` as `2321`.

The empty state is a rendered PNG, not a 404:

```python
if not rows:
    return _empty_chart(symbol, period)
```

The template could check `has_data` and show a text message instead, and it does. The PNG fallback matters because the `<img>` tag may be opened directly or embedded elsewhere. A broken image icon is a worse user experience than a clear "No price data yet" placeholder.

## 6.4 The endpoint and the period controls

The page is `/stocks/<symbol>/?period=1m`. The image is `/stocks/<symbol>/chart.png?period=1m`. Keeping them separate means the browser can cache the image independently (or not, as we choose) and the page can re-render its text without regenerating the chart.

```python
@login_required
def chart_png(request, symbol):
    ticker = get_object_or_404(Ticker, symbol__iexact=symbol)
    period = normalise_period(request.GET.get("period"))
    snapshots = ticker.prices.filter(
        observed_at__gte=period_start(period)
    ).order_by("observed_at")

    buffer = render_price_chart(ticker.symbol, snapshots, period=period)
    response = HttpResponse(buffer.getvalue(), content_type="image/png")
    response["Cache-Control"] = "no-store, max-age=0"
    return response
```

`content_type="image/png"` is required. Without it, the browser may try to download the bytes or display them as text. `Cache-Control: no-store` is deliberately conservative while learning: fresh data should appear immediately. In production, a short cache (`max-age=60`) with a cache-busting period key is often better. Decide based on how often prices change and how expensive rendering is.

The page passes a list of choices to the template:

```python
context = {
    "period": period,
    "period_label": PERIODS[period]["label"],
    "period_choices": period_choices(period),
    "snapshots": snapshots,
    "has_data": bool(snapshots),
    "latest": snapshots[0] if snapshots else None,
}
```

The template renders links:

```django
{% for choice in period_choices %}
  <a class="period-button{% if choice.selected %} is-active{% endif %}"
     href="?period={{ choice.key }}"
     {% if choice.selected %}aria-current="page"{% endif %}>
    {{ choice.label }}
  </a>
{% endfor %}

{% if has_data %}
  <img class="price-chart"
       src="{% url 'chart_png' ticker.symbol %}?period={{ period }}"
       alt="Line chart of {{ ticker.symbol }} prices for {{ period_label|lower }}"
       width="990" height="462">
{% endif %}
```

The `alt` text is not optional. A chart is an image; a screen-reader user needs a description. The `width` and `height` attributes reserve layout space and prevent the page from jumping when the image loads. The `aria-current="page"` attribute tells assistive technology which range is active. This is the kind of small detail that separates a demo from a usable product.

The links use a relative query string (`?period=1w`), so they preserve the current path automatically. If you add more query parameters later, build the URL with `request.GET.urlencode()` or a small helper rather than concatenating strings.

## 6.5 The data table below the chart

The reference page keeps the table. A chart is a summary; the table is the evidence. Each row shows the observation time, price and source. The source column matters: if a row says `demo`, the visitor knows the point was generated locally.

The table also gives the page a no-JavaScript, copyable, screen-readable representation of the same data. This is good practice for accessibility and for testing: a test can assert the row text without decoding a PNG.

## 6.6 Performance, caching and honesty

A chart request does real work: query, sort, layout, rasterise. At low traffic it is invisible. At high traffic it can become the most expensive endpoint on the site. Options, in increasing order of complexity:

1. **Cache the PNG for a short period.** Use a cache key of `symbol + period + latest_observation_id`. A new snapshot invalidates the key naturally.
2. **Cache the underlying queryset** or a downsampled series. Do not cache user-specific data without a user key.
3. **Precompute daily summaries** in a table or materialised view. A one-year chart rarely needs every minute.
4. **Move generation off the request path** for large ranges and email reports: generate once, store the PNG, serve it.
5. **Use SVG** if you need crisp scaling and smaller files for line charts. Matplotlib can write SVG to a buffer; the trade-off is larger DOM and potential font issues.

Django's cache framework makes option 1 straightforward:

```python
from django.core.cache import cache

key = f"chart:{ticker.symbol}:{period}:{latest_id}"
png = cache.get(key)
if png is None:
    png = render_price_chart(...).getvalue()
    cache.set(key, png, timeout=120)
```

Measure before optimising. A chart of 30 points is fast; a chart of 500,000 points is a different problem. Downsample with a documented method (for example, keep the first and last point of each bucket plus the min and max) so the shape is not lost.

Two sources of dishonesty to avoid:

- **Missing data.** A line drawn between two points a month apart implies observations in between that may not exist. If there are gaps, show markers or break the line. Matplotlib will happily connect across a gap; you must decide whether that is truthful.
- **Axis truncation.** A zoomed y-axis makes small moves look dramatic. Label the axis and consider a note such as "y-axis starts at the range minimum". For a tutorial, this is a design decision; for a financial product, it is a disclosure issue.

## 6.7 Tests and checkpoint

Run:

```bash
cd sourcecode/section_6/working_solution
USE_SQLITE=1 python manage.py check
USE_SQLITE=1 python manage.py test
```

The tests cover:

- login required on the stock pages;
- the list page and latest price;
- the detail page containing all four period controls, the chart image URL and the data table;
- invalid period fallback to one month;
- the no-data state;
- the chart endpoint returning a real PNG (`\x89PNG` header) for data, no data and all four periods;
- a 404 for an unknown ticker;
- the API and Swagger page still working.

Manual checks:

1. Open `/stocks/AAPL/` and confirm the line matches the table.
2. Switch to "Last week" and "Last year"; confirm the URL, the active button and the image all change.
3. Edit the URL to `?period=banana`; confirm it falls back to last month instead of raising an error.
4. Open `/stocks/AAPL/chart.png?period=1m` directly; confirm the browser displays the image.
5. Create a ticker with no snapshots and open its page; confirm the empty state and placeholder image.
6. Resize the browser to a narrow width; confirm the image scales and the table remains readable.

> **If you get stuck.** Compare `stocks/services/charts.py`, `stocks/views.py`, the two stock templates and the chart tests with the working solution. The skeleton wires the image URL but leaves the service and period filtering as TODOs.

## 6.8 Troubleshooting and extensions

**`ImportError: Cannot load backend 'TkAgg'`** — Matplotlib is trying to use a GUI backend. Set `Agg` before importing pyplot, or import `Figure`/`FigureCanvasAgg` directly as the working solution does.

**The chart is empty for "Last day"** — the seed data is daily at 16:00 UTC, and "last day" may not contain a point depending on the current time. Seed more frequent demo data or use a wider range.

**The image is a broken icon** — check the endpoint's content type, the URL in the template, and whether an exception was rendered as HTML with status 500. Open the image URL directly.

**The chart colours are wrong in dark mode** — the PNG has a white background by design. If the site supports dark mode, generate a dark variant or place the image on a white card.

**Memory grows over time** — close figures explicitly (`plt.close(figure)`) if you use pyplot, and avoid retaining buffers. The working solution creates a new `Figure` per request and lets it be collected; large-scale use should still be load-tested.

**Extend it.** Add a volume chart below the price chart. Add a moving average line. Add a date-range picker and validate it. Add a "download CSV" link for the visible range. Cache the PNG with a latest-snapshot key. Add a chart to the email in Section 7 as an inline image. Replace Matplotlib with an interactive client chart and compare the trade-offs in a short design note.
