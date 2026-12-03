from django.core.management.base import BaseCommand

from stocks.models import Ticker
from stocks.services.finance import get_price_history, save_price_points


class Command(BaseCommand):
    help = "Fetch price history from Yahoo Finance, with an offline demo fallback."

    def add_arguments(self, parser):
        parser.add_argument(
            "--symbol",
            dest="symbols",
            action="append",
            help="Only fetch this ticker (repeat for multiple symbols).",
        )
        parser.add_argument(
            "--range",
            default="1mo",
            choices=["1d", "5d", "1mo", "3mo", "6mo", "1y", "2y"],
            help="Yahoo chart range to request (default: 1mo).",
        )

    def handle(self, *args, **options):
        tickers = Ticker.objects.all()
        if options["symbols"]:
            requested = [symbol.upper() for symbol in options["symbols"]]
            tickers = tickers.filter(symbol__in=requested)

        if not tickers.exists():
            self.stdout.write(
                self.style.WARNING(
                    "No tickers found. Run: python manage.py seed_demo_data"
                )
            )
            return

        failures = 0
        for ticker in tickers:
            try:
                points = get_price_history(
                    ticker.symbol, range_=options["range"]
                )
                save_price_points(ticker, points)
            except Exception as exc:  # Keep processing the remaining tickers.
                failures += 1
                self.stderr.write(
                    self.style.ERROR(f"{ticker.symbol}: failed to fetch prices: {exc}")
                )
                continue

            source = points[0]["source"] if points else "unknown"
            self.stdout.write(
                f"{ticker.symbol}: stored {len(points)} points "
                f"from {source} (range={options['range']})."
            )

        if failures:
            self.stdout.write(
                self.style.WARNING(f"Finished with {failures} failure(s).")
            )
        else:
            self.stdout.write(self.style.SUCCESS("Price fetch complete."))
