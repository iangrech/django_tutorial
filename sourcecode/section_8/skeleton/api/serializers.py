"""DRF serializers for the read-only DjangoFinSim API."""
from rest_framework import serializers

from stocks.models import PriceSnapshot, Ticker


class TickerSerializer(serializers.ModelSerializer):
    latest_price = serializers.DecimalField(
        max_digits=12, decimal_places=2, read_only=True, allow_null=True
    )

    class Meta:
        model = Ticker
        fields = [
            "id",
            "symbol",
            "name",
            "hq_name",
            "hq_address",
            "latitude",
            "longitude",
            "latest_price",
        ]


class PriceSnapshotSerializer(serializers.ModelSerializer):
    ticker = serializers.SlugRelatedField(slug_field="symbol", read_only=True)

    class Meta:
        model = PriceSnapshot
        fields = ["id", "ticker", "price", "observed_at", "source"]
