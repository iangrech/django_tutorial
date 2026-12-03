from django.contrib import admin

from .models import PriceSnapshot, Ticker


@admin.register(Ticker)
class TickerAdmin(admin.ModelAdmin):
    list_display = ("symbol", "name", "created_at")
    search_fields = ("symbol", "name")
    readonly_fields = ("created_at",)


@admin.register(PriceSnapshot)
class PriceSnapshotAdmin(admin.ModelAdmin):
    list_display = ("ticker", "price", "observed_at", "source")
    list_filter = ("source",)
    search_fields = ("ticker__symbol", "ticker__name")
    date_hierarchy = "observed_at"
    autocomplete_fields = ("ticker",)
