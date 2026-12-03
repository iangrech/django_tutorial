"""Tests for models, management commands, and server-rendered pages."""

from datetime import timedelta
from decimal import Decimal
from io import StringIO
from unittest.mock import patch

import requests
from django.contrib.auth import get_user_model
from django.core.management import CommandError, call_command
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import PriceSnapshot, Ticker
from .services.finance import demo_quote, fetch_quote, generate_demo_history


class ModelTests(TestCase):
    def test_symbol_must_be_unique(self):
        Ticker.objects.create(symbol="AAPL", name="Apple Inc.")
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Ticker.objects.create(symbol="AAPL", name="Duplicate Apple")

    def test_snapshot_is_unique_per_ticker_and_time(self):
        ticker = Ticker.objects.create(symbol="MSFT", name="Microsoft")
        observed = timezone.now().replace(microsecond=0)
        PriceSnapshot.objects.create(
            ticker=ticker, price=Decimal("410.00"), observed_at=observed
        )
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                PriceSnapshot.objects.create(
                    ticker=ticker, price=Decimal("411.00"), observed_at=observed
                )

    def test_snapshots_are_ordered_newest_first(self):
        ticker = Ticker.objects.create(symbol="TSLA", name="Tesla")
        now = timezone.now()
        older = PriceSnapshot.objects.create(ticker=ticker, price=240, observed_at=now - timedelta(days=1))
        newer = PriceSnapshot.objects.create(ticker=ticker, price=245, observed_at=now)
        self.assertEqual(list(ticker.prices.all()), [newer, older])


class SeedCommandTests(TestCase):
    def test_seed_creates_five_tickers_and_history(self):
        output = StringIO()
        call_command("seed_demo_data", stdout=output)

        self.assertEqual(
            set(Ticker.objects.values_list("symbol", flat=True)),
            {"AAPL", "MSFT", "GOOGL", "AMZN", "TSLA"},
        )
        aapl = Ticker.objects.get(symbol="AAPL")
        self.assertGreaterEqual(aapl.prices.count(), 20)
        self.assertTrue(all(snapshot.source == "demo" for snapshot in aapl.prices.all()))
        self.assertIn("Seeded 5 tickers", output.getvalue())

    def test_seed_is_idempotent_for_the_same_day(self):
        call_command("seed_demo_data", stdout=StringIO())
        first_count = PriceSnapshot.objects.count()
        call_command("seed_demo_data", stdout=StringIO())
        self.assertEqual(PriceSnapshot.objects.count(), first_count)


class FetchPricesCommandTests(TestCase):
    @patch("stocks.management.commands.fetch_prices.fetch_quote")
    def test_positional_and_option_tickers_are_saved(self, mock_fetch):
        observed = timezone.now().replace(microsecond=0)

        def fake_quote(symbol):
            upper = symbol.upper()
            return {
                "symbol": upper,
                "name": f"{upper} Inc.",
                "price": Decimal("100.1234"),
                "currency": "USD",
                "observed_at": observed,
                "source": "yahoo",
                "is_demo": False,
            }

        mock_fetch.side_effect = fake_quote
        output = StringIO()
        call_command("fetch_prices", "aapl", "--tickers", "msft,googl", stdout=output)

        self.assertEqual(Ticker.objects.count(), 3)
        self.assertEqual(PriceSnapshot.objects.count(), 3)
        self.assertTrue(Ticker.objects.filter(symbol="AAPL").exists())
        self.assertIn("Saved 3 quote(s)", output.getvalue())

    def test_requires_at_least_one_ticker(self):
        with self.assertRaises(CommandError):
            call_command("fetch_prices", stdout=StringIO())


class FinanceServiceTests(TestCase):
    @patch(
        "stocks.services.finance.requests.get",
        side_effect=requests.ConnectionError("offline"),
    )
    def test_quote_falls_back_to_labelled_demo_data(self, _mock_get):
        quote = fetch_quote("AAPL")
        self.assertEqual(quote["source"], "demo")
        self.assertTrue(quote["is_demo"])
        self.assertIn("demo data", quote["note"].lower())
        self.assertGreater(quote["price"], 0)
        self.assertEqual(quote["currency"], "USD")

    def test_demo_data_is_deterministic(self):
        first = demo_quote("AAPL")
        second = demo_quote("AAPL")
        self.assertEqual(first["price"], second["price"])

        history = generate_demo_history("AAPL", days=10)
        self.assertEqual(len(history), 10)
        self.assertTrue(all(row["source"] == "demo" for row in history))
        observed = [row["observed_at"] for row in history]
        self.assertEqual(observed, sorted(observed))


class PageTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="reader", password="Str0ng-Tutorial-Pass-9842"
        )
        self.client.force_login(self.user)
        self.ticker = Ticker.objects.create(symbol="AAPL", name="Apple Inc.")
        self.now = timezone.now()
        PriceSnapshot.objects.create(
            ticker=self.ticker,
            price=Decimal("195.5000"),
            observed_at=self.now,
            source="demo",
        )

    def test_home_lists_tickers_and_latest_price(self):
        response = self.client.get(reverse("stocks:home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "AAPL")
        self.assertContains(response, "195.50")

    def test_home_dropdown_redirects_to_detail(self):
        response = self.client.get(reverse("stocks:home"), {"symbol": "aapl"})
        self.assertRedirects(response, reverse("stocks:detail", args=["AAPL"]))

    def test_detail_shows_history_table(self):
        response = self.client.get(reverse("stocks:detail", args=["AAPL"]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "History table")
        self.assertContains(response, "195.50")
        self.assertContains(response, "demo")

    def test_detail_limit_is_clamped(self):
        for index in range(3):
            PriceSnapshot.objects.create(
                ticker=self.ticker,
                price=Decimal("190.00") + index,
                observed_at=self.now - timedelta(days=index + 1),
            )
        response = self.client.get(reverse("stocks:detail", args=["AAPL"]), {"limit": 2})
        self.assertEqual(len(response.context["prices"]), 2)

    def test_unknown_ticker_returns_404(self):
        response = self.client.get(reverse("stocks:detail", args=["NOPE"]))
        self.assertEqual(response.status_code, 404)
