"""Fetch and store current quotes for one or more tickers.

Examples:
    python manage.py fetch_prices AAPL MSFT
    python manage.py fetch_prices --tickers AAPL,MSFT,TSLA
    python manage.py fetch_prices AAPL --tickers MSFT
"""

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from stocks.models import PriceSnapshot, Ticker
from stocks.services.finance import DEMO_TICKERS, FinanceError, fetch_quote


class Command(BaseCommand):
    help = "Fetch current quotes and save them as PriceSnapshot rows."

    def add_arguments(self, parser):
        parser.add_argument("symbols", nargs="*", help="Ticker symbols, e.g. AAPL MSFT")
        parser.add_argument(
            "--tickers",
            dest="ticker_option",
            help="Comma-separated additional ticker symbols, e.g. AAPL,MSFT.",
        )

    def handle(self, *args, **options):
        requested = list(options["symbols"])
        if options["ticker_option"]:
            requested.extend(
                part.strip() for part in options["ticker_option"].split(",") if part.strip()
            )

        # Preserve order while removing duplicates and normalising case.
        symbols = list(dict.fromkeys(symbol.upper() for symbol in requested if symbol.strip()))
        if not symbols:
            raise CommandError("Provide at least one ticker (positional args or --tickers).")

        saved = 0
        failures = []
        for symbol in symbols:
            try:
                quote = fetch_quote(symbol)
            except FinanceError as exc:
                failures.append(symbol)
                self.stderr.write(self.style.ERROR(f"{symbol}: {exc}"))
                continue

            name = quote.get("name") or DEMO_TICKERS.get(symbol, (f"{symbol}", None))[0]
            with transaction.atomic():
                ticker, _created = Ticker.objects.update_or_create(
                    symbol=quote["symbol"],
                    defaults={"name": name},
                )
                _snapshot, created = PriceSnapshot.objects.update_or_create(
                    ticker=ticker,
                    observed_at=quote["observed_at"],
                    defaults={"price": quote["price"], "source": quote["source"]},
                )
            saved += 1
            action = "Created" if created else "Updated"
            label = "DEMO" if quote.get("is_demo") else quote.get("source", "unknown")
            self.stdout.write(
                f"{action} {ticker.symbol} at {quote['price']} "
                f"({quote['observed_at']:%Y-%m-%d %H:%M %Z}, {label})"
            )

        if failures:
            self.stdout.write(
                self.style.WARNING(
                    f"Saved {saved} quote(s); {len(failures)} failed: {', '.join(failures)}"
                )
            )
        else:
            self.stdout.write(self.style.SUCCESS(f"Saved {saved} quote(s)."))
