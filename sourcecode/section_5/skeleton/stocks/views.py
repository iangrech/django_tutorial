"""Language-prefixed HTML views — SKELETON.

The routes and page shapes are wired. TODO: finish the locale-aware context,
the language preference flow and the translated flash messages.
"""
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import translation
from django.utils.translation import gettext as _

from .forms import LocalePreferenceForm
from .models import Ticker
from .services.formatting import (
    currency_for,
    preference_for,
    price_row,
)


@login_required
def dashboard(request):
    preference = preference_for(request.user)
    rows = []
    for ticker in Ticker.objects.all():
        latest = ticker.prices.first()
        rows.append(
            {
                "ticker": ticker,
                "latest": price_row(latest, preference) if latest else None,
            }
        )
    return render(
        request,
        "stocks/dashboard.html",
        {
            "rows": rows,
            "preference": preference,
            "region_label": preference.get_region_display(),
            "currency": currency_for(preference.region),
        },
    )


@login_required
def ticker_detail(request, symbol):
    ticker = get_object_or_404(Ticker, symbol__iexact=symbol)
    preference = preference_for(request.user)
    snapshots = [price_row(snapshot, preference) for snapshot in ticker.prices.all()[:30]]
    return render(
        request,
        "stocks/detail.html",
        {
            "ticker": ticker,
            "preference": preference,
            "snapshots": snapshots,
            "region_label": preference.get_region_display(),
            "currency": currency_for(preference.region),
        },
    )


@login_required
def preferences(request):
    preference = preference_for(request.user)
    if request.method == "POST":
        form = LocalePreferenceForm(request.POST, instance=preference)
        if form.is_valid():
            form.save()
            language = form.cleaned_data["language"]
            translation.activate(language)
            response = redirect(f"/{language}/")
            response.set_cookie(settings.LANGUAGE_COOKIE_NAME, language)
            messages.success(request, _("Preferences saved."))
            return response
        messages.error(request, _("Please correct the highlighted fields."))
    else:
        form = LocalePreferenceForm(
            instance=preference,
            initial={"language": translation.get_language() or "en"},
        )
    return render(
        request,
        "stocks/preferences.html",
        {"form": form, "preference": preference},
    )

