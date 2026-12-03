"""Middleware that ends sessions for accounts deactivated mid-session.

Django's ModelBackend already refuses to authenticate inactive users, so after
an account is deactivated request.user becomes AnonymousUser even though the
old session still has an ``_auth_user_id``. This middleware notices that stale
reference, flushes the session, and leaves a clear warning for the login page.
"""

import logging

from django.contrib import messages
from django.contrib.auth import get_user_model, logout

logger = logging.getLogger(__name__)


class DeactivatedUserLogoutMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        self._logout_if_deactivated(request)
        return self.get_response(request)

    def _logout_if_deactivated(self, request):
        user = getattr(request, "user", None)
        session = getattr(request, "session", None)
        if user is None or session is None:
            return

        # Defensive case: a custom auth backend handed us an inactive user.
        if user.is_authenticated and not user.is_active:
            self._clear_session(request)
            return

        # Standard case: AuthenticationMiddleware converted the old session to
        # AnonymousUser because the account is inactive. Check the referenced
        # account so we can distinguish deactivation from a normal anon visit.
        if not user.is_authenticated and session.get("_auth_user_id"):
            user_model = get_user_model()
            user_id = session.get("_auth_user_id")
            if user_model.objects.filter(pk=user_id, is_active=False).exists():
                logger.info("Logging out deactivated user id=%s from an existing session.", user_id)
                self._clear_session(request)

    @staticmethod
    def _clear_session(request):
        logout(request)  # flushes the session (including any old CSRF/auth data)
        messages.warning(
            request,
            "Your account has been deactivated. You have been logged out. "
            "Contact an administrator if you think this is a mistake.",
        )
