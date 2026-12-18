from django.urls import path

from . import api

urlpatterns = [
    path("", api.alerts),
    path("<str:ma>/resolve", api.resolve),
]
