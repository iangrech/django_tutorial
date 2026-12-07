"""Section 7 scaffold: implement outgoing email services here.

TODO (learning exercise):
- ``send_stock_prices_email``: build a plain-text list of the latest stored
  price per ticker and call Django's ``send_mail``.
- ``send_price_alert_email``: include the ticker, price, threshold, direction,
  and timestamp in a plain-text message to ``alert.user.email``.

Use ``settings.DEFAULT_FROM_EMAIL`` and raise a clear error when the user has
no email or the backend rejects the message. The completed implementation is
in the working_solution project.
"""

from django.conf import settings
from django.core.mail import send_mail


class MailerError(Exception):
    """Raised when an email cannot be prepared or delivered."""


def send_stock_prices_email(user, tickers=None) -> int:
    """TODO: email the latest prices to ``user``; return the row count."""

    raise NotImplementedError(
        "Implement send_stock_prices_email in stocks/services/mailer.py"
    )


def send_price_alert_email(alert, quote) -> None:
    """TODO: email a triggered price alert to ``alert.user``."""

    raise NotImplementedError(
        "Implement send_price_alert_email in stocks/services/mailer.py"
    )
