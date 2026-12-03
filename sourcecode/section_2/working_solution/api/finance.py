"""Yahoo Finance quote lookup with a deterministic, clearly-labelled fallback.

The public Yahoo chart endpoint is convenient for a tutorial but it is not an
API with an uptime promise.  Network failures, timeouts, rate limits and odd
payloads therefore degrade to local demo data instead of breaking the page.
"""
import hashlib
import logging
from datetime import datetime, timezone

import requests

logger = logging.getLogger(__name__)

YAHOO_CHART_URL = "https://query1.finance.yahoo.com/v8/finance/chart/{ticker}"
REQUEST_TIMEOUT_SECONDS = 4
USER_AGENT = (
    "djangofinsim-tutorial/1.0 (educational Django project; "
    "contact: learner@example.invalid)"
)
DEMO_AS_OF = "2024-01-02T21:00:00Z"
DEMO_SOURCE = "Demo data (Yahoo Finance unavailable)"

# A few familiar reference prices make the fallback easy to recognise during
# a demo.  Other tickers get a stable, ticker-derived price.
DEMO_PRICES = {
    "AAPL": 185.64,
    "AMZN": 151.94,
    "GOOGL": 142.38,
    "MSFT": 371.19,
    "TSLA": 242.80,
}


def _as_utc_iso(timestamp):
    """Convert a Yahoo Unix timestamp to a stable UTC ISO-8601 string."""
    return (
        datetime.fromtimestamp(timestamp, tz=timezone.utc)
        .isoformat()
        .replace("+00:00", "Z")
    )


def demo_quote(ticker):
    """Return deterministic demo data for a ticker.

    The fixed ``as_of`` timestamp and stable ticker-derived price mean tests and
    screenshots do not change every time the network is unavailable.
    """
    ticker = ticker.upper()
    if ticker in DEMO_PRICES:
        price = DEMO_PRICES[ticker]
    else:
        digest = hashlib.sha256(ticker.encode("utf-8")).hexdigest()
        # 15.00 through 864.99, stable across processes and hosts.
        price = round(15 + (int(digest[:10], 16) % 85000) / 100, 2)
    return {
        "ticker": ticker,
        "price": price,
        "currency": "USD",
        "as_of": DEMO_AS_OF,
        "source": DEMO_SOURCE,
    }


def fetch_live_quote(ticker):
    """Fetch one quote from Yahoo's chart API or raise an exception.

    Kept separate from ``get_quote`` so tests can exercise both the live parsing
    path and the fallback path explicitly.
    """
    ticker = ticker.upper()
    url = YAHOO_CHART_URL.format(ticker=ticker)
    response = requests.get(
        url,
        params={"interval": "1d", "range": "1d"},
        headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
        timeout=REQUEST_TIMEOUT_SECONDS,
    )
    response.raise_for_status()
    payload = response.json()

    chart = payload.get("chart") or {}
    if chart.get("error"):
        raise ValueError(f"Yahoo Finance returned an error for {ticker}.")

    results = chart.get("result") or []
    if not results:
        raise ValueError(f"Yahoo Finance returned no result for {ticker}.")
    result = results[0]
    meta = result.get("meta") or {}

    price = meta.get("regularMarketPrice")
    if price is None:
        # Sometimes the meta block omits the price; fall back to the final
        # non-null close from the one-day chart.
        quote_blocks = (result.get("indicators") or {}).get("quote") or []
        closes = quote_blocks[0].get("close") if quote_blocks else None
        valid_closes = [
            value
            for value in (closes or [])
            if isinstance(value, (int, float)) and not isinstance(value, bool)
        ]
        if valid_closes:
            price = valid_closes[-1]
    if price is None:
        raise ValueError(f"No usable price in the Yahoo Finance response for {ticker}.")

    timestamp = meta.get("regularMarketTime")
    if isinstance(timestamp, (int, float)):
        as_of = _as_utc_iso(timestamp)
    else:
        as_of = (
            datetime.now(tz=timezone.utc)
            .isoformat(timespec="seconds")
            .replace("+00:00", "Z")
        )

    return {
        "ticker": ticker,
        "price": float(price),
        "currency": meta.get("currency") or "USD",
        "as_of": as_of,
        "source": "Yahoo Finance",
    }


def get_quote(ticker):
    """Return a live quote, or deterministic demo data when that is impossible.

    Every returned dictionary has the same five keys, so callers never need to
    branch on whether the network was available.  Read ``source`` to tell the
    visitor which kind of data they are looking at.
    """
    ticker = ticker.upper()
    try:
        return fetch_live_quote(ticker)
    except (requests.RequestException, ValueError, KeyError, TypeError, IndexError):
        # This is expected in offline classrooms, so it is a warning rather
        # than an error.  The returned source deliberately says "Demo data".
        logger.warning(
            "Yahoo Finance unavailable for %s; using deterministic demo data.",
            ticker,
        )
        return demo_quote(ticker)
