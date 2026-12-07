"""Small JSON API that respects Accept-Language and a region query parameter."""
from django.shortcuts import get_object_or_404
from django.utils import translation
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import serializers

from stocks.models import PriceSnapshot, Region, Ticker
from stocks.services.formatting import (
    currency_for,
    display_price,
    format_observed_at,
    preference_for,
)

SUPPORTED_LANGUAGES = {"en", "it"}


class LocalisedPriceSerializer(serializers.Serializer):
    symbol = serializers.CharField()
    name = serializers.CharField()
    price = serializers.CharField()
    price_usd = serializers.DecimalField(max_digits=12, decimal_places=4)
    currency = serializers.CharField()
    observed_at = serializers.CharField()
    language = serializers.CharField()
    region = serializers.CharField()
    time_zone = serializers.CharField()


@extend_schema(
    summary="Latest stored price in the requested locale and region",
    parameters=[
        OpenApiParameter("region", str, OpenApiParameter.QUERY, required=False,
                         description="US, EU or UK. Defaults to the account preference or EU."),
        OpenApiParameter("lang", str, OpenApiParameter.QUERY, required=False,
                         description="en or it. Defaults to Accept-Language."),
    ],
    responses=LocalisedPriceSerializer,
)
@api_view(["GET"])
def localised_price(request, symbol):
    ticker = get_object_or_404(Ticker, symbol__iexact=symbol)
    snapshot = ticker.prices.first()
    if snapshot is None:
        return Response({"detail": "No price data."}, status=404)

    region = request.query_params.get("region", "").upper()
    if region and region not in Region.values:
        return Response({"region": "Use US, EU or UK."}, status=400)

    if request.user.is_authenticated:
        preference = preference_for(request.user)
        if not region:
            region = preference.region
        zone_name = preference.time_zone
    else:
        region = region or Region.EU
        zone_name = "Europe/Malta"

    requested_language = request.query_params.get("lang")
    language = requested_language or getattr(request, "LANGUAGE_CODE", None) or "en"
    language = language.split("-")[0].lower()
    if language not in SUPPORTED_LANGUAGES:
        language = "en"

    with translation.override(language):
        payload = {
            "symbol": ticker.symbol,
            "name": ticker.name,
            "price": display_price(snapshot.price_usd, currency_for(region), language),
            "price_usd": str(snapshot.price_usd),
            "currency": currency_for(region),
            "observed_at": format_observed_at(snapshot.observed_at, zone_name, language),
            "language": language,
            "region": region,
            "time_zone": zone_name,
        }
    return Response(payload)


@api_view(["GET"])
def health(request):
    return Response({"status": "ok"})
