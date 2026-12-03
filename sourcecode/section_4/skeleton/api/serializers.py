"""Skeleton: fill in the API serializers.

TODO:
- TickerSerializer: id, symbol, name, created_at, and optionally latest_price.
- PriceSnapshotSerializer: id, price, observed_at, source.
- QuoteSerializer for the dict returned by the finance service.
"""

from rest_framework import serializers

from stocks.models import PriceSnapshot, Ticker


class TickerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ticker
        fields = ("id", "symbol", "name")


class PriceSnapshotSerializer(serializers.ModelSerializer):
    class Meta:
        model = PriceSnapshot
        fields = ("id", "price", "observed_at", "source")
