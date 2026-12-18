from django.urls import path

from . import api

urlpatterns = [
    path("", api.library),
    path("stats", api.stats),
    path("form-map", api.form_map),
    path("<str:ma>", api.detail),
    path("<str:ma>/favorite", api.favorite),
    path("<str:ma>/file", api.download),
]
