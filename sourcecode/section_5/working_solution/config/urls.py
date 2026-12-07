"""Root URL configuration.

The API and authentication live outside the language prefix. The stock pages
are wrapped in i18n_patterns, producing /en/... and /it/... URLs.
"""
from django.conf.urls.i18n import i18n_patterns
from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path
from django.views.generic import RedirectView
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/login/", auth_views.LoginView.as_view(template_name="stocks/login.html"), name="login"),
    path("accounts/logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("i18n/", include("django.conf.urls.i18n")),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="api-docs"),
    path("api/", include("api.urls")),
    path("", RedirectView.as_view(url="/en/", permanent=False), name="root"),
]

urlpatterns += i18n_patterns(
    path("", include("stocks.urls")),
    prefix_default_language=True,
)
