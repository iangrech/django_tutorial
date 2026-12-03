"""Server-rendered pages plus registration and staff account management."""

from functools import wraps

from django.contrib import messages
from django.contrib.auth import get_user_model, login
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import OuterRef, Subquery
from django.shortcuts import get_object_or_404, redirect, render

from .forms import BlockUserForm, RegistrationForm
from .models import PriceSnapshot, Ticker

User = get_user_model()


def staff_required(view_func):
    """Allow staff only. Anonymous users are sent to the normal login page."""

    @wraps(view_func)
    def wrapped(request, *args, **kwargs):
        if not request.user.is_staff:
            raise PermissionDenied("Only staff members may manage accounts.")
        return view_func(request, *args, **kwargs)

    return wrapped


@login_required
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


@login_required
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


def register(request):
    """Public registration with UserCreationForm and automatic login."""
    if request.user.is_authenticated:
        return redirect("stocks:home")

    if request.method == "POST":
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(
                request,
                f"Welcome, {user.username}! Your account was created and you are logged in.",
            )
            return redirect("stocks:home")
    else:
        form = RegistrationForm()

    return render(request, "registration/register.html", {"form": form})


@login_required
@staff_required
def block_user(request):
    """Staff-only page to deactivate/reactivate an account by username."""
    action = request.POST.get("action") if request.method == "POST" else None
    form = BlockUserForm(request.POST if request.method == "POST" else None)

    if request.method == "POST":
        if action not in {"block", "unblock"}:
            messages.error(request, "Choose either Block or Unblock.")
        elif form.is_valid():
            target = User.objects.get(username__iexact=form.cleaned_data["username"])
            if target.pk == request.user.pk:
                messages.error(request, "You cannot change your own access here.")
            elif target.is_superuser and not request.user.is_superuser:
                messages.error(request, "Only a superuser can change another superuser.")
            elif target.is_staff and not request.user.is_superuser:
                messages.error(request, "Only a superuser can change another staff account.")
            elif action == "block":
                if target.is_active:
                    target.is_active = False
                    target.save(update_fields=["is_active"])
                    messages.success(
                        request,
                        f"{target.username} has been blocked. Their next request is logged out.",
                    )
                else:
                    messages.info(request, f"{target.username} is already blocked.")
            else:
                if not target.is_active:
                    target.is_active = True
                    target.save(update_fields=["is_active"])
                    messages.success(request, f"{target.username} can log in again.")
                else:
                    messages.info(request, f"{target.username} is already active.")
            return redirect("block-user")

    users = User.objects.order_by("username").values(
        "username", "email", "is_active", "is_staff", "last_login"
    )
    return render(
        request,
        "stocks/block_user.html",
        {"form": form, "users": users},
    )
