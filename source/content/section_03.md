# Section 3 — The Vault: PostgreSQL, Models and History

> **The brief.** Stop throwing data away. Design two PostgreSQL tables — one for tickers and one for price snapshots — and let Django use them. Write a script that fetches current quotes for a list of stocks and stores them. Then build a web page where a visitor picks a ticker from a drop-down and sees its stored price history.

The previous section fetched a price and displayed it. That is not an observatory; it is a window. To see a trend, compare dates, draw a chart and send an alert, prices must be stored with timestamps. This section introduces the relational model, Django's ORM, migrations, a plain PostgreSQL DDL script, a management command and a read-only API over the same rows.

The working project is standalone: it does not import Section 2's code. It starts a fresh `djangofinsim`-style project with a `stocks` app and an `api` app, and it defaults to PostgreSQL while supporting SQLite for a quick demo.

## 3.1 From files to a database

A spreadsheet is a database with poor discipline. A CSV file is a database with no constraints. A real database gives you:

- **types** — a price is numeric, not "twelve-ish";
- **constraints** — a ticker symbol is unique; a price cannot be null;
- **relationships** — every price belongs to a known ticker;
- **transactions** — a failed write leaves no half-finished state;
- **concurrent access** — two users can read while one writes;
- **indexes** — looking up one ticker's latest prices does not scan everything;
- **durability** — a crash does not silently lose the last hour.

Django's ORM is a Python layer over SQL. It is not a replacement for SQL. You will write Python (`Ticker.objects.get(...)`) most of the time, but you must understand the generated SQL to design indexes, diagnose slow pages and write a DDL script that means the same thing as the models.

## 3.2 Set up PostgreSQL

You have two good options. Choose one.

### Option A — Docker Compose (recommended for learning)

The working solution includes a `docker-compose.yml`:

```yaml
services:
  db:
    image: postgres:16
    environment:
      POSTGRES_DB: stocks
      POSTGRES_USER: stocks
      POSTGRES_PASSWORD: stocks
    ports:
      - "5432:5432"
    volumes:
      - stock_data:/var/lib/postgresql/data
volumes:
  stock_data:
```

Start it:

```bash
cd sourcecode/section_3/working_solution
cp .env.example .env
docker compose up -d db
docker compose ps
```

The container reports healthy when PostgreSQL is ready. The data survives `docker compose down`; it is removed only if you also pass `-v`.

### Option B — a local PostgreSQL installation

On macOS with Homebrew:

```bash
brew install postgresql@16
brew services start postgresql@16
createdb stocks
psql -d stocks -c "CREATE USER stocks WITH PASSWORD 'stocks';"
psql -d stocks -c "GRANT ALL PRIVILEGES ON DATABASE stocks TO stocks;"
```

On Ubuntu/Debian:

```bash
sudo apt update
sudo apt install postgresql postgresql-contrib
sudo systemctl enable --now postgresql
sudo -u postgres psql -c "CREATE USER stocks WITH PASSWORD 'stocks';"
sudo -u postgres psql -c "CREATE DATABASE stocks OWNER stocks;"
```

On Windows, install the official PostgreSQL 16 installer, keep the default port 5432, and use pgAdmin or `psql` to create the database and user. Add `C:\Program Files\PostgreSQL\16\bin` to `PATH` if you want `psql` in every terminal.

The project reads `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`, or a single `DATABASE_URL`. Copy `.env.example` to `.env` and adjust. Never commit `.env`.

### Option C — SQLite for a two-minute demo

```bash
USE_SQLITE=1 python manage.py migrate
USE_SQLITE=1 python manage.py seed_demo_data
USE_SQLITE=1 python manage.py runserver
```

SQLite is excellent for tests and classroom demos. It is not the target of this section. The DDL and the production settings are PostgreSQL-specific where it matters.

## 3.3 The schema

The data model is intentionally small:

![Figure 7 — Ticker and PriceSnapshot: a one-to-many relationship.](images/fig05_schema.png)

*Figure 7 — Ticker and PriceSnapshot: a one-to-many relationship.*

**`stocks_ticker`** holds one row per company or fund: a primary key, a unique symbol, a human-readable name, and a creation timestamp.

**`stocks_pricesnapshot`** holds one row per observation: a primary key, a foreign key to the ticker, a numeric price, a timezone-aware timestamp, and the source of the observation.

The unique constraint on `(ticker_id, observed_at)` is the most important design decision. It makes a loader **idempotent**: running `fetch_prices AAPL` twice in the same minute updates the existing row rather than creating a duplicate. Without it, every scheduled run would multiply the table and every chart would show phantom observations.

### The PostgreSQL DDL

The file is `db/schema.sql` in the working solution. Read it as the database's view of the truth:

```sql
BEGIN;

CREATE TABLE stocks_ticker (
    id          bigint GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    symbol      varchar(16) NOT NULL UNIQUE,
    name        varchar(128) NOT NULL,
    created_at  timestamp with time zone NOT NULL DEFAULT now()
);

CREATE TABLE stocks_pricesnapshot (
    id           bigint GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    ticker_id    bigint NOT NULL REFERENCES stocks_ticker(id) ON DELETE CASCADE,
    price        numeric(12, 4) NOT NULL,
    observed_at  timestamp with time zone NOT NULL,
    source       varchar(64) NOT NULL,
    CONSTRAINT uniq_price_ticker_observed_at UNIQUE (ticker_id, observed_at)
);

CREATE INDEX stocks_prices_ticker_obs_idx
    ON stocks_pricesnapshot (ticker_id, observed_at DESC);
CREATE INDEX stocks_prices_observed_idx
    ON stocks_pricesnapshot (observed_at);

COMMIT;
```

A few choices deserve explanation:

- **`numeric(12, 4)`** stores exact decimal values. Never use `float` for money. Binary floating point cannot represent `0.10` exactly, and repeated arithmetic accumulates error. Django's `DecimalField` maps to `numeric`.
- **`timestamp with time zone`** stores an instant, not a wall-clock reading. PostgreSQL normalises it to UTC internally. Django's `USE_TZ = True` plus `DateTimeField` produces this type. Store UTC; format in the user's timezone at the edge.
- **`ON DELETE CASCADE`** means deleting a ticker deletes its prices. That is convenient for a tutorial and dangerous in production. For an audit-sensitive system, use `RESTRICT` or a soft delete instead, and decide deliberately.
- **The composite index** on `(ticker_id, observed_at DESC)` matches the most common query: "the latest N prices for this ticker". PostgreSQL can walk the index backwards and stop after N rows.
- **The `observed_at` index** supports global time-range queries such as "everything fetched in the last hour".

Run the DDL manually only if you are provisioning a database outside Django:

```bash
psql "postgresql://stocks:stocks@localhost:5432/stocks" -f db/schema.sql
```

If you create the tables by hand, tell Django the initial migration is already applied:

```bash
python manage.py migrate --fake-initial
```

For a normal Django project, **do not run the DDL by hand**. Use migrations, which are versioned, reversible and able to carry data changes. The DDL script is included because seeing the SQL is educational and because some production environments require a DBA-reviewed schema script.

## 3.4 Models: the Python view of the schema

`stocks/models.py`:

```python
class Ticker(models.Model):
    symbol = models.CharField(max_length=16, unique=True)
    name = models.CharField(max_length=128)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["symbol"]

    def __str__(self):
        return f"{self.symbol} — {self.name}"


class PriceSnapshot(models.Model):
    ticker = models.ForeignKey(Ticker, on_delete=models.CASCADE, related_name="prices")
    price = models.DecimalField(max_digits=12, decimal_places=4)
    observed_at = models.DateTimeField()
    source = models.CharField(max_length=64, default="demo")

    class Meta:
        ordering = ["-observed_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["ticker", "observed_at"],
                name="uniq_price_ticker_observed_at",
            )
        ]
        indexes = [
            models.Index(fields=["ticker", "-observed_at"]),
            models.Index(fields=["observed_at"]),
        ]
```

`ForeignKey` is the one-to-many relationship. `on_delete=models.CASCADE` mirrors the SQL. `related_name="prices"` gives you the reverse accessor: `ticker.prices.all()` returns that ticker's snapshots.

`__str__` is not cosmetic. It is what Django admin, shell output and error messages show. A useful `__str__` turns `PriceSnapshot object (42)` into `AAPL @ 232.1800 on 2026-12-03 16:00`.

`Meta.ordering = ["-observed_at"]` means every unsuffixed query returns newest first. That is convenient, but it is not free: ordering a large table without an index is expensive. The composite index covers it.

## 3.5 Migrations

Create and apply migrations:

```bash
python manage.py makemigrations stocks
python manage.py migrate
```

`makemigrations` reads the models, compares them with the migration history, and writes a Python file such as `stocks/migrations/0001_initial.py`. `migrate` applies the pending files to the database and records them in `django_migrations`.

Read `0001_initial.py`. You will see `CreateModel`, `AddField` and `AddConstraint` operations. The migration is code: it belongs in version control, it can be reviewed, and it must never be edited after it has been applied to a shared database. To change a schema later, create a new migration.

Useful commands:

```bash
python manage.py showmigrations stocks
python manage.py sqlmigrate stocks 0001
python manage.py makemigrations --check --dry-run
```

`sqlmigrate` prints the SQL that a migration will run. This is the bridge between the ORM and the DDL. If you are ever unsure what Django is about to do to your database, read this output before running `migrate`.

## 3.6 CRUD with the ORM

The four operations you already know in SQL have direct ORM equivalents.

**Create:**

```python
from stocks.models import Ticker, PriceSnapshot
from decimal import Decimal
from django.utils import timezone

apple = Ticker.objects.create(symbol="AAPL", name="Apple Inc.")
PriceSnapshot.objects.create(
    ticker=apple,
    price=Decimal("232.1800"),
    observed_at=timezone.now(),
    source="manual",
)
```

**Read:**

```python
Ticker.objects.all()
Ticker.objects.get(symbol="AAPL")
Ticker.objects.filter(name__icontains="apple")
apple.prices.order_by("-observed_at")[:30]
PriceSnapshot.objects.filter(observed_at__date=timezone.localdate())
```

**Update:**

```python
apple.name = "Apple Inc. (NASDAQ: AAPL)"
apple.save(update_fields=["name"])

PriceSnapshot.objects.filter(ticker=apple, source="manual").update(source="verified")
```

**Delete:**

```python
PriceSnapshot.objects.filter(observed_at__lt=cutoff).delete()
apple.delete()  # cascades to its snapshots
```

The ORM is lazy: `Ticker.objects.all()` builds a `QuerySet` but does not hit the database until you iterate, slice or serialise it. This is why you can chain filters cheaply. It is also why a template that loops over a queryset executes the query while the page is rendering.

Use `update_or_create` for idempotent writes:

```python
snapshot, created = PriceSnapshot.objects.update_or_create(
    ticker=ticker,
    observed_at=quote["observed_at"],
    defaults={"price": quote["price"], "source": quote["source"]},
)
```

`created` is `True` on insert and `False` on update. That boolean is useful for logging and for counting how many new rows a command actually added.

## 3.7 Challenge 1: fetch and store a list of quotes

The command lives at `stocks/management/commands/fetch_prices.py`. Django discovers any module in a `management/commands/` package and exposes it through `manage.py`. The file must define a `Command` class that inherits `BaseCommand`.

Add arguments:

```python
def add_arguments(self, parser):
    parser.add_argument("symbols", nargs="*", help="Ticker symbols, e.g. AAPL MSFT")
    parser.add_argument("--tickers", dest="ticker_option",
                        help="Comma-separated additional symbols.")
```

The handler collects, normalises and de-duplicates the symbols while preserving order:

```python
requested = list(options["symbols"])
if options["ticker_option"]:
    requested.extend(part.strip() for part in options["ticker_option"].split(",") if part.strip())
symbols = list(dict.fromkeys(s.upper() for s in requested if s.strip()))
if not symbols:
    raise CommandError("Provide at least one ticker.")
```

For each symbol:

```python
quote = fetch_quote(symbol)  # Yahoo, or labelled demo fallback
with transaction.atomic():
    ticker, _ = Ticker.objects.update_or_create(
        symbol=quote["symbol"],
        defaults={"name": quote.get("name") or symbol},
    )
    snapshot, created = PriceSnapshot.objects.update_or_create(
        ticker=ticker,
        observed_at=quote["observed_at"],
        defaults={"price": quote["price"], "source": quote["source"]},
    )
```

The `transaction.atomic()` block matters. If creating the ticker succeeds but creating the snapshot fails, the whole block rolls back. You never get a ticker with no price because of a partial write.

Run it:

```bash
python manage.py fetch_prices AAPL MSFT TSLA
python manage.py fetch_prices --tickers AAPL,MSFT,GOOGL
```

Then inspect the rows:

```bash
python manage.py shell
```

```python
from stocks.models import Ticker, PriceSnapshot
Ticker.objects.all()
PriceSnapshot.objects.count()
PriceSnapshot.objects.first()
```

The finance adapter in `stocks/services/finance.py` is the same pattern as Section 2: a live Yahoo request with a short timeout, a strict symbol regex, a deterministic demo fallback, and `source` values (`yahoo` or `demo`) that make the provenance visible. The command prints `DEMO` when the fallback is used.

`seed_demo_data` creates five familiar tickers and 30 business days of deterministic history:

```bash
python manage.py seed_demo_data
python manage.py seed_demo_data --days 90
```

The history is synthetic and clearly labelled. It exists so the charts and pages have something to show on a plane, in a classroom or behind a corporate proxy.

## 3.8 Challenge 2: a historical price page

The home page lists tickers in a drop-down and shows the latest stored price. The detail page is a normal Django view:

```python
def ticker_detail(request, symbol):
    ticker = get_object_or_404(Ticker, symbol__iexact=symbol.strip())
    try:
        limit = int(request.GET.get("limit", 30))
    except (TypeError, ValueError):
        limit = 30
    limit = max(1, min(limit, 200))
    prices = ticker.prices.all()[:limit]
    return render(request, "stocks/detail.html", {
        "ticker": ticker, "prices": prices, "limit": limit,
    })
```

`get_object_or_404` turns an unknown symbol into a proper 404 instead of a `DoesNotExist` traceback. `symbol__iexact` makes `aapl` and `AAPL` the same company. Clamping `limit` protects the server from `?limit=99999999`; never pass a user-supplied integer straight into a database query without a bound.

The home view annotates each ticker with its latest price using a correlated subquery:

```python
latest = PriceSnapshot.objects.filter(ticker=OuterRef("pk")).order_by("-observed_at")
tickers = Ticker.objects.annotate(
    latest_price=Subquery(latest.values("price")[:1]),
    latest_observed_at=Subquery(latest.values("observed_at")[:1]),
)
```

`OuterRef("pk")` refers to the ticker in the outer query. The subquery is evaluated per ticker, but the database optimiser handles it in one statement. The alternative — a Python loop calling `ticker.prices.first()` for every row — is the classic **N+1 query problem**. With five tickers it is invisible; with five hundred it is a performance incident.

The drop-down is a GET form:

```django
<form method="get" action="{% url 'stocks:home' %}">
  <label for="symbol">Choose a ticker</label>
  <select id="symbol" name="symbol" onchange="this.form.submit()">
    {% for ticker in tickers %}
      <option value="{{ ticker.symbol }}">{{ ticker.symbol }} — {{ ticker.name }}</option>
    {% endfor %}
  </select>
  <noscript><button type="submit">Show</button></noscript>
</form>
```

The view redirects `/?symbol=AAPL` to `/stocks/AAPL/`, which keeps the page canonical and bookmarkable. The drop-down works without JavaScript because of the `<noscript>` button; the `onchange` is an enhancement, not a requirement.

The table uses the `date` and `floatformat` filters:

```django
{{ snapshot.observed_at|date:"Y-m-d H:i" }}
{{ snapshot.price|floatformat:2 }}
```

Django stores UTC. The template formats it for display. If you add users in different timezones, activate their timezone with `timezone.activate()` and let the `date` filter handle the conversion.

## 3.9 The same data through the API

The `api` app exposes read-only endpoints:

```text
GET /api/tickers/
GET /api/prices/<symbol>/?limit=30
GET /api/quote/<symbol>/
GET /api/schema/
GET /api/docs/
```

The history endpoint uses a DRF serializer and a bounded query:

```python
@api_view(["GET"])
def price_history(request, symbol):
    ticker = get_object_or_404(Ticker, symbol__iexact=symbol.strip())
    limit = parse_limit(request.query_params.get("limit", "30"))
    snapshots = ticker.prices.all()[:limit]
    return Response(PriceSnapshotSerializer(snapshots, many=True).data)
```

The API and the HTML page read the same rows through the same ORM. The page adds HTML and CSS; the API adds JSON. This is the practical benefit of separating data access from presentation: there is one source of truth for "AAPL's history".

![Figure 8 — Every quote flows through one adapter into PostgreSQL, then out to the site and the API.](images/fig06_pipeline.png)

*Figure 8 — Every quote flows through one adapter into PostgreSQL, then out to the site and the API.*

## 3.10 Idempotency, time and money

Three details will save you from painful bugs later.

**Use timezone-aware datetimes.** `datetime.now()` without a timezone is ambiguous. Use `django.utils.timezone.now()` or `datetime(..., tzinfo=timezone.utc)`. A price observed at 16:00 in New York is not the same instant as 16:00 in London. Store the instant, format the local time at the edge.

**Use Decimal for prices.** Parse strings into `Decimal`, not `float`. `Decimal("0.1") + Decimal("0.2")` is exactly `0.3`; the float version is not. Database `numeric` and Django `DecimalField` preserve the scale you declare.

**Make every ingestion job idempotent.** A scheduler will retry. A deploy will restart the job. A human will run it twice. The unique constraint plus `update_or_create` turns "oops, duplicate" into "updated the same observation". Design for the second run from the beginning.

A useful diagnostic query in PostgreSQL:

```sql
SELECT t.symbol, count(*) AS snapshots, max(p.observed_at) AS latest
FROM stocks_pricesnapshot p
JOIN stocks_ticker t ON t.id = p.ticker_id
GROUP BY t.symbol
ORDER BY t.symbol;
```

Run it with `psql` to prove the ORM and the database agree. Reading the raw SQL every so often keeps you honest.

## 3.11 Tests and checkpoint

Run:

```bash
cd sourcecode/section_3/working_solution
USE_SQLITE=1 python manage.py check
USE_SQLITE=1 python manage.py test
```

The tests cover the unique constraint, command idempotency, the history page, the drop-down, API limits and the demo fallback. Manual checks:

1. Start PostgreSQL and run `python manage.py migrate`.
2. Run `python manage.py seed_demo_data`. Open `/` and confirm five tickers.
3. Select AAPL and confirm the history table is newest first.
4. Run `python manage.py fetch_prices AAPL` twice. Confirm the snapshot count does not explode.
5. Query the same data with `curl http://127.0.0.1:8000/api/prices/AAPL/?limit=5`.
6. Open `/api/docs/` and inspect the history operation.
7. Run `python manage.py sqlmigrate stocks 0001` and compare it with `db/schema.sql`.

> **If you get stuck.** Compare `stocks/models.py`, the migration, `db/schema.sql`, `stocks/services/finance.py`, the two management commands and `stocks/views.py` with the working solution. The skeleton has the project and models started but leaves the query, command and page logic as TODOs.

## 3.12 Troubleshooting and extensions

**`connection refused` on port 5432** — PostgreSQL is not running, or the port is different. `docker compose ps` and `pg_isready -h localhost -p 5432` tell you which.

**`password authentication failed`** — the `.env` values and the database user disagree. Test directly with `psql "postgresql://stocks:stocks@localhost:5432/stocks"`.

**`no such table`** — you ran the server without `migrate`, or pointed at a different database. Check `DATABASES` and `showmigrations`.

**Duplicate rows** — the unique constraint is missing, or the observation timestamp includes microseconds so "the same minute" is not actually the same value. Normalise timestamps before the upsert.

**Sorting is slow** — confirm the composite index exists with `\d stocks_pricesnapshot` in `psql`, and inspect the query plan with `EXPLAIN ANALYZE`.

**Extend it.** Add a `Market` model and relate it to `Ticker`. Add a `Currency` field and a conversion table. Implement retention: delete snapshots older than one year. Add pagination to the API. Add a bulk import command that reads a CSV and wraps it in a transaction. Add an `ingested_at` audit column and an ingestion log table.
