"""Read-only JSON API and the drf-spectacular documentation endpoints."""

from django.shortcuts import get_object_or_404
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import generics
from rest_framework.response import Response
from rest_framework.views import APIView

from stocks.models import PriceSnapshot, Ticker
from stocks.services.charts import PERIODS, normalise_period, period_start

from .serializers import PriceSnapshotSerializer, TickerSerializer


class ApiRootView(APIView):
    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self, request):
        return Response(
            {
                "tickers": request.build_absolute_uri("tickers/"),
                "docs": request.build_absolute_uri("docs/"),
            }
        )


@extend_schema(tags=["tickers"])
class TickerListAPIView(generics.ListAPIView):
    """List every tracked ticker with its latest price."""

    queryset = Ticker.objects.all().prefetch_related("prices")
    serializer_class = TickerSerializer


@extend_schema(tags=["tickers"])
class TickerDetailAPIView(generics.RetrieveAPIView):
    """Retrieve one ticker by symbol (case-insensitive)."""

    serializer_class = TickerSerializer
    lookup_field = "symbol"

    def get_object(self):
        return get_object_or_404(
            Ticker.objects.prefetch_related("prices"),
            symbol__iexact=self.kwargs["symbol"],
        )


@extend_schema(
    tags=["prices"],
    parameters=[
        OpenApiParameter(
            "period",
            OpenApiTypes.STR,
            enum=list(PERIODS.keys()),
            description="Optional range: 1d, 1w, 1m, or 1y.",
        )
    ],
)
class PriceHistoryAPIView(generics.ListAPIView):
    """Recent price snapshots for one ticker, newest first."""

    serializer_class = PriceSnapshotSerializer

    def get_queryset(self):
        ticker = get_object_or_404(
            Ticker, symbol__iexact=self.kwargs["symbol"]
        )
        queryset = PriceSnapshot.objects.filter(ticker=ticker).order_by(
            "-observed_at"
        )
        requested_period = self.request.query_params.get("period")
        if requested_period:
            period = normalise_period(requested_period)
            queryset = queryset.filter(observed_at__gte=period_start(period))
        return queryset[:500]
