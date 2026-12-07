from django.urls import path

from . import views

app_name = "stocks"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("preferences/", views.preferences, name="preferences"),
    path("stocks/<str:symbol>/", views.ticker_detail, name="detail"),
]
