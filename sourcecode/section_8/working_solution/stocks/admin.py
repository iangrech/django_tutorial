from django.contrib import admin

from .models import PriceSnapshot, Ticker


@admin.register(Ticker)
class TickerAdmin(admin.ModelAdmin):
    list_display = ("symbol", "name", "hq_name", "latitude", "longitude")
    search_fields = ("symbol", "name", "hq_name", "hq_address")
    ordering = ("symbol",)


@admin.register(PriceSnapshot)
class PriceSnapshotAdmin(admin.ModelAdmin):
    list_display = ("ticker", "price", "observed_at", "source")
    list_filter = ("source", "ticker")
    date_hierarchy = "observed_at"
    ordering = ("-observed_at",)
