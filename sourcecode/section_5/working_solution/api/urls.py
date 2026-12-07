from django.urls import path

from . import views

app_name = "api"

urlpatterns = [
    path("prices/<str:symbol>/", views.localised_price, name="price"),
    path("health/", views.health, name="health"),
]
