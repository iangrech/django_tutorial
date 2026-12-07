"""Locale-aware API — SKELETON.

The route, schema metadata and response shape are in place. Complete the
language negotiation and region/currency conversion.
"""
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework.decorators import api_view
from rest_framework.response import Response

from stocks.models import Region, Ticker


@extend_schema(
    summary="Latest stored price in the requested locale and region",
    parameters=[
        OpenApiParameter("region", str, OpenApiParameter.QUERY, required=False),
        OpenApiParameter("lang", str, OpenApiParameter.QUERY, required=False),
    ],
)
@api_view(["GET"])
def localised_price(request, symbol):
    ticker = get_object_or_404(Ticker, symbol__iexact=symbol)
    snapshot = ticker.prices.first()
    if snapshot is None:
        return Response({"detail": "No price data."}, status=404)
    # TODO: translate the message, honour Accept-Language, convert the price
    # and format the observation time for the requested region/time zone.
    return Response(
        {
            "symbol": ticker.symbol,
            "name": ticker.name,
            "price": f"{snapshot.price_usd:.2f} USD",
            "price_usd": str(snapshot.price_usd),
            "currency": "USD",
            "observed_at": snapshot.observed_at.isoformat(),
            "language": "en",
            "region": Region.EU,
            "time_zone": "UTC",
        }
    )


@api_view(["GET"])
def health(request):
    return Response({"status": "ok"})
