from django.contrib import admin

from .models import CongViec, GhiChu


@admin.register(CongViec)
class CongViecAdmin(admin.ModelAdmin):
    list_display = ("ma_cong_viec", "tieu_de", "nguoi_thuc_hien", "uu_tien", "trang_thai", "deadline")
    list_filter = ("trang_thai", "uu_tien")
    search_fields = ("tieu_de",)


admin.site.register(GhiChu)
