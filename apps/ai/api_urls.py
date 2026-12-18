from django.urls import path

from . import api

urlpatterns = [
    path("customer-summary/<str:ma_kh>", api.customer_summary),
    path("kpi-forecast", api.kpi_forecast),
    path("priorities", api.priorities),
    path("docs/search", api.docs_search),
]
