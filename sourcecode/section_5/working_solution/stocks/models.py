"""Models for the locale-aware stock dashboard."""
from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _


class Ticker(models.Model):
    """A company whose price is shown in the dashboard."""

    symbol = models.CharField(max_length=12, unique=True)
    name = models.CharField(max_length=120)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["symbol"]

    def __str__(self) -> str:
        return f"{self.symbol} — {self.name}"


class PriceSnapshot(models.Model):
    """A price in the canonical USD base currency."""

    ticker = models.ForeignKey(Ticker, on_delete=models.CASCADE, related_name="prices")
    price_usd = models.DecimalField(max_digits=12, decimal_places=4)
    observed_at = models.DateTimeField()
    source = models.CharField(max_length=40, default="demo")

    class Meta:
        ordering = ["-observed_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["ticker", "observed_at"],
                name="uniq_locale_price_ticker_observed",
            )
        ]
        indexes = [models.Index(fields=["ticker", "-observed_at"])]

    def __str__(self) -> str:
        return f"{self.ticker.symbol} @ {self.price_usd} USD"


class Region(models.TextChoices):
    """Regions supported by the demo. Currency is derived from the region."""

    US = "US", _("United States")
    EU = "EU", _("European Union")
    UK = "UK", _("United Kingdom")


class LocalePreference(models.Model):
    """A user's region and time-zone choices.

    Language is handled by Django's locale middleware and the /en/ or /it/ URL
    prefix. Region drives the display currency; time_zone drives local times.
    """

    TIMEZONE_CHOICES = [
        ("Europe/Malta", _("Malta")),
        ("Europe/Rome", _("Rome")),
        ("Europe/London", _("London")),
        ("America/New_York", _("New York")),
        ("UTC", _("UTC")),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="locale_preference"
    )
    region = models.CharField(max_length=2, choices=Region.choices, default=Region.EU)
    time_zone = models.CharField(
        max_length=48, choices=TIMEZONE_CHOICES, default="Europe/Malta"
    )
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return f"{self.user} · {self.region} · {self.time_zone}"
