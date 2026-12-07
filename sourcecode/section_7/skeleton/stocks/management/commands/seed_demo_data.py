from django.core.management.base import BaseCommand
from django.db import transaction

from stocks.models import Ticker
from stocks.services.finance import demo_price_series, save_price_points


DEMO_TICKERS = [
    ("AAPL", "Apple Inc."),
    ("MSFT", "Microsoft Corporation"),
    ("GOOGL", "Alphabet Inc."),
    ("NVDA", "NVIDIA Corporation"),
    ("TSLA", "Tesla, Inc."),
]


class Command(BaseCommand):
    help = "Create demo tickers and deterministic price history (no network required)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--days",
            type=int,
            default=365,
            help="How many days of daily demo history to generate (default: 365).",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        days = max(options["days"], 7)
        total_points = 0

        for symbol, name in DEMO_TICKERS:
            ticker, _ = Ticker.objects.update_or_create(
                symbol=symbol, defaults={"name": name}
            )
            points = demo_price_series(symbol, days=days)
            save_price_points(ticker, points)
            total_points += len(points)
            self.stdout.write(
                f"Seeded {symbol}: {len(points)} price points (demo source)"
            )

        self.stdout.write(
            self.style.SUCCESS(
                f"Demo data ready: {len(DEMO_TICKERS)} tickers, "
                f"{total_points} generated points."
            )
        )
