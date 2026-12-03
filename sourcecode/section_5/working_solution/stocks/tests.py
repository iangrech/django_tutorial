from datetime import timedelta
from io import StringIO
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from .models import PriceSnapshot, Ticker


@override_settings(
    PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"]
)
class StockPageTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(
            username="learner", password="correct-horse-battery"
        )
        cls.ticker = Ticker.objects.create(symbol="AAPL", name="Apple Inc.")
        cls.empty_ticker = Ticker.objects.create(symbol="EMPTY", name="No Data Corp")
        now = timezone.now()
        for hours_ago, price in [(0, "190.25"), (6, "188.10"), (30, "184.55")]:
            PriceSnapshot.objects.create(
                ticker=cls.ticker,
                price=price,
                observed_at=now - timedelta(hours=hours_ago),
                source="test",
            )

    def setUp(self):
        self.client.force_login(self.user)

    def test_stock_pages_require_login(self):
        self.client.logout()
        response = self.client.get(reverse("stock_list"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/login/", response.url)

        response = self.client.get(reverse("stock_detail", args=["AAPL"]))
        self.assertEqual(response.status_code, 302)

    def test_stock_list_shows_latest_price(self):
        response = self.client.get(reverse("stock_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "AAPL")
        self.assertContains(response, "$190.25")
        self.assertContains(response, "EMPTY")

    def test_detail_page_has_period_controls_image_and_table(self):
        response = self.client.get(
            reverse("stock_detail", args=["AAPL"]), {"period": "1w"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Last day")
        self.assertContains(response, "Last week")
        self.assertContains(response, "Last month")
        self.assertContains(response, "Last year")
        self.assertContains(response, "chart.png?period=1w")
        self.assertContains(response, "is-active")
        self.assertContains(response, "Data points")
        self.assertContains(response, "AAPL")

    def test_invalid_period_falls_back_to_one_month(self):
        response = self.client.get(
            reverse("stock_detail", args=["AAPL"]), {"period": "bogus"}
        )
        self.assertEqual(response.context["period"], "1m")
        self.assertContains(response, "chart.png?period=1m")

    def test_detail_no_data_state(self):
        response = self.client.get(reverse("stock_detail", args=["EMPTY"]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No price data")
        self.assertFalse(response.context["has_data"])

    def test_chart_endpoint_returns_png(self):
        response = self.client.get(
            reverse("chart_png", args=["AAPL"]), {"period": "1m"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "image/png")
        self.assertTrue(response.content.startswith(b"\x89PNG\r\n\x1a\n"))
        self.assertIn("max-age=0", response["Cache-Control"])

    def test_chart_endpoint_returns_placeholder_png_without_data(self):
        response = self.client.get(reverse("chart_png", args=["EMPTY"]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "image/png")
        self.assertTrue(response.content.startswith(b"\x89PNG\r\n\x1a\n"))

    def test_chart_endpoint_bad_ticker_is_404(self):
        response = self.client.get(reverse("chart_png", args=["NOPE"]))
        self.assertEqual(response.status_code, 404)

    def test_bad_ticker_page_is_404(self):
        response = self.client.get(reverse("stock_detail", args=["NOPE"]))
        self.assertEqual(response.status_code, 404)

    def test_all_chart_periods_render(self):
        for period in ("1d", "1w", "1m", "1y"):
            with self.subTest(period=period):
                response = self.client.get(
                    reverse("chart_png", args=["AAPL"]), {"period": period}
                )
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response["Content-Type"], "image/png")

    def test_api_lists_tickers_and_prices(self):
        response = self.client.get("/api/tickers/")
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(len(payload), 2)
        aapl = next(row for row in payload if row["symbol"] == "AAPL")
        self.assertEqual(aapl["latest_price"], "190.2500")

        response = self.client.get("/api/tickers/aapl/prices/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 3)

    def test_swagger_docs_page_renders(self):
        response = self.client.get("/api/docs/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Stock Tracker API")


class SeedDemoDataCommandTests(TestCase):
    def test_seed_creates_tickers_and_prices_without_network(self):
        out = StringIO()
        call_command("seed_demo_data", days=10, stdout=out)

        self.assertEqual(Ticker.objects.count(), 5)
        self.assertIn("Demo data ready", out.getvalue())
        self.assertTrue(PriceSnapshot.objects.filter(ticker__symbol="AAPL").exists())
        self.assertEqual(
            PriceSnapshot.objects.filter(source="demo").count(),
            PriceSnapshot.objects.count(),
        )


class FetchPricesCommandTests(TestCase):
    def setUp(self):
        self.ticker = Ticker.objects.create(symbol="MSFT", name="Microsoft")

    @patch("stocks.management.commands.fetch_prices.get_price_history")
    def test_fetch_command_stores_remote_points(self, mock_history):
        mock_history.return_value = [
            {
                "price": "410.50",
                "observed_at": timezone.now(),
                "source": "yahoo",
            }
        ]

        out = StringIO()
        call_command("fetch_prices", "--symbol", "MSFT", stdout=out)

        self.assertEqual(PriceSnapshot.objects.count(), 1)
        self.assertIn("stored 1 points from yahoo", out.getvalue())
