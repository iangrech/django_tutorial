"""Create demo users, tickers and deterministic USD price snapshots."""
from datetime import datetime, time, timedelta
from decimal import Decimal
from zoneinfo import ZoneInfo

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from stocks.models import LocalePreference, PriceSnapshot, Region, Ticker

SEED = {
    "AAPL": ("Apple Inc.", Decimal("190.00")),
    "MSFT": ("Microsoft Corporation", Decimal("420.00")),
    "GOOGL": ("Alphabet Inc.", Decimal("150.00")),
    "AMZN": ("Amazon.com, Inc.", Decimal("180.00")),
    "TSLA": ("Tesla, Inc.", Decimal("240.00")),
}


class Command(BaseCommand):
    help = "Seed five tickers, 30 days of prices and a demo user."

    def add_arguments(self, parser):
        parser.add_argument("--days", type=int, default=30)
        parser.add_argument("--with-demo-user", action="store_true")

    def handle(self, *args, **options):
        days = max(1, min(options["days"], 365))
        today = timezone.localdate()
        count = 0
        for symbol, (name, base) in SEED.items():
            ticker, _ = Ticker.objects.update_or_create(symbol=symbol, defaults={"name": name})
            for offset in range(days):
                day = today - timedelta(days=offset)
                observed = datetime.combine(day, time(16, 0), tzinfo=ZoneInfo("UTC"))
                # Deterministic wiggle, no random dependency at test time.
                factor = Decimal(str(1 + ((offset * 7) % 13 - 6) / 100))
                PriceSnapshot.objects.update_or_create(
                    ticker=ticker,
                    observed_at=observed,
                    defaults={"price_usd": (base * factor).quantize(Decimal("0.01")), "source": "demo"},
                )
                count += 1

        if options["with_demo_user"]:
            User = get_user_model()
            user, created = User.objects.get_or_create(
                username="demo", defaults={"email": "demo@example.com"}
            )
            if created:
                user.set_password("demo-password-123")
                user.save(update_fields=["password"])
            LocalePreference.objects.get_or_create(
                user=user, defaults={"region": Region.EU, "time_zone": "Europe/Malta"}
            )
            self.stdout.write(self.style.WARNING("Demo user: demo / demo-password-123"))

        self.stdout.write(self.style.SUCCESS(f"Seeded {len(SEED)} tickers and {count} snapshots."))
