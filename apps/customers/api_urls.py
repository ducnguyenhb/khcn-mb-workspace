from django.urls import path

from . import api

urlpatterns = [
    path("", api.customers),
    path("lite", api.customers_lite),
    path("<str:ma_kh>", api.customer_detail),
]
