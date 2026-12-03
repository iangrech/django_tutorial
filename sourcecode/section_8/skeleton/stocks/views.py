"""Login-protected HTML views for DjangoFinSim (Section 7 scaffold)."""
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import DetailView, ListView, TemplateView

from .models import PriceSnapshot, Ticker


class HomeView(LoginRequiredMixin, TemplateView):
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
    """Company page. TODO: pass map data to the template."""

    model = Ticker
    template_name = "stocks/ticker_detail.html"
    context_object_name = "ticker"
    slug_field = "symbol"
    slug_url_kwarg = "symbol"

    def dispatch(self, request, *args, **kwargs):
        self.kwargs["symbol"] = self.kwargs["symbol"].upper()
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        return Ticker.objects.prefetch_related("snapshots")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["recent_snapshots"] = self.object.snapshots.all()[:12]

        # TODO (Section 7):
        # 1. Expose settings.GOOGLE_MAPS_API_KEY to the template.
        # 2. Compute an OpenStreetMap bounding box from the ticker coordinates
        #    so the fallback iframe has something to show.
        # 3. Update stocks/templates/stocks/ticker_detail.html with the
        #    Google Maps branch, the OSM fallback and the no-coordinates
        #    placeholder.
        return context


# TODO (Section 8): production health check.
# Add a @never_cache view that runs SELECT 1 and returns
# {"status": "ok", "database": "ok"} with HTTP 200, or HTTP 503 when the
# database is unavailable. Wire it up at /healthz/ in config/urls.py.
def healthz(request):  # pragma: no cover - scaffold placeholder
    from django.http import JsonResponse

    return JsonResponse({"status": "todo", "database": "not-checked"})
