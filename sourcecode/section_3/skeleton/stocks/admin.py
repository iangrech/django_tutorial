from django.contrib import admin

from .models import PriceSnapshot, Ticker

# TODO: register both models with a custom ModelAdmin.
# Suggested: list_display, search_fields, list_filter, date_hierarchy, actions.
admin.site.register(Ticker)
admin.site.register(PriceSnapshot)
