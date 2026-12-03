from django.contrib import admin, messages
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import PriceSnapshot, Ticker

User = get_user_model()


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


@admin.action(description="Block selected users (set inactive)")
def block_selected_users(modeladmin, request, queryset):
    targets = queryset.exclude(pk=request.user.pk)
    if not request.user.is_superuser:
        targets = targets.exclude(is_superuser=True).exclude(is_staff=True)
    count = targets.update(is_active=False)
    modeladmin.message_user(
        request,
        f"Blocked {count} user(s). Existing sessions are logged out on their next request.",
        messages.SUCCESS,
    )


@admin.action(description="Unblock selected users (set active)")
def unblock_selected_users(modeladmin, request, queryset):
    targets = queryset
    if not request.user.is_superuser:
        targets = targets.exclude(is_superuser=True)
    count = targets.update(is_active=True)
    modeladmin.message_user(request, f"Unblocked {count} user(s).", messages.SUCCESS)


try:
    admin.site.unregister(User)
except admin.sites.NotRegistered:
    pass


@admin.register(User)
class CustomUserAdmin(BaseUserAdmin):
    list_display = ("username", "email", "is_staff", "is_active", "last_login", "date_joined")
    list_filter = ("is_staff", "is_superuser", "is_active", "groups")
    search_fields = ("username", "first_name", "last_name", "email")
    actions = (block_selected_users, unblock_selected_users)
