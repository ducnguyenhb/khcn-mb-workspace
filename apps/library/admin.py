from django.contrib import admin

from .models import TaiLieu


@admin.register(TaiLieu)
class TaiLieuAdmin(admin.ModelAdmin):
    list_display = ("ma", "ten", "loai", "dinh_dang", "luot_xem", "nguon", "ngay_cap_nhat")
    list_filter = ("loai", "nguon")
    search_fields = ("ma", "ten", "tu_khoa")
