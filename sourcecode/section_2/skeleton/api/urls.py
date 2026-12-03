"""API routes for the Section 2 skeleton."""
from django.urls import path

from . import views

app_name = "api"

urlpatterns = [
    path("build-string/", views.build_string, name="build-string"),
    path("age/", views.age, name="age"),
    path("quote/", views.quote, name="quote"),
]
