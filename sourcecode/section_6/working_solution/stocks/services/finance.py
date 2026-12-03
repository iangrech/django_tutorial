"""Price fetching and deterministic demo data.

The real data source is the public Yahoo Finance chart endpoint.  Network
access is never required by the tests or by a classroom demo: if the request
fails, the service falls back to reproducible, labelled demo prices.
"""

from datetime import datetime, timedelta, timezone as datetime_timezone
from decimal import Decimal
import hashlib
import math

import requests
from django.utils import timezone

from stocks.models import PriceSnapshot


YAHOO_CHART_URL = "https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
REQUEST_TIMEOUT = 6
USER_AGENT = "django-stock-tracker-tutorial/1.0"

# Yahoo chart ranges mapped to the number of days used by the demo fallback.
RANGE_TO_DAYS = {
    "1d": 1,
    "5d": 5,
    "1mo": 31,
    "3mo": 93,
    "6mo": 186,
    "1y": 366,
    "2y": 732,
}


class FinanceServiceError(Exception):
    """Raised when a remote quote cannot be fetched or parsed."""


def _to_decimal(value) -> Decimal:
    return Decimal(str(round(float(value), 4)))


def fetch_yahoo_chart(symbol: str, range_: str = "1y", interval: str = "1d"):
    """Fetch price points from the Yahoo Finance chart API.

    Returns a list of dictionaries with ``price``, ``observed_at`` and
    ``source`` keys.  Raises :class:`FinanceServiceError` for any network or
    parsing problem so callers can decide whether to use the demo fallback.
    """

    url = YAHOO_CHART_URL.format(symbol=symbol.upper())
    params = {
        "range": range_,
        "interval": interval,
        "includePrePost": "false",
        "events": "div,splits",
    }
    try:
        response = requests.get(
            url,
            params=params,
            headers={"User-Agent": USER_AGENT},
            timeout=REQUEST_TIMEOUT,
        )
        response.raise_for_status()
        payload = response.json()
        result = payload["chart"]["result"][0]
        timestamps = result["timestamp"]
        closes = result["indicators"]["quote"][0]["close"]
    except (requests.RequestException, ValueError, KeyError, IndexError, TypeError) as exc:
        raise FinanceServiceError(f"Yahoo Finance request failed for {symbol}: {exc}") from exc

    points = []
    for timestamp, close in zip(timestamps, closes):
        if timestamp is None or close is None:
            continue
        points.append(
            {
                "price": _to_decimal(close),
                "observed_at": datetime.fromtimestamp(
                    timestamp, tz=datetime_timezone.utc
                ),
                "source": "yahoo",
            }
        )

    if not points:
        raise FinanceServiceError(f"Yahoo Finance returned no prices for {symbol}")
    return points


def _symbol_seed(symbol: str) -> int:
    digest = hashlib.sha256(symbol.upper().encode("utf-8")).hexdigest()
    return int(digest[:8], 16)


def demo_price_at(symbol: str, observed_at: datetime) -> Decimal:
    """Return a stable, plausible price for a symbol at a point in time."""

    seed = _symbol_seed(symbol)
    base = 40 + (seed % 360)
    phase = (seed % 628) / 100.0
    anchor = datetime(2020, 1, 1, tzinfo=datetime_timezone.utc)
    days = (observed_at.astimezone(datetime_timezone.utc) - anchor).total_seconds() / 86400

    # Two smooth waves plus a small deterministic jitter make the demo chart
    # interesting without looking like random noise.
    wave = 0.10 * math.sin(days / 31.0 + phase)
    short_wave = 0.025 * math.sin(days / 4.5 + phase * 2)
    jitter_seed = hashlib.sha256(
        f"{symbol.upper()}:{observed_at:%Y%m%d%H}".encode("utf-8")
    ).hexdigest()
    jitter = (int(jitter_seed[:8], 16) / 0xFFFFFFFF - 0.5) * 0.012
    return _to_decimal(base * (1 + wave + short_wave + jitter))


def demo_price_series(symbol: str, days: int = 365):
    """Build deterministic daily + recent-hourly demo prices.

    The hourly points ensure that the one-day chart is useful even when the
    demo data was seeded just before opening the page.
    """

    now = timezone.now().astimezone(datetime_timezone.utc).replace(microsecond=0)
    days = max(int(days), 2)
    points = []

    # Weekday closing prices going back `days` days.
    for days_ago in range(days, -1, -1):
        observed_at = (now - timedelta(days=days_ago)).replace(
            hour=16, minute=0, second=0
        )
        if observed_at > now or observed_at.weekday() >= 5:
            continue
        points.append(
            {
                "price": demo_price_at(symbol, observed_at),
                "observed_at": observed_at,
                "source": "demo",
            }
        )

    # Recent hourly points for the 1d and 1w views.
    for hours_ago in range(48, -1, -1):
        observed_at = (now - timedelta(hours=hours_ago)).replace(
            minute=15, second=0
        )
        if observed_at > now:
            continue
        points.append(
            {
                "price": demo_price_at(symbol, observed_at),
                "observed_at": observed_at,
                "source": "demo",
            }
        )

    # De-duplicate timestamps while keeping the result chronological.
    unique = {point["observed_at"]: point for point in points}
    return [unique[key] for key in sorted(unique)]


def get_price_history(symbol: str, range_: str = "1y", interval: str = "1d"):
    """Return remote prices, falling back to deterministic demo data."""

    try:
        return fetch_yahoo_chart(symbol, range_=range_, interval=interval)
    except FinanceServiceError:
        days = RANGE_TO_DAYS.get(range_, 365)
        return demo_price_series(symbol, days=min(days, 366))


def get_current_quote(symbol: str) -> dict:
    """Return the latest available quote for an alert check.

    Any provider failure is handled by returning a deterministic demo quote,
    keeping the tutorial runnable offline.  The returned ``source`` field makes
    it clear which path was used.
    """

    try:
        points = fetch_yahoo_chart(symbol, range_="1d", interval="1m")
        return points[-1]
    except FinanceServiceError:
        return demo_price_series(symbol, days=2)[-1]


def save_price_points(ticker, points) -> int:
    """Persist fetched points, ignoring duplicates from overlapping fetches."""

    snapshots = [
        PriceSnapshot(
            ticker=ticker,
            price=point["price"],
            observed_at=point["observed_at"],
            source=point.get("source", "unknown"),
        )
        for point in points
    ]
    PriceSnapshot.objects.bulk_create(snapshots, ignore_conflicts=True)
    return len(snapshots)
