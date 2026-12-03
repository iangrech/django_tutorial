"""Top-level URL configuration for the skeleton."""
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    # TODO: add the capture URLconf include once you have read capture/urls.py.
    path("", include("capture.urls")),
]
