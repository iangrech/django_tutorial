from datetime import timedelta
from decimal import Decimal
from io import StringIO
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core import mail
from django.core.management import call_command
from django.test import Client, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from .models import PriceAlert, PriceSnapshot, Ticker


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


@override_settings(
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
    PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"],
)
class EmailPricesTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="emailer",
            email="emailer@example.com",
            password="correct-horse-battery",
        )
        self.ticker = Ticker.objects.create(symbol="AAPL", name="Apple Inc.")
        PriceSnapshot.objects.create(
            ticker=self.ticker,
            price="190.25",
            observed_at=timezone.now(),
            source="test",
        )
        self.client.force_login(self.user)

    def test_stock_list_has_post_email_button(self):
        response = self.client.get(reverse("stock_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Email prices to me")
        self.assertContains(response, reverse("email_prices"))
        self.assertContains(response, "emailer@example.com")

    def test_post_sends_plain_text_email_with_prices(self):
        response = self.client.post(reverse("email_prices"), follow=True)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(mail.outbox), 1)
        message = mail.outbox[0]
        self.assertEqual(message.to, ["emailer@example.com"])
        self.assertIn("Latest stock prices", message.subject)
        self.assertIn("AAPL", message.body)
        self.assertIn("$190.25", message.body)
        self.assertIn("emailed", response.content.decode().lower())

    def test_get_is_not_allowed(self):
        response = self.client.get(reverse("email_prices"))
        self.assertEqual(response.status_code, 405)
        self.assertEqual(len(mail.outbox), 0)

    def test_anonymous_post_is_rejected(self):
        self.client.logout()
        response = self.client.post(reverse("email_prices"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/login/", response.url)
        self.assertEqual(len(mail.outbox), 0)

    def test_missing_email_shows_error_and_sends_nothing(self):
        self.user.email = ""
        self.user.save(update_fields=["email"])
        response = self.client.post(reverse("email_prices"), follow=True)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(mail.outbox), 0)
        self.assertContains(response, "Add an email address")

    def test_post_is_csrf_protected(self):
        csrf_client = Client(enforce_csrf_checks=True)
        csrf_client.force_login(self.user)
        response = csrf_client.post(reverse("email_prices"))
        self.assertEqual(response.status_code, 403)
        self.assertEqual(len(mail.outbox), 0)

    @patch(
        "stocks.services.mailer.send_mail",
        side_effect=Exception("SMTP provider unavailable"),
    )
    def test_provider_failure_is_reported_without_crashing(self, mock_send):
        with self.assertLogs("stocks.views", level="WARNING") as captured:
            response = self.client.post(reverse("email_prices"), follow=True)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "We could not send the email")
        self.assertEqual(len(mail.outbox), 0)
        self.assertIn("Could not email stock prices", captured.output[0])
        mock_send.assert_called_once()


@override_settings(
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
    PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"],
)
class PriceAlertPageTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="alert-user",
            email="alerts@example.com",
            password="correct-horse-battery",
        )
        self.other_user = get_user_model().objects.create_user(
            username="other-user",
            email="other@example.com",
            password="correct-horse-battery",
        )
        self.ticker = Ticker.objects.create(symbol="MSFT", name="Microsoft")
        Ticker.objects.create(symbol="TSLA", name="Tesla")
        self.alert = PriceAlert.objects.create(
            user=self.user,
            ticker=self.ticker,
            threshold=Decimal("400.00"),
            direction=PriceAlert.DIRECTION_ABOVE,
        )
        self.client.force_login(self.user)

    def test_alert_page_renders_list_and_form(self):
        response = self.client.get(reverse("alert_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Your price alerts")
        self.assertContains(response, "MSFT")
        self.assertContains(response, "$400.00")
        self.assertContains(response, "Active")
        self.assertContains(response, "Create alert")
        self.assertContains(response, "alerts@example.com")

    def test_create_alert_assigns_current_user(self):
        response = self.client.post(
            reverse("alert_list"),
            {
                "ticker": self.ticker.pk,
                "threshold": "450.50",
                "direction": PriceAlert.DIRECTION_BELOW,
            },
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Alert created")
        self.assertEqual(self.user.price_alerts.count(), 2)
        created = self.user.price_alerts.order_by("-pk").first()
        self.assertEqual(created.threshold, Decimal("450.5000"))
        self.assertEqual(created.direction, PriceAlert.DIRECTION_BELOW)
        self.assertTrue(created.active)

    def test_invalid_threshold_does_not_create_alert(self):
        response = self.client.post(
            reverse("alert_list"),
            {
                "ticker": self.ticker.pk,
                "threshold": "0",
                "direction": PriceAlert.DIRECTION_ABOVE,
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Please correct the errors below")
        self.assertEqual(self.user.price_alerts.count(), 1)

    def test_user_can_delete_own_alert_with_post(self):
        response = self.client.post(
            reverse("alert_delete", args=[self.alert.pk]), follow=True
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Alert for MSFT deleted")
        self.assertFalse(PriceAlert.objects.filter(pk=self.alert.pk).exists())

    def test_delete_requires_post(self):
        response = self.client.get(reverse("alert_delete", args=[self.alert.pk]))
        self.assertEqual(response.status_code, 405)
        self.assertTrue(PriceAlert.objects.filter(pk=self.alert.pk).exists())

    def test_user_cannot_delete_another_users_alert(self):
        other_alert = PriceAlert.objects.create(
            user=self.other_user,
            ticker=self.ticker,
            threshold=Decimal("500.00"),
            direction=PriceAlert.DIRECTION_ABOVE,
        )
        response = self.client.post(reverse("alert_delete", args=[other_alert.pk]))
        self.assertEqual(response.status_code, 404)
        self.assertTrue(PriceAlert.objects.filter(pk=other_alert.pk).exists())

    def test_alerts_require_login(self):
        self.client.logout()
        response = self.client.get(reverse("alert_list"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/login/", response.url)

    def test_registration_collects_required_email(self):
        self.client.logout()
        response = self.client.post(
            reverse("register"),
            {
                "username": "newuser",
                "email": "NewUser@Example.com",
                "password1": "a-sufficiently-long-password",
                "password2": "a-sufficiently-long-password",
            },
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        user = get_user_model().objects.get(username="newuser")
        self.assertEqual(user.email, "newuser@example.com")
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)


@override_settings(
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
    ALERT_COOLDOWN_HOURS=24,
)
class CheckAlertsCommandTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="checker",
            email="checker@example.com",
            password="correct-horse-battery",
        )
        self.ticker = Ticker.objects.create(symbol="AAPL", name="Apple Inc.")
        self.alert = PriceAlert.objects.create(
            user=self.user,
            ticker=self.ticker,
            threshold=Decimal("100.00"),
            direction=PriceAlert.DIRECTION_ABOVE,
        )

    def _run(self, **options):
        out = StringIO()
        err = StringIO()
        call_command("check_alerts", stdout=out, stderr=err, **options)
        return out.getvalue(), err.getvalue()

    @patch("stocks.management.commands.check_alerts.get_current_quote")
    def test_above_alert_sends_email_at_crossing(self, mock_quote):
        mock_quote.return_value = {
            "price": Decimal("120.00"),
            "observed_at": timezone.now(),
            "source": "test",
        }
        out, _ = self._run()

        self.assertEqual(len(mail.outbox), 1)
        message = mail.outbox[0]
        self.assertEqual(message.to, ["checker@example.com"])
        self.assertIn("AAPL", message.subject)
        self.assertIn("Current price: $120.00", message.body)
        self.assertIn("Threshold: $100.00", message.body)
        self.assertIn("above", message.body.lower())
        self.assertIn("Source: test", message.body)
        self.assertIn("Sent alert", out)

        self.alert.refresh_from_db()
        self.assertIsNotNone(self.alert.last_triggered_at)

    @patch("stocks.management.commands.check_alerts.get_current_quote")
    def test_below_alert_sends_when_price_falls(self, mock_quote):
        self.alert.direction = PriceAlert.DIRECTION_BELOW
        self.alert.save(update_fields=["direction"])
        mock_quote.return_value = {
            "price": Decimal("90.00"),
            "observed_at": timezone.now(),
            "source": "test",
        }
        self._run()
        self.assertEqual(len(mail.outbox), 1)
        self.alert.refresh_from_db()
        self.assertIsNotNone(self.alert.last_triggered_at)

    @patch("stocks.management.commands.check_alerts.get_current_quote")
    def test_condition_not_met_sends_nothing(self, mock_quote):
        mock_quote.return_value = {
            "price": Decimal("99.99"),
            "observed_at": timezone.now(),
            "source": "test",
        }
        self._run()
        self.assertEqual(len(mail.outbox), 0)
        self.alert.refresh_from_db()
        self.assertIsNone(self.alert.last_triggered_at)

    @patch("stocks.management.commands.check_alerts.get_current_quote")
    def test_cooldown_suppresses_duplicate_email(self, mock_quote):
        self.alert.last_triggered_at = timezone.now() - timedelta(hours=2)
        self.alert.save(update_fields=["last_triggered_at"])
        mock_quote.return_value = {
            "price": Decimal("120.00"),
            "observed_at": timezone.now(),
            "source": "test",
        }
        out, _ = self._run()

        self.assertEqual(len(mail.outbox), 0)
        self.assertIn("cooldown", out)
        mock_quote.assert_not_called()

    @patch("stocks.management.commands.check_alerts.get_current_quote")
    def test_expired_cooldown_allows_email_again(self, mock_quote):
        self.alert.last_triggered_at = timezone.now() - timedelta(hours=25)
        self.alert.save(update_fields=["last_triggered_at"])
        mock_quote.return_value = {
            "price": Decimal("120.00"),
            "observed_at": timezone.now(),
            "source": "test",
        }
        self._run()
        self.assertEqual(len(mail.outbox), 1)

    @patch("stocks.management.commands.check_alerts.get_current_quote")
    def test_quote_provider_failure_is_graceful(self, mock_quote):
        mock_quote.side_effect = RuntimeError("provider down")
        out, _ = self._run()

        self.assertEqual(len(mail.outbox), 0)
        self.assertIn("Failed to fetch a quote", out)
        self.assertIn("failures 1", out)
        self.alert.refresh_from_db()
        self.assertIsNone(self.alert.last_triggered_at)

    @patch(
        "stocks.management.commands.check_alerts.send_price_alert_email",
        side_effect=Exception("SMTP is down"),
    )
    @patch("stocks.management.commands.check_alerts.get_current_quote")
    def test_email_provider_failure_is_graceful(self, mock_quote, mock_send):
        mock_quote.return_value = {
            "price": Decimal("120.00"),
            "observed_at": timezone.now(),
            "source": "test",
        }
        out, _ = self._run()

        self.assertIn("Failed to send alert", out)
        self.assertIn("failures 1", out)
        self.alert.refresh_from_db()
        self.assertIsNone(self.alert.last_triggered_at)
        mock_send.assert_called_once()

    @patch("stocks.management.commands.check_alerts.get_current_quote")
    def test_inactive_alert_is_ignored(self, mock_quote):
        self.alert.active = False
        self.alert.save(update_fields=["active"])
        out, _ = self._run()
        mock_quote.assert_not_called()
        self.assertEqual(len(mail.outbox), 0)
        self.assertIn("No active price alerts", out)

    @patch("stocks.management.commands.check_alerts.get_current_quote")
    def test_dry_run_does_not_send_or_update_cooldown(self, mock_quote):
        mock_quote.return_value = {
            "price": Decimal("120.00"),
            "observed_at": timezone.now(),
            "source": "test",
        }
        out, _ = self._run(dry_run=True)

        self.assertEqual(len(mail.outbox), 0)
        self.assertIn("[dry-run]", out)
        self.alert.refresh_from_db()
        self.assertIsNone(self.alert.last_triggered_at)


class PriceAlertAdminTests(TestCase):
    def test_alert_registered_in_admin(self):
        from django.contrib import admin

        self.assertIn(PriceAlert, admin.site._registry)
