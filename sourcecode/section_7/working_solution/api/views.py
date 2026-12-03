"""Read-only API views plus a self-contained API explorer page."""
import json

from django.shortcuts import render
from drf_spectacular.generators import SchemaGenerator
from rest_framework import filters, viewsets
from rest_framework.permissions import IsAuthenticatedOrReadOnly

from stocks.models import PriceSnapshot, Ticker

from .serializers import PriceSnapshotSerializer, TickerSerializer


class TickerViewSet(viewsets.ReadOnlyModelViewSet):
    """List and retrieve tickers, including headquarters coordinates."""

    queryset = Ticker.objects.prefetch_related("snapshots")
    serializer_class = TickerSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    lookup_field = "symbol"
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["symbol", "name", "hq_name", "hq_address"]
    ordering_fields = ["symbol", "name"]
    ordering = ["symbol"]


class PriceSnapshotViewSet(viewsets.ReadOnlyModelViewSet):
    """Price history. Filter with ``?ticker=AAPL``."""

    serializer_class = PriceSnapshotSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ["observed_at", "price"]
    ordering = ["-observed_at"]

    def get_queryset(self):
        queryset = PriceSnapshot.objects.select_related("ticker")
        symbol = self.request.query_params.get("ticker")
        if symbol:
            queryset = queryset.filter(ticker__symbol=symbol.upper())
        return queryset


def api_docs(request):
    """Render an offline-friendly API explorer from the OpenAPI schema.

    drf-spectacular still owns schema generation; this page simply presents it
    without loading Swagger UI from a CDN. The raw schema is available at
    /api/schema/ for Postman, Insomnia, code generators and Swagger tools.
    """
    # No request object is needed for a public schema, and passing a plain
    # WSGIRequest here upsets drf-spectacular's mock-request handling.
    schema = SchemaGenerator().get_schema(public=True)
    endpoints = []
    for path, methods in schema.get("paths", {}).items():
        for method, operation in methods.items():
            endpoints.append(
                {
                    "path": path,
                    "method": method.upper(),
                    "summary": operation.get("summary") or operation.get("operationId", ""),
                    "description": operation.get("description", ""),
                    "tags": ", ".join(operation.get("tags", [])),
                    "url": path,
                }
            )
    context = {
        "endpoints": endpoints,
        "schema_url": "/api/schema/",
        "schema_json": json.dumps(schema),
        "title": schema.get("info", {}).get("title", "DjangoFinSim API"),
        "version": schema.get("info", {}).get("version", ""),
        "description": schema.get("info", {}).get("description", ""),
    }
    return render(request, "api/docs.html", context)
