from django.urls import path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

from . import views

app_name = "api"

urlpatterns = [
    path("tickers/", views.TickerListView.as_view(), name="tickers"),
    path("prices/<str:symbol>/", views.price_history, name="price-history"),
    path("quote/<str:symbol>/", views.quote, name="quote"),
    path("schema/", SpectacularAPIView.as_view(), name="schema"),
    path(
        "docs/",
        SpectacularSwaggerView.as_view(url_name="api:schema"),
        name="docs",
    ),
]
