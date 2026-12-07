"""Locale formatting helpers — SKELETON.

Implement these functions as part of the challenge. The current returns keep
the pages renderable but do not convert currencies or localize dates.
"""
from datetime import datetime
from decimal import Decimal
from zoneinfo import ZoneInfo

from django.utils import timezone, translation
from django.utils.translation import gettext_lazy as _

from stocks.models import LocalePreference, Region

REGION_CURRENCY = {
    Region.US: "USD",
    Region.EU: "EUR",
    Region.UK: "GBP",
}
RATES = {"USD": Decimal("1.00"), "EUR": Decimal("1.00"), "GBP": Decimal("1.00")}
CURRENCY_SYMBOL = {"USD": "$", "EUR": "€", "GBP": "£"}


def preference_for(user) -> LocalePreference:
    preference, _created = LocalePreference.objects.get_or_create(user=user)
    return preference


def currency_for(region: str) -> str:
    # TODO: map each region to its currency.
    return "USD"


def convert_usd(price_usd: Decimal, currency: str) -> Decimal:
    # TODO: apply the illustrative rate table.
    return Decimal(price_usd)


def format_money(amount: Decimal, currency: str, language: str | None = None) -> str:
    # TODO: use formats.number_format() and locale-appropriate symbol placement.
    return f"{amount:.2f} USD"


def display_price(price_usd: Decimal, currency: str, language: str | None = None) -> str:
    return format_money(convert_usd(price_usd, currency), currency, language)


def format_observed_at(value: datetime, zone_name: str, language: str | None = None) -> str:
    # TODO: use ZoneInfo, timezone.localtime() and formats.date_format().
    return value.strftime("%Y-%m-%d %H:%M")


def price_row(snapshot, preference: LocalePreference, language: str | None = None) -> dict:
    currency = currency_for(preference.region)
    return {
        "price": display_price(snapshot.price_usd, currency, language),
        "price_usd": snapshot.price_usd,
        "currency": currency,
        "observed_at": format_observed_at(snapshot.observed_at, preference.time_zone, language),
        "source": snapshot.source,
    }


REGION_LABELS = {
    Region.US: _("United States"),
    Region.EU: _("European Union"),
    Region.UK: _("United Kingdom"),
}
