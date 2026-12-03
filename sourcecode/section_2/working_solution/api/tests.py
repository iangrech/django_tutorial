"""Tests for the Section 2 JSON API and finance fallback."""
import json
from datetime import date, timedelta
from unittest.mock import Mock, patch

import requests
from django.test import SimpleTestCase
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APITestCase

from capture.age import completed_age

from .finance import DEMO_SOURCE, demo_quote, get_quote


class BuildStringAPITests(APITestCase):
    def setUp(self):
        self.url = reverse("api:build-string")

    def test_joins_strings_and_numbers_with_spaces(self):
        response = self.client.post(
            self.url,
            {"parts": ["Hello", "world", 42, 3.5]},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"result": "Hello world 42 3.5"})

    def test_accepts_a_single_string(self):
        response = self.client.post(
            self.url, {"parts": ["alone"]}, format="json"
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["result"], "alone")

    def test_empty_list_is_rejected(self):
        response = self.client.post(self.url, {"parts": []}, format="json")
        self.assertEqual(response.status_code, 400)
        self.assertIn("parts", response.json())

    def test_boolean_and_null_parts_are_rejected(self):
        for bad_parts in ([True], [None], ["ok", False]):
            with self.subTest(bad_parts=bad_parts):
                response = self.client.post(
                    self.url, {"parts": bad_parts}, format="json"
                )
                self.assertEqual(response.status_code, 400)
                self.assertIn("parts", response.json())

    def test_nested_values_are_rejected(self):
        response = self.client.post(
            self.url, {"parts": [["nested"]]}, format="json"
        )
        self.assertEqual(response.status_code, 400)

    def test_missing_parts_is_rejected(self):
        response = self.client.post(self.url, {}, format="json")
        self.assertEqual(response.status_code, 400)


class AgeAPITests(APITestCase):
    def setUp(self):
        self.url = reverse("api:age")

    def test_returns_exact_completed_age_string(self):
        birth_date = date(2000, 1, 15)
        expected = completed_age(birth_date, timezone.localdate())
        response = self.client.post(
            self.url, {"birth_date": birth_date.isoformat()}, format="json"
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {"age": f"{expected.years} yrs and {expected.months} months"},
        )

    def test_future_date_is_rejected(self):
        future = timezone.localdate() + timedelta(days=1)
        response = self.client.post(
            self.url, {"birth_date": future.isoformat()}, format="json"
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn(
            "future",
            " ".join(response.json()["birth_date"]).lower(),
        )

    def test_invalid_date_is_rejected(self):
        response = self.client.post(
            self.url, {"birth_date": "2024-13-40"}, format="json"
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("birth_date", response.json())

    def test_missing_date_is_rejected(self):
        response = self.client.post(self.url, {}, format="json")
        self.assertEqual(response.status_code, 400)


class FinanceServiceTests(SimpleTestCase):
    @patch("api.finance.requests.get")
    def test_network_failure_returns_deterministic_demo_data(self, mock_get):
        mock_get.side_effect = requests.ConnectionError("offline")

        first = get_quote("aapl")
        second = get_quote("AAPL")

        self.assertEqual(first, second)
        self.assertEqual(first["ticker"], "AAPL")
        self.assertEqual(first["source"], DEMO_SOURCE)
        self.assertEqual(first["as_of"], "2024-01-02T21:00:00Z")
        self.assertEqual(set(first), {"ticker", "price", "currency", "as_of", "source"})

    def test_demo_prices_for_unknown_tickers_are_stable(self):
        first = demo_quote("ZZZZ")
        second = demo_quote("ZZZZ")
        self.assertEqual(first, second)
        self.assertGreater(first["price"], 0)
        self.assertIn("Demo data", first["source"])

    @patch("api.finance.requests.get")
    def test_live_quote_is_parsed_and_labelled(self, mock_get):
        response = Mock()
        response.raise_for_status.return_value = None
        response.json.return_value = {
            "chart": {
                "error": None,
                "result": [
                    {
                        "meta": {
                            "regularMarketPrice": 123.45,
                            "currency": "USD",
                            "regularMarketTime": 1700000000,
                        }
                    }
                ],
            }
        }
        mock_get.return_value = response

        quote = get_quote("aapl")

        self.assertEqual(quote["ticker"], "AAPL")
        self.assertEqual(quote["price"], 123.45)
        self.assertEqual(quote["currency"], "USD")
        self.assertEqual(quote["source"], "Yahoo Finance")
        self.assertEqual(quote["as_of"], "2023-11-14T22:13:20Z")
        mock_get.assert_called_once()
        _, kwargs = mock_get.call_args
        self.assertIn("User-Agent", kwargs["headers"])
        self.assertEqual(kwargs["timeout"], 4)


class QuoteAPITests(APITestCase):
    @patch("api.finance.requests.get")
    def test_quote_endpoint_returns_labelled_fallback(self, mock_get):
        mock_get.side_effect = requests.Timeout("too slow")
        response = self.client.get(
            reverse("api:quote"), {"ticker": "AAPL"}
        )
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(set(payload), {"ticker", "price", "currency", "as_of", "source"})
        self.assertEqual(payload["ticker"], "AAPL")
        self.assertIn("Demo data", payload["source"])

    def test_invalid_ticker_is_rejected(self):
        response = self.client.get(
            reverse("api:quote"), {"ticker": "not a ticker!"}
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("ticker", response.json())

    def test_missing_ticker_is_rejected(self):
        response = self.client.get(reverse("api:quote"))
        self.assertEqual(response.status_code, 400)


class DocumentationTests(APITestCase):
    def test_openapi_schema_is_generated(self):
        response = self.client.get(
            reverse("api-schema"), HTTP_ACCEPT="application/json"
        )
        self.assertEqual(response.status_code, 200)
        schema = json.loads(response.content)
        self.assertEqual(schema["info"]["title"], "DjangoFinSim API")
        self.assertIn("/api/build-string/", schema["paths"])
        self.assertIn("/api/age/", schema["paths"])
        self.assertIn("/api/quote/", schema["paths"])

    def test_swagger_page_renders(self):
        response = self.client.get(reverse("api-docs"))
        self.assertEqual(response.status_code, 200)
