from django.contrib import admin

from .models import DichVu, GiaoDich, KhachHang, KhoanVay, TaiKhoan, The, TienGui


class TaiKhoanInline(admin.TabularInline):
    model = TaiKhoan
    extra = 0


class TienGuiInline(admin.TabularInline):
    model = TienGui
    extra = 0


@admin.register(KhachHang)
class KhachHangAdmin(admin.ModelAdmin):
    list_display = ("ma_kh", "ho_ten", "so_dien_thoai", "phan_khuc", "chuyen_vien", "ngay_tao")
    list_filter = ("phan_khuc", "chuyen_vien")
    search_fields = ("ma_kh", "ho_ten", "so_dien_thoai", "cccd")
    inlines = [TaiKhoanInline, TienGuiInline]


for m in (TaiKhoan, TienGui, KhoanVay, The, DichVu, GiaoDich):
    admin.site.register(m)
