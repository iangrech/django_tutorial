"""Section 6 skeleton smoke tests (not the challenge solution).

TODO (learning exercise): add tests for:

- alert threshold crossings for ``above`` and ``below`` directions;
- cooldown suppression with ``last_triggered_at``;
- graceful handling of quote-provider and email-provider failures;
- the alert page create/delete flow and ownership checks;
- the "email prices" POST, anonymous rejection, and CSRF protection;
- registration collecting an email address.

The smoke tests below prove the scaffold boots, authenticates, and renders its
pages. They will need updating as each TODO is implemented.
"""

from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import PriceAlert, Ticker


class ScaffoldSmokeTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(
            username="scaffold",
            email="scaffold@example.com",
            password="correct-horse-battery",
        )
        cls.ticker = Ticker.objects.create(symbol="AAPL", name="Apple Inc.")
        cls.alert = PriceAlert.objects.create(
            user=cls.user,
            ticker=cls.ticker,
            threshold=Decimal("100.00"),
            direction=PriceAlert.DIRECTION_ABOVE,
        )

    def setUp(self):
        self.client.force_login(self.user)

    def test_dashboard_and_alert_pages_render(self):
        response = self.client.get(reverse("stock_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Email prices to me")

        response = self.client.get(reverse("alert_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Scaffold TODO")
        self.assertContains(response, "AAPL")

    def test_stub_post_actions_are_safe(self):
        response = self.client.post(reverse("email_prices"), follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "TODO: the email-prices service")

        response = self.client.post(
            reverse("alert_list"),
            {
                "ticker": self.ticker.pk,
                "threshold": "120.00",
                "direction": PriceAlert.DIRECTION_ABOVE,
            },
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "TODO: saving price alerts")
        self.assertEqual(self.user.price_alerts.count(), 1)

    def test_check_alerts_command_is_a_scaffold(self):
        from io import StringIO

        from django.core.management import call_command

        out = StringIO()
        call_command("check_alerts", stdout=out)
        self.assertIn("check_alerts scaffold", out.getvalue())
