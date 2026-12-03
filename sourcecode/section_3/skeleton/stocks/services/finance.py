"""Skeleton finance service.

TODO:
- Implement ``fetch_quote`` using requests against the Yahoo chart endpoint,
  with a short timeout and an explicit User-Agent.
- Fall back to deterministic demo data labelled ``source="demo"``.
- Implement ``generate_demo_history`` for the seed command.

The demo ticker table is provided so the API and commands have a shared shape.
"""

from decimal import Decimal

DEMO_TICKERS = {
    "AAPL": ("Apple Inc.", Decimal("195.00")),
    "MSFT": ("Microsoft Corporation", Decimal("420.00")),
    "GOOGL": ("Alphabet Inc.", Decimal("175.00")),
    "AMZN": ("Amazon.com, Inc.", Decimal("185.00")),
    "TSLA": ("Tesla, Inc.", Decimal("245.00")),
}


class FinanceError(Exception):
    """Raised when a quote cannot be obtained."""


def fetch_quote(symbol: str) -> dict:
    # TODO: return symbol, name, price, currency, observed_at, source, is_demo.
    raise NotImplementedError("Implement fetch_quote in stocks/services/finance.py")


def generate_demo_history(symbol: str, days: int = 30) -> list[dict]:
    # TODO: return rows of {price, observed_at, source}.
    raise NotImplementedError("Implement generate_demo_history")
