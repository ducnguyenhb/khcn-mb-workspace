from django.contrib import admin

from .models import HoSo, LichSuTrangThai, NghiepVu


class HoSoInline(admin.TabularInline):
    model = HoSo
    extra = 0


class LichSuInline(admin.TabularInline):
    model = LichSuTrangThai
    extra = 0
    readonly_fields = ("thoi_gian",)


@admin.register(NghiepVu)
class NghiepVuAdmin(admin.ModelAdmin):
    list_display = ("ma_nv", "loai_nv", "khach_hang", "trang_thai", "uu_tien", "han_xu_ly", "nguoi_xu_ly")
    list_filter = ("trang_thai", "loai_nv", "uu_tien")
    search_fields = ("ma_nv", "khach_hang__ho_ten", "noi_dung")
    inlines = [HoSoInline, LichSuInline]


admin.site.register(HoSo)
admin.site.register(LichSuTrangThai)
