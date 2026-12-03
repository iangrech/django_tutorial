"""Skeleton models for the stocks app.

TODO (Section 3):
1. Add ``Meta.ordering`` to Ticker (symbol) and PriceSnapshot (newest first).
2. Add a unique constraint on (ticker, observed_at).
3. Add an index for ``(ticker, -observed_at)`` to make history queries fast.
4. Register both models in admin.py.
"""

from django.db import models


class Ticker(models.Model):
    symbol = models.CharField(max_length=16, unique=True)
    name = models.CharField(max_length=128)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"{self.symbol} — {self.name}"


class PriceSnapshot(models.Model):
    ticker = models.ForeignKey(Ticker, on_delete=models.CASCADE, related_name="prices")
    price = models.DecimalField(max_digits=12, decimal_places=4)
    observed_at = models.DateTimeField()
    source = models.CharField(max_length=64, default="demo")

    # TODO: add Meta.ordering, a UniqueConstraint, and a history index.
    def __str__(self) -> str:
        return f"{self.ticker.symbol} @ {self.price}"
