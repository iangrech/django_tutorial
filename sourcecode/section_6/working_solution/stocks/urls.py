from django.urls import path

from . import views

urlpatterns = [
    path("", views.stock_list, name="stock_list"),
    path("email-prices/", views.email_prices, name="email_prices"),
    path("<str:symbol>/chart.png", views.chart_png, name="chart_png"),
    path("<str:symbol>/", views.stock_detail, name="stock_detail"),
]
