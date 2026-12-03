from rest_framework import serializers

from stocks.models import PriceSnapshot, Ticker


class PriceSnapshotSerializer(serializers.ModelSerializer):
    ticker = serializers.CharField(source="ticker.symbol", read_only=True)

    class Meta:
        model = PriceSnapshot
        fields = ("id", "ticker", "price", "observed_at", "source")


class TickerSerializer(serializers.ModelSerializer):
    latest_price = serializers.SerializerMethodField()
    latest_observed_at = serializers.SerializerMethodField()

    class Meta:
        model = Ticker
        fields = ("symbol", "name", "latest_price", "latest_observed_at")

    def get_latest_price(self, obj):
        latest = obj.prices.first()
        return str(latest.price) if latest else None

    def get_latest_observed_at(self, obj):
        latest = obj.prices.first()
        return latest.observed_at if latest else None
