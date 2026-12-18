from django.contrib import admin

from .models import CanhBaoXuLy


@admin.register(CanhBaoXuLy)
class CanhBaoXuLyAdmin(admin.ModelAdmin):
    list_display = ("chuyen_vien", "ma_canh_bao", "thoi_gian")
