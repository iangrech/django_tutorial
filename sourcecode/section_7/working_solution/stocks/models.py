from django.conf import settings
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


class PriceAlert(models.Model):
    """A user's request to be emailed when a ticker crosses a threshold."""

    DIRECTION_ABOVE = "above"
    DIRECTION_BELOW = "below"
    DIRECTION_CHOICES = [
        (DIRECTION_ABOVE, "Goes above"),
        (DIRECTION_BELOW, "Goes below"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="price_alerts",
    )
    ticker = models.ForeignKey(
        Ticker, on_delete=models.CASCADE, related_name="alerts"
    )
    threshold = models.DecimalField(max_digits=12, decimal_places=4)
    direction = models.CharField(
        max_length=5, choices=DIRECTION_CHOICES, default=DIRECTION_ABOVE
    )
    active = models.BooleanField(default=True)
    last_triggered_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["user", "active"])]

    def __str__(self) -> str:
        return (
            f"{self.ticker.symbol} {self.get_direction_display().lower()} "
            f"${self.threshold} for {self.user}"
        )

    @property
    def direction_label(self) -> str:
        return self.get_direction_display().lower()

    def is_crossed_by(self, price) -> bool:
        """Return True when ``price`` satisfies this alert's direction."""

        if self.direction == self.DIRECTION_ABOVE:
            return price >= self.threshold
        return price <= self.threshold
