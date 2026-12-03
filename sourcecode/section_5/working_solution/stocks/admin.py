from django.contrib import admin

from .models import PriceSnapshot, Ticker


class PriceSnapshotInline(admin.TabularInline):
    model = PriceSnapshot
    extra = 0
    fields = ("price", "observed_at", "source")
    ordering = ("-observed_at",)
    readonly_fields = ("observed_at",)


@admin.register(Ticker)
class TickerAdmin(admin.ModelAdmin):
    list_display = ("symbol", "name")
    search_fields = ("symbol", "name")
    ordering = ("symbol",)
    inlines = [PriceSnapshotInline]


@admin.register(PriceSnapshot)
class PriceSnapshotAdmin(admin.ModelAdmin):
    list_display = ("ticker", "price", "observed_at", "source")
    list_filter = ("source", "ticker")
    search_fields = ("ticker__symbol", "ticker__name")
    date_hierarchy = "observed_at"
    ordering = ("-observed_at",)
