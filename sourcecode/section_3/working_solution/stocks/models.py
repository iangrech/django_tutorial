"""Database models for the stock tracker."""

from django.db import models


class Ticker(models.Model):
    """A publicly traded company or fund tracked by the site."""

    symbol = models.CharField(max_length=16, unique=True)
    name = models.CharField(max_length=128)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["symbol"]

    def __str__(self) -> str:
        return f"{self.symbol} — {self.name}"


class PriceSnapshot(models.Model):
    """One observed price for a ticker at a specific instant."""

    ticker = models.ForeignKey(Ticker, on_delete=models.CASCADE, related_name="prices")
    price = models.DecimalField(max_digits=12, decimal_places=4)
    observed_at = models.DateTimeField()
    source = models.CharField(max_length=64, default="demo")

    class Meta:
        ordering = ["-observed_at"]
        constraints = [
            # Fetching the same quote twice must update rather than duplicate it.
            models.UniqueConstraint(
                fields=["ticker", "observed_at"],
                name="uniq_price_ticker_observed_at",
            )
        ]
        indexes = [
            models.Index(fields=["ticker", "-observed_at"], name="stocks_prices_ticker_obs_idx"),
            models.Index(fields=["observed_at"], name="stocks_prices_observed_idx"),
        ]

    def __str__(self) -> str:
        return f"{self.ticker.symbol} @ {self.price} on {self.observed_at:%Y-%m-%d %H:%M}"
