"""Section 7 scaffold: implement the alert-checking command.

TODO:
- loop over active ``PriceAlert`` rows;
- enforce ``settings.ALERT_COOLDOWN_HOURS`` using ``last_triggered_at``;
- call ``get_current_quote`` for each alert's ticker;
- use ``alert.is_crossed_by(price)`` to compare with the threshold;
- call ``send_price_alert_email`` on a crossing and update
  ``last_triggered_at`` only after a successful send;
- catch quote and email failures, report them, and continue;
- print a summary to stdout.

The completed command is in the working_solution project.
"""

from django.core.management.base import BaseCommand

from stocks.models import PriceAlert


class Command(BaseCommand):
    help = "Scaffold for checking active price alerts (not implemented yet)."

    def handle(self, *args, **options):
        active_count = PriceAlert.objects.filter(active=True).count()
        self.stdout.write(
            self.style.WARNING(
                "check_alerts scaffold: no emails will be sent. "
                f"There are {active_count} active alert(s). "
                "Implement this command in stocks/management/commands/check_alerts.py."
            )
        )
