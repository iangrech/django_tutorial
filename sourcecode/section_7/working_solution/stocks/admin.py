from django.contrib import admin

from .models import PriceAlert, PriceSnapshot, Ticker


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


@admin.register(PriceAlert)
class PriceAlertAdmin(admin.ModelAdmin):
    """Staff see every user's alerts here (valuable for support/debugging)."""

    list_display = (
        "user",
        "ticker",
        "direction",
        "threshold",
        "active",
        "last_triggered_at",
        "created_at",
    )
    list_filter = ("direction", "active", "ticker")
    search_fields = ("user__username", "user__email", "ticker__symbol")
    readonly_fields = ("created_at", "last_triggered_at")
    date_hierarchy = "created_at"
    ordering = ("-created_at",)
