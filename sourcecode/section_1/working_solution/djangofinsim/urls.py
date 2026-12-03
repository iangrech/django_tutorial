"""Top-level URL configuration for the djangofinsim project."""
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("capture.urls")),
]
