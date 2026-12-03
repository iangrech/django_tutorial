"""Finance service stub.

TODO: implement a Yahoo Finance chart lookup with:
- ``requests.get(..., timeout=4)`` (short, teacher-friendly timeout)
- an identifying ``User-Agent`` header
- defensive parsing of the chart JSON
- a deterministic demo fallback for network/API/parsing failures

Every result should contain:
    ticker, price, currency, as_of, source

The fallback's ``source`` must make it obvious that the value is demo data.
Read the challenge README for the exact requirements.
"""
import requests  # noqa: F401 - use this in your implementation

YAHOO_CHART_URL = "https://query1.finance.yahoo.com/v8/finance/chart/{ticker}"


def get_quote(ticker):
    """Return a live or fallback quote dictionary."""
    # TODO: try the network path and fall back deterministically.
    raise NotImplementedError("Implement get_quote.")


def demo_quote(ticker):
    """Return deterministic, clearly-labelled demo data."""
    # TODO: use a stable price and a fixed as_of timestamp.
    raise NotImplementedError("Implement demo_quote.")
