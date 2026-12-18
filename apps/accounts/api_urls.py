from django.urls import path

from . import api

urlpatterns = [
    path("auth/login", api.login_api),
    path("auth/logout", api.logout_api),
    path("auth/me", api.me),
]
