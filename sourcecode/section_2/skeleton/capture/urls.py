"""All Section 1 routes.

TODO: implement each view and keep GET requests on Challenge 1 steps 2-4
restarting at step 1.
"""
from django.urls import path
from django.views.generic import RedirectView

from . import views

app_name = "capture"

urlpatterns = [
    path("", views.home, name="home"),
    path(
        "challenge1/",
        RedirectView.as_view(
            pattern_name="capture:challenge1_name", permanent=False
        ),
        name="challenge1_start",
    ),
    path("challenge1/name/", views.challenge1_name, name="challenge1_name"),
    path(
        "challenge1/surname/",
        views.challenge1_surname,
        name="challenge1_surname",
    ),
    path(
        "challenge1/country/",
        views.challenge1_country,
        name="challenge1_country",
    ),
    path("challenge1/dob/", views.challenge1_dob, name="challenge1_dob"),
    path(
        "challenge1/result/",
        views.challenge1_result,
        name="challenge1_result",
    ),
    path(
        "challenge2/",
        RedirectView.as_view(
            pattern_name="capture:challenge2_name", permanent=False
        ),
        name="challenge2_start",
    ),
    path("challenge2/name/", views.challenge2_name, name="challenge2_name"),
    path(
        "challenge2/surname/",
        views.challenge2_surname,
        name="challenge2_surname",
    ),
    path(
        "challenge2/country/",
        views.challenge2_country,
        name="challenge2_country",
    ),
    path("challenge2/dob/", views.challenge2_dob, name="challenge2_dob"),
    path(
        "challenge2/result/",
        views.challenge2_result,
        name="challenge2_result",
    ),
    path(
        "challenge2/reset/",
        views.challenge2_reset,
        name="challenge2_reset",
    ),
    # Section 2 page scaffolds.
    path("api-capture/", views.api_capture, name="api_capture"),
    path("quote/", views.quote_page, name="quote"),
]
