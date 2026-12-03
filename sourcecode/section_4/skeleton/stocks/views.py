"""Skeleton page/auth views.

Section 4 TODO:
- Protect the stock pages with @login_required (or LoginRequiredMixin).
- Implement public registration with UserCreationForm, password validation,
  a success message, and automatic login/redirect.
- Implement the staff-only block/unblock workflow and reject non-staff.
"""

from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, render

from .models import Ticker

User = get_user_model()


def home(request):
    # TODO: add @login_required and annotate the latest stored price.
    tickers = Ticker.objects.all()
    return render(request, "stocks/home.html", {"tickers": tickers})


def ticker_detail(request, symbol):
    # TODO: add @login_required and clamp the history limit.
    ticker = get_object_or_404(Ticker, symbol__iexact=symbol)
    prices = ticker.prices.all()[:30]
    return render(request, "stocks/detail.html", {"ticker": ticker, "prices": prices})


def register(request):
    """Scaffold only: display an empty UserCreationForm."""
    # TODO: process POST, call form.save(), log the user in, show a message.
    form = UserCreationForm()
    return render(request, "registration/register.html", {"form": form})


@login_required
def block_user(request):
    """Scaffold staff page; no account is changed yet."""
    if not request.user.is_staff:
        raise PermissionDenied("Only staff may manage accounts.")
    # TODO: validate a username, block/unblock is_active, and render messages.
    return render(
        request,
        "stocks/block_user.html",
        {"users": User.objects.order_by("username"), "form": None},
    )
