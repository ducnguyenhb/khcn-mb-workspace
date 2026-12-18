from django.urls import path

from . import api

urlpatterns = [
    path("dashboard", api.dashboard),
    path("search", api.search),
    path("badges", api.badges),
    path("catalog", api.catalog_api),
    path("demo/reset", api.demo_reset),
]
