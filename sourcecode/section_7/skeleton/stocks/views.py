"""Section 7 scaffold views.

The stock dashboard, login/registration, chart page, and route structure are
already wired. Chart rendering, alert persistence/actions, and email sending
are TODO challenges. Search for ``TODO`` in this file and the services.
"""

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
    """PNG chart endpoint (chart service is a TODO challenge)."""

    ticker = get_object_or_404(Ticker, symbol__iexact=symbol)
    period = normalise_period(request.GET.get("period"))
    snapshots = ticker.prices.filter(
        observed_at__gte=period_start(period)
    ).order_by("observed_at")

    try:
        buffer = render_price_chart(ticker.symbol, snapshots, period=period)
    except NotImplementedError as exc:
        return HttpResponse(
            f"Chart endpoint scaffold\n\n{exc}\n",
            status=501,
            content_type="text/plain",
        )

    response = HttpResponse(buffer.getvalue(), content_type="image/png")
    response["Cache-Control"] = "no-store, max-age=0"
    return response


@login_required
@require_POST
def email_prices(request):
    """TODO: email the latest prices to ``request.user.email``.

    Suggested flow:
    1. ensure the user has an email address;
    2. call ``stocks.services.mailer.send_stock_prices_email(request.user)``;
    3. add a success message or a friendly error message;
    4. redirect back to the stock dashboard.

    Keep the POST-only and login-required decorators: this action changes
    state and sends mail.
    """

    messages.info(
        request,
        "TODO: the email-prices service is not implemented yet. "
        "See stocks/services/mailer.py.",
    )
    return redirect("stock_list")


@login_required
def alert_list(request):
    """List alerts; TODO: persist a newly submitted alert."""

    if request.method == "POST":
        form = PriceAlertForm(request.POST)
        if form.is_valid():
            # TODO: form.save(commit=False) -> set user=request.user -> save()
            # then redirect to the alert list with a success message.
            messages.info(
                request,
                "TODO: saving price alerts is not implemented yet.",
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
    """Delete an alert. TODO: call ``alert.delete()`` after the owner check."""

    alert = get_object_or_404(PriceAlert, pk=pk, user=request.user)
    # TODO: delete the alert and add a success message.
    messages.info(
        request,
        f"TODO: deleting the {alert.ticker.symbol} alert is not implemented yet.",
    )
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
