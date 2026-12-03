"""Section 7: add headquarters fields and backfill the five demo companies."""
from decimal import Decimal

from django.db import migrations, models

# A small data migration keeps already-seeded tickers useful after the schema
# change. New databases get the same values from `seed_demo_data`.
HQ_DATA = {
    "AAPL": (
        "Apple Park",
        "One Apple Park Way, Cupertino, CA 95014, USA",
        Decimal("37.334900"),
        Decimal("-122.009000"),
    ),
    "MSFT": (
        "Microsoft Redmond Campus",
        "One Microsoft Way, Redmond, WA 98052, USA",
        Decimal("47.639600"),
        Decimal("-122.128400"),
    ),
    "GOOGL": (
        "Googleplex",
        "1600 Amphitheatre Parkway, Mountain View, CA 94043, USA",
        Decimal("37.422000"),
        Decimal("-122.084100"),
    ),
    "AMZN": (
        "Amazon Headquarters",
        "410 Terry Avenue North, Seattle, WA 98109, USA",
        Decimal("47.622500"),
        Decimal("-122.336200"),
    ),
    "TSLA": (
        "Tesla Giga Texas",
        "1 Tesla Road, Austin, TX 78725, USA",
        Decimal("30.223400"),
        Decimal("-97.617300"),
    ),
}


def populate_hq(apps, schema_editor):
    Ticker = apps.get_model("stocks", "Ticker")
    for symbol, (hq_name, hq_address, lat, lng) in HQ_DATA.items():
        Ticker.objects.filter(symbol=symbol).update(
            hq_name=hq_name,
            hq_address=hq_address,
            latitude=lat,
            longitude=lng,
        )


def clear_hq(apps, schema_editor):
    # Reverse only clears the fields that this migration introduced.
    Ticker = apps.get_model("stocks", "Ticker")
    Ticker.objects.update(hq_name="", hq_address="", latitude=None, longitude=None)


class Migration(migrations.Migration):
    dependencies = [("stocks", "0001_initial")]

    operations = [
        migrations.AddField(
            model_name="ticker",
            name="hq_name",
            field=models.CharField(blank=True, default="", max_length=160),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name="ticker",
            name="hq_address",
            field=models.CharField(blank=True, default="", max_length=255),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name="ticker",
            name="latitude",
            field=models.DecimalField(
                blank=True, decimal_places=6, max_digits=9, null=True
            ),
        ),
        migrations.AddField(
            model_name="ticker",
            name="longitude",
            field=models.DecimalField(
                blank=True, decimal_places=6, max_digits=9, null=True
            ),
        ),
        migrations.RunPython(populate_hq, clear_hq),
    ]
