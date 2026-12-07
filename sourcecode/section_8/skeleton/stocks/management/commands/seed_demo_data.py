"""Section 8 scaffold: seed a small demo dataset.

TODO: fill in realistic headquarters names, addresses, latitudes and
longitudes for all five companies. Suggested sources: the company's public
"contact us" page and OpenStreetMap. Coordinates are decimal degrees with six
decimal places (for example 37.334900, -122.009000 for Apple Park).
"""
import datetime
import random
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from stocks.models import PriceSnapshot, Ticker

TICKERS = [
    {"symbol": "AAPL", "name": "Apple Inc.", "base_price": Decimal("190.00")},
    {"symbol": "MSFT", "name": "Microsoft Corporation", "base_price": Decimal("420.00")},
    {"symbol": "GOOGL", "name": "Alphabet Inc.", "base_price": Decimal("150.00")},
    {"symbol": "AMZN", "name": "Amazon.com, Inc.", "base_price": Decimal("180.00")},
    {"symbol": "TSLA", "name": "Tesla, Inc.", "base_price": Decimal("240.00")},
]


class Command(BaseCommand):
    help = "Seed demo tickers and price snapshots (Section 8 scaffold)."

    def add_arguments(self, parser):
        parser.add_argument("--days", type=int, default=30)
        parser.add_argument("--with-demo-user", action="store_true")

    def handle(self, *args, **options):
        days = max(1, options["days"])
        today = timezone.now().date()

        for item in TICKERS:
            ticker, _ = Ticker.objects.update_or_create(
                symbol=item["symbol"],
                defaults={
                    "name": item["name"],
                    # TODO: add hq_name, hq_address, latitude and longitude.
                },
            )

            for offset in range(days):
                day = today - datetime.timedelta(days=offset)
                observed_at = datetime.datetime.combine(
                    day, datetime.time(16, 0), tzinfo=datetime.timezone.utc
                )
                rng = random.Random(f"{item['symbol']}-{day.isoformat()}")
                change = Decimal(str(rng.uniform(-0.035, 0.035)))
                price = (item["base_price"] * (1 + change)).quantize(Decimal("0.01"))
                PriceSnapshot.objects.update_or_create(
                    ticker=ticker,
                    observed_at=observed_at,
                    source="demo",
                    defaults={"price": price},
                )

        if options["with_demo_user"]:
            User = get_user_model()
            user, created = User.objects.get_or_create(
                username="demo", defaults={"email": "demo@example.com"}
            )
            if created:
                user.set_password("demo-password-123")
                user.save(update_fields=["password"])

        self.stdout.write(
            self.style.SUCCESS(f"Seeded {len(TICKERS)} tickers x {days} days.")
        )
