"""Activate the signed-in user's preferred time zone for each request."""
from django.utils import timezone

from .services.formatting import preference_for


class UserTimeZoneMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        activated = False
        if getattr(request, "user", None) and request.user.is_authenticated:
            pref = preference_for(request.user)
            timezone.activate(pref.time_zone)
            activated = True
        try:
            return self.get_response(request)
        finally:
            if activated:
                timezone.deactivate()
