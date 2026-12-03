"""HTML views, account registration, alerts, and the PNG chart endpoint."""

import logging

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import PriceAlertForm, RegisterForm
from .models import PriceAlert, Ticker
from .services.charts import (
    PERIODS,
    normalise_period,
    period_choices,
    period_start,
    render_price_chart,
)
from .services.mailer import send_stock_prices_email


logger = logging.getLogger(__name__)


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
    context = {
        "stock_rows": rows,
        "user_has_email": bool(request.user.email),
        "active_alert_count": request.user.price_alerts.filter(active=True).count(),
    }
    return render(request, "stocks/stock_list.html", context)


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

    buffer = render_price_chart(ticker.symbol, snapshots, period=period)
    response = HttpResponse(buffer.getvalue(), content_type="image/png")
    response["Cache-Control"] = "no-store, max-age=0"
    return response


@login_required
@require_POST
def email_prices(request):
    """Email the signed-in user the latest stored price for every ticker."""

    if not request.user.email:
        messages.error(
            request,
            "Add an email address to your account before requesting prices.",
        )
        return redirect("stock_list")

    try:
        row_count = send_stock_prices_email(request.user)
    except Exception as exc:
        # Provider outages, SMTP authentication errors, and bad addresses all
        # end up here.  Never show raw exception details to the browser.
        logger.warning(
            "Could not email stock prices to user %s: %s", request.user.pk, exc
        )
        messages.error(
            request,
            f"We could not send the email ({exc.__class__.__name__}). "
            "Please try again later.",
        )
    else:
        messages.success(
            request,
            f"Stock prices were emailed to {request.user.email} "
            f"({row_count} row{'s' if row_count != 1 else ''}).",
        )
    return redirect("stock_list")


@login_required
def alert_list(request):
    """List the user's alerts and handle the create-alert form."""

    if request.method == "POST":
        form = PriceAlertForm(request.POST)
        if form.is_valid():
            alert = form.save(commit=False)
            alert.user = request.user
            alert.save()
            messages.success(
                request,
                f"Alert created for {alert.ticker.symbol} "
                f"({alert.get_direction_display().lower()} "
                f"${alert.threshold:,.2f}).",
            )
            return redirect("alert_list")
        messages.error(request, "Please correct the errors below.")
    else:
        form = PriceAlertForm()

    alerts = request.user.price_alerts.select_related("ticker")
    return render(
        request,
        "stocks/alerts.html",
        {"alerts": alerts, "form": form, "has_email": bool(request.user.email)},
    )


@login_required
@require_POST
def alert_delete(request, pk):
    """Delete one of the signed-in user's alerts (POST only)."""

    alert = get_object_or_404(PriceAlert, pk=pk, user=request.user)
    symbol = alert.ticker.symbol
    alert.delete()
    messages.success(request, f"Alert for {symbol} deleted.")
    return redirect("alert_list")


def register(request):
    """Public registration; email is required for alert delivery."""

    if request.user.is_authenticated:
        return redirect("stock_list")

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(
                request, "Your account is ready. Create your first price alert!"
            )
            return redirect("stock_list")
    else:
        form = RegisterForm()

    return render(request, "stocks/register.html", {"form": form})
