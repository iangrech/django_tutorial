"""Create five familiar tickers with deterministic, realistic demo history."""

from django.core.management.base import BaseCommand
from django.db import transaction

from stocks.models import PriceSnapshot, Ticker
from stocks.services.finance import DEMO_TICKERS, generate_demo_history


class Command(BaseCommand):
    help = "Seed AAPL, MSFT, GOOGL, AMZN, and TSLA with 30 days of demo prices."

    def add_arguments(self, parser):
        parser.add_argument(
            "--days",
            type=int,
            default=30,
            help="Number of business days of history to generate (default: 30).",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        days = max(1, min(options["days"], 365))
        ticker_count = 0
        price_count = 0

        for symbol, (name, _base_price) in DEMO_TICKERS.items():
            ticker, _created = Ticker.objects.update_or_create(
                symbol=symbol,
                defaults={"name": name},
            )
            ticker_count += 1
            for row in generate_demo_history(symbol, days=days):
                _snapshot, created = PriceSnapshot.objects.update_or_create(
                    ticker=ticker,
                    observed_at=row["observed_at"],
                    defaults={"price": row["price"], "source": row["source"]},
                )
                if created:
                    price_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Seeded {ticker_count} tickers and added {price_count} new demo prices "
                f"({days} business days each)."
            )
        )
