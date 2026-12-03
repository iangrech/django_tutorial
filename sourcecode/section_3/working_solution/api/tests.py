"""API behaviour tests. Quotes are mocked so tests never use the network."""

from datetime import timedelta
from decimal import Decimal
from unittest.mock import patch

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from stocks.models import PriceSnapshot, Ticker
from stocks.services.finance import FinanceError


class ApiTests(TestCase):
    def setUp(self):
        self.ticker = Ticker.objects.create(symbol="AAPL", name="Apple Inc.")
        self.now = timezone.now().replace(microsecond=0)
        self.old = PriceSnapshot.objects.create(
            ticker=self.ticker,
            price=Decimal("190.0000"),
            observed_at=self.now - timedelta(days=1),
            source="demo",
        )
        self.new = PriceSnapshot.objects.create(
            ticker=self.ticker,
            price=Decimal("195.2500"),
            observed_at=self.now,
            source="demo",
        )

    def test_ticker_list(self):
        response = self.client.get(reverse("api:tickers"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data[0]["symbol"], "AAPL")
        self.assertEqual(response.data[0]["name"], "Apple Inc.")
        self.assertEqual(Decimal(response.data[0]["latest_price"]), Decimal("195.2500"))

    def test_price_history_default_order_and_limit(self):
        response = self.client.get(reverse("api:price-history", args=["aapl"]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 2)
        self.assertEqual(Decimal(response.data[0]["price"]), Decimal("195.2500"))

        limited = self.client.get(reverse("api:price-history", args=["AAPL"]), {"limit": 1})
        self.assertEqual(len(limited.data), 1)
        self.assertEqual(Decimal(limited.data[0]["price"]), Decimal("195.2500"))

    def test_price_history_rejects_bad_limit(self):
        for value in ("zero", "0", "501"):
            response = self.client.get(
                reverse("api:price-history", args=["AAPL"]), {"limit": value}
            )
            self.assertEqual(response.status_code, 400)

    def test_price_history_unknown_symbol(self):
        response = self.client.get(reverse("api:price-history", args=["NOPE"]))
        self.assertEqual(response.status_code, 404)

    @patch("api.views.fetch_quote")
    def test_quote(self, mock_fetch):
        mock_fetch.return_value = {
            "symbol": "AAPL",
            "name": "Apple Inc.",
            "price": Decimal("196.1200"),
            "currency": "USD",
            "observed_at": self.now,
            "source": "yahoo",
            "is_demo": False,
        }
        response = self.client.get(reverse("api:quote", args=["aapl"]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["symbol"], "AAPL")
        self.assertEqual(Decimal(response.data["price"]), Decimal("196.1200"))
        self.assertEqual(response.data["source"], "yahoo")
        self.assertFalse(response.data["is_demo"])
        mock_fetch.assert_called_once_with("aapl")

    @patch("api.views.fetch_quote", side_effect=FinanceError("bad symbol"))
    def test_quote_reports_finance_errors(self, _mock_fetch):
        response = self.client.get(reverse("api:quote", args=["BAD!"]))
        self.assertEqual(response.status_code, 400)
        self.assertIn("detail", response.data)

    def test_schema_and_docs_are_available(self):
        schema = self.client.get(reverse("api:schema"))
        docs = self.client.get(reverse("api:docs"))
        self.assertEqual(schema.status_code, 200)
        self.assertEqual(docs.status_code, 200)
        self.assertContains(schema, "Stocks Tutorial API")
