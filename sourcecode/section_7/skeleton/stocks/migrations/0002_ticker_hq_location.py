"""Section 7 scaffold: add headquarters fields to Ticker.

TODO: optionally add a ``RunPython`` data migration that backfills the five
demo companies (AAPL, MSFT, GOOGL, AMZN, TSLA) with their real HQ addresses
and coordinates. The ``seed_demo_data`` command is the usual way to do this
for a fresh development database.
"""
from django.db import migrations, models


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
    ]
