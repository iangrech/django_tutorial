"""Root URL configuration, including login, logout, and registration."""

from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path

from stocks import views as stock_views

urlpatterns = [
    path("admin/", admin.site.urls),
    path(
        "accounts/login/",
        auth_views.LoginView.as_view(template_name="registration/login.html"),
        name="login",
    ),
    path(
        "accounts/logout/",
        auth_views.LogoutView.as_view(template_name="registration/logout.html"),
        name="logout",
    ),
    path("accounts/register/", stock_views.register, name="register"),
    path("accounts/block/", stock_views.block_user, name="block-user"),
    path("api/", include("api.urls")),
    path("", include("stocks.urls")),
]
