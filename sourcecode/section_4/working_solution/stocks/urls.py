from django.urls import path

from . import views

app_name = "stocks"

urlpatterns = [
    path("", views.home, name="home"),
    path("stocks/<str:symbol>/", views.ticker_detail, name="detail"),
]
