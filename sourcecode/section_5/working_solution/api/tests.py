"""API tests for language and region negotiation."""
from datetime import datetime, timezone as dt_timezone
from decimal import Decimal

from django.test import TestCase

from stocks.models import PriceSnapshot, Ticker


class LocaleApiTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.ticker = Ticker.objects.create(symbol="AAPL", name="Apple Inc.")
        PriceSnapshot.objects.create(
            ticker=cls.ticker,
            price_usd=Decimal("100.0000"),
            observed_at=datetime(2026, 12, 7, 16, 0, tzinfo=dt_timezone.utc),
            source="test",
        )

    def test_english_query_returns_dollar_format(self):
        response = self.client.get("/api/prices/AAPL/?lang=en&region=US")
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["language"], "en")
        self.assertEqual(payload["region"], "US")
        self.assertEqual(payload["currency"], "USD")
        self.assertEqual(payload["price"], "$100.00")

    def test_italian_accept_language_is_used(self):
        response = self.client.get(
            "/api/prices/AAPL/?region=EU",
            HTTP_ACCEPT_LANGUAGE="it",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["language"], "it")
        self.assertIn("€", response.json()["price"])
        self.assertIn(",", response.json()["price"])

    def test_invalid_region_is_a_400(self):
        response = self.client.get("/api/prices/AAPL/?region=XX")
        self.assertEqual(response.status_code, 400)
        self.assertIn("region", response.json())

    def test_unknown_ticker_is_a_404(self):
        response = self.client.get("/api/prices/NOPE/")
        self.assertEqual(response.status_code, 404)

    def test_health_endpoint(self):
        response = self.client.get("/api/health/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "ok")
