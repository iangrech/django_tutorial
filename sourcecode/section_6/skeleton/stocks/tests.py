"""Section 6 skeleton smoke tests (not the challenge solution).

TODO (learning exercise): add tests for:

- the PNG response and ``image/png`` content type;
- a 404 response for an unknown ticker;
- the four range controls and chart image on the detail page;
- the no-data page state;
- the ``seed_demo_data`` management command.

The smoke tests below prove the scaffold boots and its routes render. They will
need updating when you implement the chart challenge.
"""

from io import StringIO

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import PriceSnapshot, Ticker


class ScaffoldSmokeTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(
            username="scaffold",
            password="correct-horse-battery",
        )
        cls.ticker = Ticker.objects.create(symbol="AAPL", name="Apple Inc.")
        PriceSnapshot.objects.create(
            ticker=cls.ticker,
            price="190.25",
            observed_at=timezone.now(),
            source="test",
        )

    def setUp(self):
        self.client.force_login(self.user)

    def test_dashboard_and_detail_pages_render(self):
        response = self.client.get(reverse("stock_list"))
        self.assertEqual(response.status_code, 200)

        response = self.client.get(reverse("stock_detail", args=["AAPL"]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Chart TODO")
        self.assertContains(response, "Last week")

    def test_chart_endpoint_is_a_scaffold_until_implemented(self):
        response = self.client.get(reverse("chart_png", args=["AAPL"]))
        self.assertEqual(response.status_code, 501)
        self.assertContains(response, "Implement render_price_chart", status_code=501)
        self.assertEqual(response["Content-Type"], "text/plain")

    def test_seed_demo_data_command_runs(self):
        out = StringIO()
        call_command("seed_demo_data", days=7, stdout=out)
        self.assertEqual(Ticker.objects.count(), 5)
        self.assertIn("Demo data ready", out.getvalue())
