"""Section 8 scaffold tests.

TODO: add tests for:
- the map container and HQ details on /stocks/<symbol>/;
- the GOOGLE_MAPS_API_KEY branch (use override_settings);
- the OpenStreetMap fallback when no key is configured;
- the seeded HQ values.
"""
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Ticker


class ScaffoldSmokeTests(TestCase):
    def test_stock_pages_require_login(self):
        response = self.client.get(reverse("stocks:ticker-list"))
        self.assertEqual(response.status_code, 302)

    def test_ticker_detail_renders_for_logged_in_user(self):
        user = get_user_model().objects.create_user(
            username="tester", password="test-password"
        )
        Ticker.objects.create(symbol="AAPL", name="Apple Inc.")
        self.client.force_login(user)

        response = self.client.get(reverse("stocks:ticker-detail", args=["AAPL"]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "TODO: render the headquarters map")
