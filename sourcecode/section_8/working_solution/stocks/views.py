"""HTML views and the production health check for DjangoFinSim."""
import logging

from django.conf import settings
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import connection
from django.http import JsonResponse
from django.views.decorators.cache import never_cache
from django.views.generic import DetailView, ListView, TemplateView

from .models import PriceSnapshot, Ticker

logger = logging.getLogger(__name__)


class HomeView(LoginRequiredMixin, TemplateView):
    """Small dashboard with counts and the newest prices."""

    template_name = "stocks/home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["ticker_count"] = Ticker.objects.count()
        context["snapshot_count"] = PriceSnapshot.objects.count()
        context["recent_snapshots"] = (
            PriceSnapshot.objects.select_related("ticker")
            .order_by("-observed_at")[:8]
        )
        return context


class TickerListView(LoginRequiredMixin, ListView):
    model = Ticker
    template_name = "stocks/ticker_list.html"
    context_object_name = "tickers"

    def get_queryset(self):
        return Ticker.objects.prefetch_related("snapshots")


class TickerDetailView(LoginRequiredMixin, DetailView):
    """Company page with the headquarters map.

    The API key is deliberately resolved at request time from settings, which
    makes it easy to test both the Google Maps and fallback branches with
    Django's ``override_settings``.
    """

    model = Ticker
    template_name = "stocks/ticker_detail.html"
    context_object_name = "ticker"
    slug_field = "symbol"
    slug_url_kwarg = "symbol"

    def dispatch(self, request, *args, **kwargs):
        # Symbols are upper-case in the demo data; accept /stocks/aapl/ too.
        # ``self.kwargs`` (not the local kwargs dict) is what DetailView uses.
        self.kwargs["symbol"] = self.kwargs["symbol"].upper()
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        return Ticker.objects.prefetch_related("snapshots")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["google_maps_api_key"] = settings.GOOGLE_MAPS_API_KEY
        context["recent_snapshots"] = self.object.snapshots.all()[:12]
        if self.object.has_hq_location:
            lat = float(self.object.latitude)
            lng = float(self.object.longitude)
            # OpenStreetMap's embed accepts a west,south,east,north bbox.
            context["map_bbox"] = (
                f"{lng - 0.01:.4f},{lat - 0.01:.4f},"
                f"{lng + 0.01:.4f},{lat + 0.01:.4f}"
            )
        return context


@never_cache
def healthz(request):
    """Lightweight liveness/readiness endpoint for load balancers.

    It runs ``SELECT 1`` so a broken database connection fails the check and
    the load balancer stops sending traffic. Never include secrets or exception
    details in the response.
    """
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
    except Exception:
        logger.exception("Health check database query failed")
        return JsonResponse(
            {"status": "error", "database": "unavailable"},
            status=503,
        )
    return JsonResponse({"status": "ok", "database": "ok"})
