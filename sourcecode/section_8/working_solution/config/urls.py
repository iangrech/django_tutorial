"""Top-level URL configuration for DjangoFinSim."""
from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView

from api.views import api_docs
from stocks.views import healthz

urlpatterns = [
    # Public health check used by Docker, systemd and load balancers.
    path("healthz/", healthz, name="healthz"),
    path("admin/", admin.site.urls),
    # Authentication
    path(
        "login/",
        auth_views.LoginView.as_view(template_name="stocks/login.html"),
        name="login",
    ),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    # Stock pages
    path("", include("stocks.urls")),
    # API
    path("api/", include("api.urls")),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    # A local, dependency-free API explorer. It renders the same OpenAPI
    # schema that drf-spectacular generates - no external CDN is required.
    path("api/docs/", api_docs, name="api-docs"),
]
