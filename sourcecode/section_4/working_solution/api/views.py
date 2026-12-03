"""Read-only DRF endpoints for tickers, stored history, and live quotes."""

from django.db.models import OuterRef, Subquery
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import generics, status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from stocks.models import PriceSnapshot, Ticker
from stocks.services.finance import FinanceError, fetch_quote

from .serializers import PriceSnapshotSerializer, QuoteSerializer, TickerSerializer


class TickerListView(generics.ListAPIView):
    """GET /api/tickers/ — every ticker plus its most recent stored price."""

    serializer_class = TickerSerializer

    def get_queryset(self):
        latest = PriceSnapshot.objects.filter(ticker=OuterRef("pk")).order_by("-observed_at")
        return Ticker.objects.annotate(latest_price=Subquery(latest.values("price")[:1]))

    @extend_schema(summary="List tracked tickers", responses=TickerSerializer(many=True))
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


@extend_schema(
    summary="Stored price history for a symbol",
    parameters=[
        OpenApiParameter(
            "symbol",
            description="Ticker symbol, e.g. AAPL.",
            required=True,
            type=str,
            location=OpenApiParameter.PATH,
        ),
        OpenApiParameter(
            "limit",
            description="Maximum snapshots to return (1–500, default 30).",
            required=False,
            type=int,
            location=OpenApiParameter.QUERY,
        ),
    ],
    responses=PriceSnapshotSerializer(many=True),
)
@api_view(["GET"])
def price_history(request, symbol):
    ticker = get_object_or_404(Ticker, symbol__iexact=symbol.strip())

    raw_limit = request.query_params.get("limit", "30")
    try:
        limit = int(raw_limit)
    except (TypeError, ValueError):
        return Response(
            {"limit": "Must be an integer between 1 and 500."},
            status=status.HTTP_400_BAD_REQUEST,
        )
    if not 1 <= limit <= 500:
        return Response(
            {"limit": "Must be an integer between 1 and 500."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    snapshots = ticker.prices.all()[:limit]
    serializer = PriceSnapshotSerializer(snapshots, many=True)
    return Response(serializer.data)


@extend_schema(
    summary="Current quote for a symbol",
    description=(
        "Fetches a live Yahoo Finance quote. If Yahoo is unavailable, returns "
        "deterministic demo data with `is_demo=true` and `source='demo'`."
    ),
    responses=QuoteSerializer,
)
@api_view(["GET"])
def quote(request, symbol):
    try:
        data = fetch_quote(symbol)
    except FinanceError as exc:
        return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(QuoteSerializer(data).data)
