"""Root URLs for the Section 4 scaffold."""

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
    # TODO: implement these two views in stocks/views.py.
    path("accounts/register/", stock_views.register, name="register"),
    path("accounts/block/", stock_views.block_user, name="block-user"),
    path("api/", include("api.urls")),
    path("", include("stocks.urls")),
]
