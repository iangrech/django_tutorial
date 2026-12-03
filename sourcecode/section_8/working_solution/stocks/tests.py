"""Tests for the Section 7 DjangoFinSim project.

Everything runs against SQLite (USE_SQLITE=1) and no test touches the network.
"""
import datetime
from io import StringIO
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from .models import PriceSnapshot, Ticker


class TickerModelTests(TestCase):
    def test_latest_price_uses_newest_snapshot(self):
        ticker = Ticker.objects.create(symbol="TEST", name="Test Corp")
        now = timezone.now()
        PriceSnapshot.objects.create(
            ticker=ticker, price="10.00", observed_at=now - datetime.timedelta(days=1)
        )
        PriceSnapshot.objects.create(ticker=ticker, price="11.50", observed_at=now)

        self.assertEqual(str(ticker.latest_price), "11.50")
        self.assertFalse(ticker.has_hq_location)

    def test_string_representation(self):
        ticker = Ticker.objects.create(symbol="AAPL", name="Apple Inc.")
        self.assertEqual(str(ticker), "AAPL - Apple Inc.")


class StockPageTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(
            username="alice", password="correct-horse-battery"
        )
        cls.ticker = Ticker.objects.create(
            symbol="AAPL",
            name="Apple Inc.",
            hq_name="Apple Park",
            hq_address="One Apple Park Way, Cupertino, CA 95014, USA",
            latitude="37.334900",
            longitude="-122.009000",
        )
        PriceSnapshot.objects.create(
            ticker=cls.ticker,
            price="190.25",
            observed_at=timezone.now(),
            source="test",
        )

    def test_stock_pages_require_login(self):
        for url in [
            reverse("stocks:home"),
            reverse("stocks:ticker-list"),
            reverse("stocks:ticker-detail", args=["AAPL"]),
        ]:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 302, url)
            self.assertIn(reverse("login"), response["Location"])

    def test_detail_page_shows_hq_details_and_map_container(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("stocks:ticker-detail", args=["AAPL"]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="hq-map"')
        self.assertContains(response, "Apple Park")
        self.assertContains(response, "One Apple Park Way")
        self.assertContains(response, "37.334900")
        self.assertContains(response, "-122.009000")
        # No key in the test environment -> clearly-labelled OSM fallback.
        self.assertContains(response, "OpenStreetMap")
        self.assertContains(response, "Google Maps key not configured")
        self.assertNotContains(response, "maps.googleapis.com")

    @override_settings(GOOGLE_MAPS_API_KEY="test-key-123")
    def test_detail_page_uses_google_maps_when_key_is_configured(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("stocks:ticker-detail", args=["AAPL"]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "maps.googleapis.com/maps/api/js")
        self.assertContains(response, "key=test-key-123")
        self.assertContains(response, 'id="hq-map"')
        self.assertNotContains(response, "Google Maps key not configured")

    @override_settings(GOOGLE_MAPS_API_KEY="test-key-123")
    def test_ticker_without_coordinates_gets_placeholder_even_with_key(self):
        Ticker.objects.create(symbol="NOLOC", name="No Location Ltd")
        self.client.force_login(self.user)

        response = self.client.get(reverse("stocks:ticker-detail", args=["NOLOC"]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No headquarters coordinates")
        self.assertNotContains(response, "maps.googleapis.com")

    def test_rendering_a_detail_page_makes_no_network_calls(self):
        self.client.force_login(self.user)
        # The page embeds only URLs; nothing should be fetched server-side.
        with patch("requests.get") as mocked_get:
            response = self.client.get(reverse("stocks:ticker-detail", args=["AAPL"]))
        self.assertEqual(response.status_code, 200)
        mocked_get.assert_not_called()

    def test_symbol_lookup_is_case_insensitive(self):
        self.client.force_login(self.user)
        response = self.client.get("/stocks/aapl/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["ticker"].symbol, "AAPL")

    def test_login_page_loads(self):
        response = self.client.get(reverse("login"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Log in to DjangoFinSim")


class SeedCommandTests(TestCase):
    def test_seed_demo_data_creates_realistic_hq_locations(self):
        out = StringIO()
        call_command("seed_demo_data", days=3, with_demo_user=True, stdout=out)

        self.assertEqual(Ticker.objects.count(), 5)
        self.assertEqual(PriceSnapshot.objects.count(), 15)
        self.assertTrue(Ticker.objects.get(symbol="AAPL").has_hq_location)
        self.assertEqual(Ticker.objects.get(symbol="AAPL").hq_name, "Apple Park")
        self.assertTrue(Ticker.objects.get(symbol="TSLA").has_hq_location)
        self.assertTrue(
            get_user_model().objects.filter(username="demo").exists()
        )
        self.assertIn("Seeded 5 tickers", out.getvalue())

    def test_seed_command_is_idempotent(self):
        call_command("seed_demo_data", days=2, stdout=StringIO())
        call_command("seed_demo_data", days=2, stdout=StringIO())
        self.assertEqual(Ticker.objects.count(), 5)
        self.assertEqual(PriceSnapshot.objects.count(), 10)


class ApiTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.ticker = Ticker.objects.create(
            symbol="MSFT",
            name="Microsoft Corporation",
            hq_name="Microsoft Redmond Campus",
            hq_address="One Microsoft Way, Redmond, WA 98052, USA",
            latitude="47.639600",
            longitude="-122.128400",
        )

    def test_ticker_list_and_detail(self):
        listing = self.client.get("/api/tickers/")
        self.assertEqual(listing.status_code, 200)
        self.assertEqual(listing.json()["results"][0]["symbol"], "MSFT")

        detail = self.client.get("/api/tickers/MSFT/")
        self.assertEqual(detail.status_code, 200)
        self.assertEqual(detail.json()["hq_name"], "Microsoft Redmond Campus")

    def test_api_docs_and_schema_are_public(self):
        docs = self.client.get(reverse("api-docs"))
        self.assertEqual(docs.status_code, 200)
        self.assertContains(docs, "Endpoints")
        self.assertContains(docs, "/api/tickers/")

        schema = self.client.get(reverse("schema"))
        self.assertEqual(schema.status_code, 200)
        self.assertIn("openapi", schema.content.decode().lower())


class HealthCheckTests(TestCase):
    def test_healthz_is_public_and_checks_the_database(self):
        response = self.client.get(reverse("healthz"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok", "database": "ok"})

    @override_settings(SECURE_SSL_REDIRECT=True)
    def test_healthz_is_not_redirected_to_https(self):
        # Docker/systemd probes hit the container over plain HTTP.
        response = self.client.get(reverse("healthz"))
        self.assertEqual(response.status_code, 200)

    def test_healthz_returns_503_when_database_is_unavailable(self):
        from unittest.mock import patch

        with patch(
            "stocks.views.connection.cursor",
            side_effect=Exception("database down"),
        ):
            response = self.client.get(reverse("healthz"))

        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json()["status"], "error")


class ProductionSettingsTests(TestCase):
    def test_debug_is_off_by_default_and_test_hosts_are_allowed(self):
        from django.conf import settings

        self.assertFalse(settings.DEBUG)
        self.assertIn("testserver", settings.ALLOWED_HOSTS)
        self.assertTrue(settings.SECRET_KEY)

    def test_production_security_switches_are_wired(self):
        from django.conf import settings

        self.assertIn(
            "whitenoise.middleware.WhiteNoiseMiddleware", settings.MIDDLEWARE
        )
        self.assertEqual(
            settings.STORAGES["staticfiles"]["BACKEND"],
            "whitenoise.storage.CompressedStaticFilesStorage",
        )
        self.assertTrue(settings.SESSION_COOKIE_HTTPONLY)
        self.assertEqual(settings.X_FRAME_OPTIONS, "DENY")
        self.assertTrue(settings.SECURE_CONTENT_TYPE_NOSNIFF)
        self.assertEqual(
            settings.SECURE_PROXY_SSL_HEADER,
            ("HTTP_X_FORWARDED_PROTO", "https"),
        )
        self.assertIn(r"^healthz/$", settings.SECURE_REDIRECT_EXEMPT)
        # USE_SQLITE tests deliberately keep insecure cookies/HSTS off.
        self.assertFalse(settings.SESSION_COOKIE_SECURE)
        self.assertFalse(settings.CSRF_COOKIE_SECURE)
        self.assertEqual(settings.SECURE_HSTS_SECONDS, 0)

    def test_static_root_is_configured(self):
        from django.conf import settings

        self.assertEqual(settings.STATIC_ROOT.name, "staticfiles")
