from django.contrib import admin

from .models import KpiHoatDong, KpiKy


@admin.register(KpiKy)
class KpiKyAdmin(admin.ModelAdmin):
    list_display = ("chuyen_vien", "thang", "muc_tieu", "dat_duoc")
    list_filter = ("chuyen_vien",)


@admin.register(KpiHoatDong)
class KpiHoatDongAdmin(admin.ModelAdmin):
    list_display = ("ma_hd", "chuyen_vien", "ngay", "nhom", "hoat_dong", "diem")
    list_filter = ("nhom", "chuyen_vien")
