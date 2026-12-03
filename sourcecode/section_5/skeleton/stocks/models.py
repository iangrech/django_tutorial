from django.db import models


class Ticker(models.Model):
    """A company or fund that the tracker follows."""

    symbol = models.CharField(max_length=16, unique=True)
    name = models.CharField(max_length=255)

    class Meta:
        ordering = ["symbol"]

    def __str__(self) -> str:
        return f"{self.symbol} - {self.name}"

    def save(self, *args, **kwargs):
        self.symbol = self.symbol.strip().upper()
        super().save(*args, **kwargs)


class PriceSnapshot(models.Model):
    """One observed price for a ticker at a specific point in time."""

    ticker = models.ForeignKey(
        Ticker, on_delete=models.CASCADE, related_name="prices"
    )
    price = models.DecimalField(max_digits=12, decimal_places=4)
    observed_at = models.DateTimeField()
    source = models.CharField(max_length=32, default="demo")

    class Meta:
        ordering = ["-observed_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["ticker", "observed_at"], name="unique_ticker_observed_at"
            )
        ]
        indexes = [models.Index(fields=["ticker", "-observed_at"])]

    def __str__(self) -> str:
        return f"{self.ticker.symbol} @ {self.price} ({self.observed_at:%Y-%m-%d %H:%M})"
