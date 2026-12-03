"""Serializers for the read-only stocks API."""

from rest_framework import serializers

from stocks.models import PriceSnapshot, Ticker


class TickerSerializer(serializers.ModelSerializer):
    latest_price = serializers.DecimalField(
        max_digits=12, decimal_places=4, read_only=True, allow_null=True
    )

    class Meta:
        model = Ticker
        fields = ("id", "symbol", "name", "created_at", "latest_price")


class PriceSnapshotSerializer(serializers.ModelSerializer):
    class Meta:
        model = PriceSnapshot
        fields = ("id", "price", "observed_at", "source")


class QuoteSerializer(serializers.Serializer):
    """Normalises Yahoo and demo quote dictionaries into one API shape."""

    symbol = serializers.CharField()
    name = serializers.CharField(required=False, allow_blank=True)
    price = serializers.DecimalField(max_digits=12, decimal_places=4)
    currency = serializers.CharField(default="USD")
    observed_at = serializers.DateTimeField()
    source = serializers.CharField()
    is_demo = serializers.BooleanField(default=False)
    note = serializers.CharField(required=False, allow_blank=True)
