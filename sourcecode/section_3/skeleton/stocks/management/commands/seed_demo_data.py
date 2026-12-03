"""Skeleton seed command.

TODO: implement this command to create AAPL, MSFT, GOOGL, AMZN, and TSLA and
seed deterministic demo price history.
"""

from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "TODO: seed five demo tickers with price history."

    def handle(self, *args, **options):
        raise CommandError("TODO: implement seed_demo_data")
