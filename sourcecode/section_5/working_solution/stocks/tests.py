"""Tests for translation, regions, time zones and localized formatting."""
from datetime import datetime, timezone as dt_timezone
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import translation

from .models import LocalePreference, PriceSnapshot, Region, Ticker
from .services.formatting import (
    convert_usd,
    display_price,
    format_observed_at,
    format_money,
)

User = get_user_model()
PASSWORD = "Str0ng-Locale-Pass-9842"
FAST_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]


@override_settings(PASSWORD_HASHERS=FAST_HASHERS)
class LocalePageTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(username="reader", password=PASSWORD)
        cls.ticker = Ticker.objects.create(symbol="AAPL", name="Apple Inc.")
        PriceSnapshot.objects.create(
            ticker=cls.ticker,
            price_usd=Decimal("100.0000"),
            observed_at=datetime(2026, 12, 7, 16, 0, tzinfo=dt_timezone.utc),
            source="test",
        )

    def setUp(self):
        self.client.force_login(self.user)

    def test_anonymous_user_is_redirected_to_login(self):
        self.client.logout()
        response = self.client.get("/en/")
        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response.url)

    def test_english_dashboard_uses_dollar_format(self):
        LocalePreference.objects.create(
            user=self.user, region=Region.US, time_zone="America/New_York"
        )
        response = self.client.get("/en/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Latest prices")
        self.assertContains(response, "United States")
        self.assertContains(response, "$100.00")

    def test_italian_dashboard_is_translated_and_uses_euro_format(self):
        response = self.client.get("/it/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Prezzi più recenti")
        self.assertContains(response, "Unione europea")
        self.assertContains(response, "92,00 €")
        self.assertContains(response, 'lang="it"')

    def test_language_switch_sets_language_cookie(self):
        response = self.client.post(
            reverse("set_language"),
            {"language": "it", "next": "/en/"},
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.cookies["djangofinsim_language"].value, "it")

    def test_preferences_page_saves_region_timezone_and_language(self):
        response = self.client.post(
            "/en/preferences/",
            {
                "language": "it",
                "region": Region.US,
                "time_zone": "America/New_York",
            },
        )
        self.assertRedirects(response, "/it/")
        preference = LocalePreference.objects.get(user=self.user)
        self.assertEqual(preference.region, Region.US)
        self.assertEqual(preference.time_zone, "America/New_York")
        self.assertEqual(response.cookies["djangofinsim_language"].value, "it")

    def test_preferences_are_used_on_dashboard(self):
        LocalePreference.objects.create(
            user=self.user, region=Region.UK, time_zone="Europe/London"
        )
        response = self.client.get("/en/")
        self.assertContains(response, "£79.00")
        self.assertContains(response, "Europe/London")

    def test_detail_page_localizes_price(self):
        response = self.client.get("/it/stocks/AAPL/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Storico prezzi")
        self.assertContains(response, "92,00 €")


class FormattingTests(TestCase):
    def test_currency_conversion_and_symbol_placement(self):
        self.assertEqual(convert_usd(Decimal("100.00"), "EUR"), Decimal("92.00"))
        self.assertEqual(display_price(Decimal("100.00"), "EUR", "en"), "€92.00")
        self.assertEqual(display_price(Decimal("100.00"), "EUR", "it"), "92,00 €")
        self.assertEqual(display_price(Decimal("100.00"), "USD", "it"), "100,00 $")

    def test_money_uses_grouping_and_locale_separators(self):
        self.assertEqual(format_money(Decimal("1234.56"), "EUR", "en"), "€1,234.56")
        self.assertEqual(format_money(Decimal("1234.56"), "EUR", "it"), "1.234,56 €")

    def test_same_instant_formats_differently_in_two_time_zones(self):
        instant = datetime(2026, 12, 7, 16, 0, tzinfo=dt_timezone.utc)
        malta = format_observed_at(instant, "Europe/Malta", "en")
        new_york = format_observed_at(instant, "America/New_York", "en")
        self.assertNotEqual(malta, new_york)

    def test_translation_override_activates_italian(self):
        with translation.override("it"):
            self.assertEqual(translation.gettext("Latest prices"), "Prezzi più recenti")


class SeedCommandTests(TestCase):
    def test_seed_is_idempotent_and_creates_demo_user(self):
        from django.core.management import call_command
        from io import StringIO

        call_command("seed_demo_data", days=2, with_demo_user=True, stdout=StringIO())
        first_count = PriceSnapshot.objects.count()
        call_command("seed_demo_data", days=2, with_demo_user=True, stdout=StringIO())
        self.assertEqual(PriceSnapshot.objects.count(), first_count)
        self.assertTrue(User.objects.filter(username="demo").exists())
