from django.urls import path

from . import api

urlpatterns = [
    path("transactions", api.transactions),
    path("transactions/<str:ma_nv>", api.transaction_detail),
    path("transactions/<str:ma_nv>/status", api.transaction_status),
    path("documents", api.documents),
    path("documents/<str:ma_hs>", api.document_update),
]
