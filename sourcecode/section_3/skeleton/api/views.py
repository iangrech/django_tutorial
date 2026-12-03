"""Skeleton API endpoints.

TODO:
- TickerListView: list tickers with an optional latest price.
- price_history: look up a ticker, validate the 1–500 ``limit``, newest first.
- quote: call stocks.services.finance.fetch_quote and serialize the result.
- Add drf-spectacular decorators and API tests.

The URLs in api/urls.py already point at these placeholders.
"""

from rest_framework import generics, status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from stocks.models import PriceSnapshot, Ticker
from stocks.services.finance import FinanceError, fetch_quote

from .serializers import PriceSnapshotSerializer, TickerSerializer


class TickerListView(generics.ListAPIView):
    queryset = Ticker.objects.all()
    serializer_class = TickerSerializer


@api_view(["GET"])
def price_history(request, symbol):
    # TODO: replace this placeholder with a real ORM query and limit validation.
    return Response(
        {"detail": "TODO: implement price history"},
        status=status.HTTP_501_NOT_IMPLEMENTED,
    )


@api_view(["GET"])
def quote(request, symbol):
    # TODO: serialise a quote and handle FinanceError with HTTP 400.
    try:
        data = fetch_quote(symbol)
    except (FinanceError, NotImplementedError):
        return Response(
            {"detail": "TODO: implement quote"},
            status=status.HTTP_501_NOT_IMPLEMENTED,
        )
    return Response(data)
