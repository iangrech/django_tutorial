"""URL configuration for the stock tracker."""

from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path
from django.views.generic import RedirectView
from stocks import views as stock_views

urlpatterns = [
    path("", RedirectView.as_view(pattern_name="stock_list", permanent=False), name="home"),
    path("admin/", admin.site.urls),
    path(
        "login/",
        auth_views.LoginView.as_view(template_name="registration/login.html"),
        name="login",
    ),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("register/", stock_views.register, name="register"),
    path("alerts/", stock_views.alert_list, name="alert_list"),
    path(
        "alerts/<int:pk>/delete/",
        stock_views.alert_delete,
        name="alert_delete",
    ),
    path("stocks/", include("stocks.urls")),
    path("api/", include("api.urls")),
]
