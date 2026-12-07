"""Locale-aware money, date and region helpers.

Prices are stored in one canonical currency (USD). The display layer converts
them using an illustrative fixed rate table. In a real product the rates would
come from a provider with a timestamp and a clear source; the tutorial keeps
them deterministic so tests and screenshots are stable.
"""
from contextlib import nullcontext
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
from zoneinfo import ZoneInfo

from django.utils import formats, timezone, translation
from django.utils.translation import gettext_lazy as _

from stocks.models import LocalePreference, Region

REGION_CURRENCY = {
    Region.US: "USD",
    Region.EU: "EUR",
    Region.UK: "GBP",
}

# Illustrative rates: 1 USD = 0.92 EUR = 0.79 GBP. Not market data.
RATES = {
    "USD": Decimal("1.00"),
    "EUR": Decimal("0.92"),
    "GBP": Decimal("0.79"),
}

CURRENCY_SYMBOL = {"USD": "$", "EUR": "€", "GBP": "£"}


def preference_for(user) -> LocalePreference:
    """Return the user's preference, creating the default on first use."""
    preference, _created = LocalePreference.objects.get_or_create(user=user)
    return preference


def currency_for(region: str) -> str:
    return REGION_CURRENCY.get(region, "EUR")


def convert_usd(price_usd: Decimal, currency: str) -> Decimal:
    rate = RATES.get(currency, Decimal("1.00"))
    return (Decimal(price_usd) * rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def format_money(amount: Decimal, currency: str, language: str | None = None) -> str:
    """Format using the active Django locale, then place the currency symbol.

    number_format() uses the locale's decimal and grouping separators. Italian
    therefore renders 1.234,56 while English renders 1,234.56.
    """
    with translation.override(language) if language else nullcontext():
        text = formats.number_format(
            amount, decimal_pos=2, use_l10n=True, force_grouping=True
        )
        active = translation.get_language() or "en"
    symbol = CURRENCY_SYMBOL.get(currency, currency)
    # Italian convention places the symbol after the amount; English before.
    return f"{text} {symbol}" if active.startswith("it") else f"{symbol}{text}"


def display_price(price_usd: Decimal, currency: str, language: str | None = None) -> str:
    return format_money(convert_usd(price_usd, currency), currency, language)


def format_observed_at(value: datetime, zone_name: str, language: str | None = None) -> str:
    """Convert a UTC instant to the user's zone and a locale date format."""
    zone = ZoneInfo(zone_name)
    local = timezone.localtime(value, zone)
    with translation.override(language) if language else nullcontext():
        return formats.date_format(local, "SHORT_DATETIME_FORMAT")


def price_row(snapshot, preference: LocalePreference, language: str | None = None) -> dict:
    currency = currency_for(preference.region)
    return {
        "price": display_price(snapshot.price_usd, currency, language),
        "price_usd": snapshot.price_usd,
        "currency": currency,
        "observed_at": format_observed_at(
            snapshot.observed_at, preference.time_zone, language
        ),
        "source": snapshot.source,
    }


REGION_LABELS = {
    Region.US: _("United States"),
    Region.EU: _("European Union"),
    Region.UK: _("United Kingdom"),
}
