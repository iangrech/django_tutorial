"""Create a realistic local demo dataset.

Usage:
    python manage.py seed_demo_data
    python manage.py seed_demo_data --days 45 --with-demo-user
"""
import datetime
import random
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from stocks.models import PriceSnapshot, Ticker

# Headquarters addresses and coordinates used by the Section 8 map. Apple Park
# is in Cupertino, Microsoft in Redmond, Google in Mountain View, Amazon in
# Seattle and Tesla at Giga Texas near Austin.
TICKERS = [
    {
        "symbol": "AAPL",
        "name": "Apple Inc.",
        "hq_name": "Apple Park",
        "hq_address": "One Apple Park Way, Cupertino, CA 95014, USA",
        "latitude": Decimal("37.334900"),
        "longitude": Decimal("-122.009000"),
        "base_price": Decimal("190.00"),
    },
    {
        "symbol": "MSFT",
        "name": "Microsoft Corporation",
        "hq_name": "Microsoft Redmond Campus",
        "hq_address": "One Microsoft Way, Redmond, WA 98052, USA",
        "latitude": Decimal("47.639600"),
        "longitude": Decimal("-122.128400"),
        "base_price": Decimal("420.00"),
    },
    {
        "symbol": "GOOGL",
        "name": "Alphabet Inc.",
        "hq_name": "Googleplex",
        "hq_address": "1600 Amphitheatre Parkway, Mountain View, CA 94043, USA",
        "latitude": Decimal("37.422000"),
        "longitude": Decimal("-122.084100"),
        "base_price": Decimal("150.00"),
    },
    {
        "symbol": "AMZN",
        "name": "Amazon.com, Inc.",
        "hq_name": "Amazon Headquarters",
        "hq_address": "410 Terry Avenue North, Seattle, WA 98109, USA",
        "latitude": Decimal("47.622500"),
        "longitude": Decimal("-122.336200"),
        "base_price": Decimal("180.00"),
    },
    {
        "symbol": "TSLA",
        "name": "Tesla, Inc.",
        "hq_name": "Tesla Giga Texas",
        "hq_address": "1 Tesla Road, Austin, TX 78725, USA",
        "latitude": Decimal("30.223400"),
        "longitude": Decimal("-97.617300"),
        "base_price": Decimal("240.00"),
    },
]


class Command(BaseCommand):
    help = "Seed five tickers, headquarters locations and deterministic demo prices."

    def add_arguments(self, parser):
        parser.add_argument(
            "--days",
            type=int,
            default=30,
            help="Number of daily price snapshots per ticker (default: 30).",
        )
        parser.add_argument(
            "--with-demo-user",
            action="store_true",
            help="Also create a 'demo' user so you can log in immediately.",
        )

    def handle(self, *args, **options):
        days = max(1, options["days"])
        today = timezone.now().date()

        for item in TICKERS:
            ticker, _ = Ticker.objects.update_or_create(
                symbol=item["symbol"],
                defaults={
                    "name": item["name"],
                    "hq_name": item["hq_name"],
                    "hq_address": item["hq_address"],
                    "latitude": item["latitude"],
                    "longitude": item["longitude"],
                },
            )

            # A seeded RNG keeps the demo prices stable across runs, which
            # makes screenshots and tests predictable and still looks organic.
            for offset in range(days):
                day = today - datetime.timedelta(days=offset)
                observed_at = datetime.datetime.combine(
                    day,
                    datetime.time(16, 0),
                    tzinfo=datetime.timezone.utc,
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
            self._create_demo_user()

        self.stdout.write(
            self.style.SUCCESS(
                f"Seeded {len(TICKERS)} tickers and {len(TICKERS) * days} "
                "price snapshots."
            )
        )

    def _create_demo_user(self):
        User = get_user_model()
        user, created = User.objects.get_or_create(
            username="demo",
            defaults={"email": "demo@example.com"},
        )
        if created:
            user.set_password("demo-password-123")
            user.save(update_fields=["password"])
            self.stdout.write(
                self.style.WARNING(
                    "Created demo user 'demo' with password "
                    "'demo-password-123'. Change or remove it outside demos."
                )
            )
        else:
            self.stdout.write("Demo user already exists; password left unchanged.")
