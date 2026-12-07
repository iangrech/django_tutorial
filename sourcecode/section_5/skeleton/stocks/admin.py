from django.contrib import admin

from .models import LocalePreference, PriceSnapshot, Ticker


@admin.register(Ticker)
class TickerAdmin(admin.ModelAdmin):
    list_display = ("symbol", "name", "created_at")
    search_fields = ("symbol", "name")


@admin.register(PriceSnapshot)
class PriceSnapshotAdmin(admin.ModelAdmin):
    list_display = ("ticker", "price_usd", "observed_at", "source")
    list_filter = ("source",)
    date_hierarchy = "observed_at"


@admin.register(LocalePreference)
class LocalePreferenceAdmin(admin.ModelAdmin):
    list_display = ("user", "region", "time_zone", "updated_at")
    list_filter = ("region", "time_zone")
