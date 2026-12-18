"""Tập hợp REST API của các module (tiền tố /api/)."""
from django.urls import include, path

urlpatterns = [
    path("", include("apps.accounts.api_urls")),
    path("", include("apps.core.api_urls")),
    path("customers/", include("apps.customers.api_urls")),
    path("", include("apps.operations.api_urls")),
    path("", include("apps.worklist.api_urls")),
    path("kpi/", include("apps.kpi.api_urls")),
    path("alerts/", include("apps.alerts.api_urls")),
    path("library/", include("apps.library.api_urls")),
    path("ai/", include("apps.ai.api_urls")),
]
