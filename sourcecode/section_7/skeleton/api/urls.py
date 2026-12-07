from django.urls import path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

from . import views

urlpatterns = [
    path("", views.ApiRootView.as_view(), name="api_root"),
    path("tickers/", views.TickerListAPIView.as_view(), name="api_tickers"),
    path(
        "tickers/<str:symbol>/prices/",
        views.PriceHistoryAPIView.as_view(),
        name="api_prices",
    ),
    path(
        "tickers/<str:symbol>/",
        views.TickerDetailAPIView.as_view(),
        name="api_ticker_detail",
    ),
    path("schema/", SpectacularAPIView.as_view(), name="schema"),
    path(
        "docs/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),
]
