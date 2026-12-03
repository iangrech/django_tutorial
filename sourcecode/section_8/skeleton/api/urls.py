from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import PriceSnapshotViewSet, TickerViewSet

router = DefaultRouter()
router.register("tickers", TickerViewSet, basename="ticker")
router.register("prices", PriceSnapshotViewSet, basename="price")

urlpatterns = [
    path("", include(router.urls)),
]
