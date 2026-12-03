"""URL routes for the djangofinsim JSON API."""
from django.urls import path

from . import views

app_name = "api"

urlpatterns = [
    path("build-string/", views.build_string, name="build-string"),
    path("age/", views.age, name="age"),
    path("quote/", views.quote, name="quote"),
]
