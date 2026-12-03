"""Email services for stock-price summaries and price alerts."""

from datetime import datetime

from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone

from stocks.models import Ticker


class MailerError(Exception):
    """Raised when an email cannot be prepared or delivered."""


def _money(value) -> str:
    return f"${value:,.2f}"


def _recipient(user) -> str:
    email = (user.email or "").strip()
    if not email:
        raise MailerError("Your account does not have an email address.")
    return email


def send_stock_prices_email(user, tickers=None) -> int:
    """Email the latest stored price for each ticker to ``user``.

    Returns the number of rows included.  Prices come from the database so the
    web request stays fast; run ``fetch_prices`` first for fresh quotes.
    """

    recipient = _recipient(user)
    queryset = tickers if tickers is not None else Ticker.objects.all()
    lines = []
    for ticker in queryset.order_by("symbol"):
        latest = ticker.prices.first()
        if latest is None:
            lines.append(f"{ticker.symbol:<8} {ticker.name:<28} no price data")
            continue
        observed = timezone.localtime(latest.observed_at).strftime(
            "%Y-%m-%d %H:%M %Z"
        )
        lines.append(
            f"{ticker.symbol:<8} {ticker.name:<28} "
            f"{_money(latest.price):>12}  ({observed}, {latest.source})"
        )

    if not lines:
        lines = ["No tickers are being tracked yet."]
    generated_at = timezone.localtime().strftime("%Y-%m-%d %H:%M %Z")
    body = "\n".join(
        [
            "Latest stock prices",
            "===================",
            "",
            *lines,
            "",
            f"Generated at {generated_at}.",
            "Prices are for learning and are not investment advice.",
        ]
    )
    sent = send_mail(
        subject="Latest stock prices",
        message=body,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[recipient],
        fail_silently=False,
    )
    if sent != 1:
        raise MailerError("The email backend did not accept the message.")
    return len(lines)


def send_price_alert_email(alert, quote) -> None:
    """Send a plain-text notification for a triggered :class:`PriceAlert`."""

    recipient = _recipient(alert.user)
    price = quote["price"]
    observed_at = quote.get("observed_at") or timezone.now()
    if isinstance(observed_at, datetime):
        observed_text = timezone.localtime(observed_at).strftime(
            "%Y-%m-%d %H:%M %Z"
        )
    else:
        observed_text = str(observed_at)

    direction_text = (
        "above" if alert.direction == alert.DIRECTION_ABOVE else "below"
    )
    body = "\n".join(
        [
            f"Price alert triggered for {alert.ticker.symbol}",
            "=" * 46,
            f"Ticker: {alert.ticker.symbol} ({alert.ticker.name})",
            f"Current price: {_money(price)}",
            f"Threshold: {_money(alert.threshold)}",
            f"Direction: {alert.get_direction_display().lower()} the threshold",
            f"Threshold crossed: {direction_text} {_money(alert.threshold)}",
            f"Triggered at: {observed_text}",
            f"Source: {quote.get('source', 'unknown')}",
            "",
            "You can manage your alerts at /alerts/.",
            "Prices are for learning and are not investment advice.",
        ]
    )
    sent = send_mail(
        subject=(
            f"[Stock Alert] {alert.ticker.symbol} "
            f"{direction_text} {_money(alert.threshold)}"
        ),
        message=body,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[recipient],
        fail_silently=False,
    )
    if sent != 1:
        raise MailerError("The email backend did not accept the alert message.")
