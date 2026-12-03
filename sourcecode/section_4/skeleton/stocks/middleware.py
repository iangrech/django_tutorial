"""Skeleton middleware — implement deactivation handling here.

TODO:
1. Detect a deactivated user even after Django's AuthenticationMiddleware has
   converted their stale session into AnonymousUser.
2. Call django.contrib.auth.logout(request) to flush the session.
3. Add a warning message for the login page.
4. Register this class after MessageMiddleware in config/settings.py.
"""


class DeactivatedUserLogoutMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # TODO: inspect request.user and request.session["_auth_user_id"].
        return self.get_response(request)
