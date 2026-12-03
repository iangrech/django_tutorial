"""Skeleton page views.

TODO:
- Annotate the home queryset with each ticker's latest price.
- Clamp the detail ``limit`` query parameter (for example 1–200).
- Add tests for both pages, including the 404 path.
"""

from django.shortcuts import get_object_or_404, render

from .models import Ticker


def home(request):
    tickers = Ticker.objects.all()
    return render(request, "stocks/home.html", {"tickers": tickers})


def ticker_detail(request, symbol):
    ticker = get_object_or_404(Ticker, symbol__iexact=symbol)
    prices = ticker.prices.all()[:30]
    return render(request, "stocks/detail.html", {"ticker": ticker, "prices": prices})
