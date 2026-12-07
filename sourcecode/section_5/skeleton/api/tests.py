from django.test import TestCase

from stocks.models import Ticker


class SkeletonApiTests(TestCase):
    def test_schema_page_renders(self):
        response = self.client.get("/api/docs/")
        self.assertEqual(response.status_code, 200)

    def test_health(self):
        response = self.client.get("/api/health/")
        self.assertEqual(response.status_code, 200)
