"""HTML views and the PNG chart endpoint for stock pages."""

from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, render

from .models import Ticker
from .services.charts import (
    PERIODS,
    normalise_period,
    period_choices,
    period_start,
    render_price_chart,
)


@login_required
def stock_list(request):
    """Dashboard showing every tracked ticker and its latest price."""

    rows = []
    for ticker in Ticker.objects.all():
        latest = ticker.prices.first()
        rows.append(
            {
                "ticker": ticker,
                "latest": latest,
                "snapshot_count": ticker.prices.count(),
            }
        )
    return render(request, "stocks/stock_list.html", {"stock_rows": rows})


@login_required
def stock_detail(request, symbol):
    """Price history page with range controls, chart, and a data table."""

    ticker = get_object_or_404(Ticker, symbol__iexact=symbol)
    period = normalise_period(request.GET.get("period"))
    snapshots = list(
        ticker.prices.filter(observed_at__gte=period_start(period)).order_by(
            "-observed_at"
        )
    )
    context = {
        "ticker": ticker,
        "period": period,
        "period_label": PERIODS[period]["label"],
        "period_choices": period_choices(period),
        "snapshots": snapshots,
        "has_data": bool(snapshots),
        "latest": snapshots[0] if snapshots else None,
    }
    return render(request, "stocks/stock_detail.html", context)


@login_required
def chart_png(request, symbol):
    """Render the selected price range as a server-generated PNG."""

    ticker = get_object_or_404(Ticker, symbol__iexact=symbol)
    period = normalise_period(request.GET.get("period"))
    snapshots = ticker.prices.filter(
        observed_at__gte=period_start(period)
    ).order_by("observed_at")

    try:
        buffer = render_price_chart(ticker.symbol, snapshots, period=period)
    except NotImplementedError as exc:
        # TODO: remove this fallback once the chart challenge is implemented.
        return HttpResponse(
            f"Chart endpoint scaffold\n\n{exc}\n",
            status=501,
            content_type="text/plain",
        )

    response = HttpResponse(buffer.getvalue(), content_type="image/png")
    response["Cache-Control"] = "no-store, max-age=0"
    return response
