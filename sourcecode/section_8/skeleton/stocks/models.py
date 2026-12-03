"""Database models for DjangoFinSim.

Section 7 adds the headquarters location fields used to place a Google Maps
pin. Coordinates are stored as Decimal (not float) so they round-trip exactly
and are easy to display.
"""
from decimal import Decimal

from django.db import models


class Ticker(models.Model):
    symbol = models.CharField(max_length=12, unique=True)
    name = models.CharField(max_length=120)

    # Headquarters information shown on the detail page and the map pin.
    hq_name = models.CharField(max_length=160, blank=True)
    hq_address = models.CharField(max_length=255, blank=True)
    latitude = models.DecimalField(
        max_digits=9, decimal_places=6, null=True, blank=True
    )
    longitude = models.DecimalField(
        max_digits=9, decimal_places=6, null=True, blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["symbol"]

    def __str__(self) -> str:
        return f"{self.symbol} - {self.name}"

    def save(self, *args, **kwargs):
        # Store symbols consistently so lookups and API URLs are predictable.
        self.symbol = self.symbol.strip().upper()
        super().save(*args, **kwargs)

    @property
    def has_hq_location(self) -> bool:
        return self.latitude is not None and self.longitude is not None

    @property
    def latest_price(self) -> Decimal | None:
        """Most recent snapshot, or None when no prices have been loaded."""
        snapshot = self.snapshots.first()
        return snapshot.price if snapshot else None


class PriceSnapshot(models.Model):
    ticker = models.ForeignKey(
        Ticker, on_delete=models.CASCADE, related_name="snapshots"
    )
    price = models.DecimalField(max_digits=12, decimal_places=2)
    observed_at = models.DateTimeField()
    source = models.CharField(max_length=32, default="demo")

    class Meta:
        ordering = ["-observed_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["ticker", "observed_at", "source"],
                name="uniq_ticker_observed_source",
            )
        ]
        indexes = [
            models.Index(
                fields=["ticker", "-observed_at"],
                name="stocks_pric_ticker_obs_idx",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.ticker.symbol} @ {self.price} ({self.observed_at:%Y-%m-%d %H:%M})"
