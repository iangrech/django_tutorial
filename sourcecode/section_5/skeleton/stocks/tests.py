"""Smoke tests for the Section 5 skeleton."""
from datetime import datetime, timezone as dt_timezone
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings

from .models import PriceSnapshot, Ticker

User = get_user_model()
PASSWORD = "Skeleton-Pass-9842"


@override_settings(PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])
class SkeletonSmokeTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(username="reader", password=PASSWORD)
        cls.ticker = Ticker.objects.create(symbol="AAPL", name="Apple Inc.")
        PriceSnapshot.objects.create(
            ticker=cls.ticker,
            price_usd=Decimal("100.00"),
            observed_at=datetime(2026, 12, 7, 16, 0, tzinfo=dt_timezone.utc),
            source="test",
        )

    def test_dashboard_renders_for_logged_in_user(self):
        self.client.force_login(self.user)
        response = self.client.get("/en/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "AAPL")

    def test_italian_url_is_reachable_but_untranslated(self):
        self.client.force_login(self.user)
        response = self.client.get("/it/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "AAPL")
