"""Server-rendered pages backed by the Django ORM."""

from django.db.models import OuterRef, Subquery
from django.shortcuts import get_object_or_404, redirect, render

from .models import PriceSnapshot, Ticker


def home(request):
    """Landing page with a ticker dropdown and the latest stored price."""
    if request.GET.get("symbol"):
        return redirect("stocks:detail", symbol=request.GET["symbol"].strip().upper())

    latest = PriceSnapshot.objects.filter(ticker=OuterRef("pk")).order_by("-observed_at")
    tickers = Ticker.objects.annotate(
        latest_price=Subquery(latest.values("price")[:1]),
        latest_observed_at=Subquery(latest.values("observed_at")[:1]),
    )
    return render(request, "stocks/home.html", {"tickers": tickers})


def ticker_detail(request, symbol):
    """Price history for one ticker, using a plain server-side ORM query."""
    ticker = get_object_or_404(Ticker, symbol__iexact=symbol.strip())

    try:
        limit = int(request.GET.get("limit", 30))
    except (TypeError, ValueError):
        limit = 30
    limit = max(1, min(limit, 200))

    prices = ticker.prices.all()[:limit]
    return render(
        request,
        "stocks/detail.html",
        {"ticker": ticker, "prices": prices, "limit": limit},
    )
