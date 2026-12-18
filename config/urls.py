"""Định tuyến URL gốc: trang giao diện (Django Templates) + REST API (/api/...)."""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("quan-tri/", admin.site.urls),
    path("", include("apps.accounts.urls")),
    path("", include("apps.core.urls")),          # các trang giao diện
    path("api/", include("config.api_urls")),     # REST API (JSON)
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

admin.site.site_header = "KHCN Workspace – Quản trị"
admin.site.site_title = "KHCN Workspace"
admin.site.index_title = "Quản trị dữ liệu hệ thống"
