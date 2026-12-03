"""Finance data access with a deterministic, clearly labelled demo fallback.

Real quotes come from Yahoo's public chart endpoint. That endpoint is not a
contract and can rate-limit or disappear, so every network failure falls back
to generated data with ``source="demo"`` instead of breaking the tutorial.
"""

import logging
import random
import re
from datetime import date, datetime, time, timedelta, timezone as dt_timezone
from decimal import Decimal, InvalidOperation

import requests
from django.utils import timezone

logger = logging.getLogger(__name__)

YAHOO_CHART_URL = "https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
REQUEST_TIMEOUT = (3.05, 5.0)  # (connect, read) seconds — deliberately short.
USER_AGENT = "django-stocks-tutorial/1.0 (educational project)"

# Used both for demo data and as friendly names for newly seen symbols.
DEMO_TICKERS = {
    "AAPL": ("Apple Inc.", Decimal("195.00")),
    "MSFT": ("Microsoft Corporation", Decimal("420.00")),
    "GOOGL": ("Alphabet Inc.", Decimal("175.00")),
    "AMZN": ("Amazon.com, Inc.", Decimal("185.00")),
    "TSLA": ("Tesla, Inc.", Decimal("245.00")),
}
_SYMBOL_RE = re.compile(r"^[A-Z0-9.^=-]{1,16}$")


class FinanceError(Exception):
    """Raised when a quote cannot be obtained, even from the demo source."""


def normalize_symbol(symbol: str) -> str:
    cleaned = (symbol or "").strip().upper()
    if not _SYMBOL_RE.fullmatch(cleaned):
        raise FinanceError(f"Invalid ticker symbol: {symbol!r}")
    return cleaned


def _decimal(value) -> Decimal:
    try:
        return Decimal(str(value)).quantize(Decimal("0.0001"))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise FinanceError(f"Could not parse price value: {value!r}") from exc


def _demo_rng(symbol: str) -> random.Random:
    # A string seed is stable across processes, unlike Python's hash().
    return random.Random(f"stocks-demo:{symbol}")


def _demo_base(symbol: str) -> Decimal:
    if symbol in DEMO_TICKERS:
        return DEMO_TICKERS[symbol][1]
    rng = random.Random(f"stocks-base:{symbol}")
    return Decimal(str(round(rng.uniform(25, 500), 2)))


def _demo_name(symbol: str) -> str:
    return DEMO_TICKERS.get(symbol, (f"{symbol} Demo Holdings", None))[0]


def demo_quote(symbol: str) -> dict:
    """Return a stable synthetic quote (only the observation time moves)."""
    symbol = normalize_symbol(symbol)
    rng = _demo_rng(symbol)
    base = _demo_base(symbol)
    change = Decimal(str(round(rng.uniform(-0.025, 0.025), 4)))
    price = _decimal(base * (Decimal("1") + change))
    return {
        "symbol": symbol,
        "name": _demo_name(symbol),
        "price": price,
        "currency": "USD",
        "observed_at": timezone.now().replace(second=0, microsecond=0),
        "source": "demo",
        "is_demo": True,
        "note": "Demo data generated locally; Yahoo Finance was unavailable.",
    }


def _parse_yahoo_quote(symbol: str, payload: dict) -> dict:
    result = payload["chart"]["result"][0]
    meta = result.get("meta", {})
    timestamps = result.get("timestamp") or []
    closes = (
        result.get("indicators", {}).get("quote", [{}])[0].get("close", [])
        or result.get("indicators", {}).get("adjclose", [{}])[0].get("adjclose", [])
    )

    price = meta.get("regularMarketPrice")
    if price is None:
        closes = [value for value in closes if value is not None]
        if not closes:
            raise ValueError("Yahoo response contained no price")
        price = closes[-1]

    observed_timestamp = meta.get("regularMarketTime")
    if observed_timestamp is None and timestamps:
        observed_timestamp = timestamps[-1]
    if observed_timestamp is not None:
        observed_at = datetime.fromtimestamp(int(observed_timestamp), tz=dt_timezone.utc)
    else:
        observed_at = timezone.now().replace(microsecond=0)

    return {
        "symbol": normalize_symbol(meta.get("symbol", symbol)),
        "name": meta.get("shortName") or meta.get("longName") or _demo_name(symbol),
        "price": _decimal(price),
        "currency": meta.get("currency", "USD"),
        "observed_at": observed_at,
        "source": "yahoo",
        "is_demo": False,
    }


def fetch_quote(symbol: str, *, allow_demo: bool = True) -> dict:
    """Fetch a current quote, falling back to deterministic demo data.

    Returns a dict with symbol, name, price (Decimal), currency, observed_at,
    source, and is_demo. GraphQL/REST views can serialize it directly.
    """
    symbol = normalize_symbol(symbol)
    try:
        response = requests.get(
            YAHOO_CHART_URL.format(symbol=symbol),
            params={"range": "1d", "interval": "1m"},
            headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
            timeout=REQUEST_TIMEOUT,
        )
        response.raise_for_status()
        return _parse_yahoo_quote(symbol, response.json())
    except (
        requests.RequestException,
        FinanceError,
        ValueError,
        KeyError,
        IndexError,
        TypeError,
    ) as exc:
        logger.warning("Yahoo quote failed for %s (%s); using demo data.", symbol, exc)
        if not allow_demo:
            raise FinanceError(f"Could not fetch a quote for {symbol}.") from exc
        quote = demo_quote(symbol)
        quote["note"] = "Yahoo Finance unavailable; this is deterministic demo data."
        return quote


def generate_demo_history(symbol: str, days: int = 30) -> list[dict]:
    """Build deterministic business-day history ending today.

    The values are synthetic but shaped like a plausible random walk. They are
    intentionally generated rather than downloaded so seeding is reproducible.
    """
    symbol = normalize_symbol(symbol)
    days = max(1, min(int(days), 365))
    rng = _demo_rng(symbol)
    base = _demo_base(symbol)
    today = timezone.localdate()
    trading_days: list[date] = []
    cursor = today
    while len(trading_days) < days:
        if cursor.weekday() < 5:
            trading_days.append(cursor)
        cursor -= timedelta(days=1)
    trading_days.reverse()

    # A modest drift plus noise; clamp so prices remain positive and sensible.
    price = float(base) * rng.uniform(0.91, 0.98)
    rows: list[dict] = []
    for index, day in enumerate(trading_days):
        drift = 0.0008 * index
        shock = rng.uniform(-0.018, 0.018)
        price = max(1.0, price * (1 + drift / max(len(trading_days), 1) + shock))
        observed_at = datetime.combine(day, time(16, 0), tzinfo=dt_timezone.utc)
        rows.append(
            {
                "price": _decimal(price),
                "observed_at": observed_at,
                "source": "demo",
                "is_demo": True,
            }
        )
    return rows


def _parse_yahoo_history(payload: dict) -> list[dict]:
    result = payload["chart"]["result"][0]
    timestamps = result.get("timestamp") or []
    closes = result.get("indicators", {}).get("quote", [{}])[0].get("close") or []
    rows = []
    for timestamp, close in zip(timestamps, closes):
        if close is None:
            continue
        rows.append(
            {
                "price": _decimal(close),
                "observed_at": datetime.fromtimestamp(int(timestamp), tz=dt_timezone.utc),
                "source": "yahoo",
                "is_demo": False,
            }
        )
    return rows


def fetch_history(symbol: str, *, days: int = 30, allow_demo: bool = True) -> list[dict]:
    """Fetch daily closes from Yahoo, falling back to generated history."""
    symbol = normalize_symbol(symbol)
    yahoo_range = "1mo" if days <= 31 else "3mo" if days <= 92 else "1y"
    try:
        response = requests.get(
            YAHOO_CHART_URL.format(symbol=symbol),
            params={"range": yahoo_range, "interval": "1d"},
            headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
            timeout=REQUEST_TIMEOUT,
        )
        response.raise_for_status()
        rows = _parse_yahoo_history(response.json())[-days:]
        if not rows:
            raise ValueError("Yahoo response contained no history")
        return rows
    except (
        requests.RequestException,
        FinanceError,
        ValueError,
        KeyError,
        IndexError,
        TypeError,
    ) as exc:
        logger.warning("Yahoo history failed for %s (%s); using demo data.", symbol, exc)
        if not allow_demo:
            raise FinanceError(f"Could not fetch history for {symbol}.") from exc
        return generate_demo_history(symbol, days=days)
