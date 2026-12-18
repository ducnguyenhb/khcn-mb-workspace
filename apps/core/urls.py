from django.urls import path

from . import views

app_name = "core"
urlpatterns = [path("", views.home, name="home")] + [
    path(f"{key}/", views.make_page(key), name=key.replace("-", "_")) for key in views.PAGES
]
