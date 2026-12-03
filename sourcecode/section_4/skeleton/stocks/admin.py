"""Skeleton admin for Section 4.

TODO:
- Keep the ticker/snapshot list filters and search fields.
- Unregister Django's default User admin and register a CustomUserAdmin.
- Add list filters (is_staff, is_active) and custom block/unblock actions.
"""

from django.contrib import admin

from .models import PriceSnapshot, Ticker

admin.site.register(Ticker)
admin.site.register(PriceSnapshot)
