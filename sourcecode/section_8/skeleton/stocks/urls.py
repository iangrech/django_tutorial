from django.urls import path

from . import views

app_name = "stocks"

urlpatterns = [
    path("", views.HomeView.as_view(), name="home"),
    path("stocks/", views.TickerListView.as_view(), name="ticker-list"),
    path(
        "stocks/<slug:symbol>/",
        views.TickerDetailView.as_view(),
        name="ticker-detail",
    ),
]
