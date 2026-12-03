"""Skeleton fetch command.

TODO:
- Accept positional symbols and/or a comma-separated ``--tickers`` option.
- Fetch quotes, create/update Ticker rows, and upsert PriceSnapshot rows by
  (ticker, observed_at) so repeating the command does not duplicate data.
"""

from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "TODO: fetch and store current quotes."

    def add_arguments(self, parser):
        parser.add_argument("symbols", nargs="*", help="Ticker symbols.")
        parser.add_argument("--tickers", dest="ticker_option", help="Comma-separated symbols.")

    def handle(self, *args, **options):
        raise CommandError("TODO: implement fetch_prices")
