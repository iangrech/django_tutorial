"""Fetch a latest quote per ticker from Stooq's public CSV endpoint.

This command touches the network, so it is never called from the automated
tests. Failures for individual symbols are reported and skipped; the command
exits non-zero only when every symbol failed.

Usage:
    python manage.py fetch_prices
    python manage.py fetch_prices --symbols AAPL,MSFT
"""
import csv
import io
from decimal import Decimal, InvalidOperation

import requests
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from stocks.models import PriceSnapshot, Ticker

STOOQ_URL = "https://stooq.com/q/l/"


class Command(BaseCommand):
    help = "Fetch the latest daily close for each ticker from Stooq."

    def add_arguments(self, parser):
        parser.add_argument(
            "--symbols",
            help="Comma-separated symbols (default: every ticker in the database).",
        )
        parser.add_argument(
            "--timeout",
            type=float,
            default=10.0,
            help="HTTP timeout in seconds (default: 10).",
        )

    def handle(self, *args, **options):
        if options["symbols"]:
            symbols = [s.strip().upper() for s in options["symbols"].split(",") if s.strip()]
            tickers = list(Ticker.objects.filter(symbol__in=symbols))
        else:
            tickers = list(Ticker.objects.all())

        if not tickers:
            raise CommandError("No tickers found. Run seed_demo_data first.")

        saved = 0
        for ticker in tickers:
            try:
                price = self._fetch_one(ticker.symbol, options["timeout"])
            except (requests.RequestException, ValueError, InvalidOperation) as exc:
                self.stderr.write(f"{ticker.symbol}: {exc}")
                continue

            observed_at = timezone.now().replace(minute=0, second=0, microsecond=0)
            PriceSnapshot.objects.update_or_create(
                ticker=ticker,
                observed_at=observed_at,
                source="stooq",
                defaults={"price": price},
            )
            saved += 1
            self.stdout.write(f"{ticker.symbol}: {price}")

        if saved == 0:
            raise CommandError("Could not fetch a price for any ticker.")
        self.stdout.write(self.style.SUCCESS(f"Saved {saved} snapshot(s)."))

    def _fetch_one(self, symbol: str, timeout: float) -> Decimal:
        """Return the latest close from Stooq for one symbol."""
        response = requests.get(
            STOOQ_URL,
            params={
                "s": f"{symbol.lower()}.us",
                "f": "sd2t2ohlcv",
                "h": "",
                "e": "csv",
            },
            timeout=timeout,
            headers={"User-Agent": "DjangoFinSim-tutorial/1.0"},
        )
        response.raise_for_status()

        rows = list(csv.DictReader(io.StringIO(response.text)))
        if not rows:
            raise ValueError("empty response")
        row = rows[0]
        if not row.get("Close") or row["Close"] == "N/D":
            raise ValueError("no close price in response")
        return Decimal(row["Close"]).quantize(Decimal("0.01"))
