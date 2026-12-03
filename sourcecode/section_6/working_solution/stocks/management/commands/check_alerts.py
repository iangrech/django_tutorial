"""Check active price alerts and send an email when a threshold is crossed.

Run manually from a terminal or schedule it, for example:

    python manage.py check_alerts
    python manage.py check_alerts --dry-run
"""

from datetime import timedelta
from decimal import Decimal, InvalidOperation

from django.conf import settings
from django.core.management.base import BaseCommand
from django.utils import timezone

from stocks.models import PriceAlert
from stocks.services.finance import get_current_quote
from stocks.services.mailer import send_price_alert_email


class Command(BaseCommand):
    help = "Fetch quotes for active alerts and email users when thresholds are met."

    def add_arguments(self, parser):
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Report which alerts would fire without sending email or updating cooldowns.",
        )

    def handle(self, *args, **options):
        dry_run = options["dry_run"]
        now = timezone.now()
        cooldown = timedelta(hours=settings.ALERT_COOLDOWN_HOURS)
        alerts = list(
            PriceAlert.objects.filter(active=True)
            .select_related("user", "ticker")
            .order_by("id")
        )

        if not alerts:
            self.stdout.write("No active price alerts to check.")
            return

        sent_count = 0
        skipped_cooldown = 0
        not_crossed = 0
        failures = 0

        for alert in alerts:
            if (
                alert.last_triggered_at is not None
                and now - alert.last_triggered_at < cooldown
            ):
                skipped_cooldown += 1
                self.stdout.write(
                    f"Skipping alert #{alert.pk} ({alert.ticker.symbol}): "
                    "still in the cooldown window."
                )
                continue

            try:
                quote = get_current_quote(alert.ticker.symbol)
                price = Decimal(str(quote["price"]))
            except (InvalidOperation, KeyError, TypeError) as exc:
                failures += 1
                self.stdout.write(
                    self.style.WARNING(
                        f"Failed to read a quote for {alert.ticker.symbol}: {exc}"
                    )
                )
                continue
            except Exception as exc:
                failures += 1
                self.stdout.write(
                    self.style.WARNING(
                        f"Failed to fetch a quote for {alert.ticker.symbol}: {exc}"
                    )
                )
                continue

            if not alert.is_crossed_by(price):
                not_crossed += 1
                continue

            if dry_run:
                self.stdout.write(
                    f"[dry-run] Alert #{alert.pk} would email {alert.user.email}: "
                    f"{alert.ticker.symbol} at {price} "
                    f"({alert.get_direction_display().lower()} {alert.threshold})."
                )
                continue

            try:
                send_price_alert_email(alert, quote)
            except Exception as exc:
                failures += 1
                self.stdout.write(
                    self.style.WARNING(
                        f"Failed to send alert #{alert.pk} for "
                        f"{alert.ticker.symbol} to {alert.user.email}: {exc}"
                    )
                )
                continue

            alert.last_triggered_at = now
            alert.save(update_fields=["last_triggered_at"])
            sent_count += 1
            self.stdout.write(
                self.style.SUCCESS(
                    f"Sent alert #{alert.pk}: {alert.ticker.symbol} at {price} "
                    f"to {alert.user.email}."
                )
            )

        summary = (
            f"Checked {len(alerts)} alert(s): sent {sent_count}, "
            f"cooldown-skipped {skipped_cooldown}, not crossed {not_crossed}, "
            f"failures {failures}."
        )
        if dry_run:
            summary = f"[dry-run] {summary}"
        self.stdout.write(summary)
        if failures:
            self.stdout.write(
                self.style.WARNING(
                    "Some alerts could not be processed; see errors above."
                )
            )
