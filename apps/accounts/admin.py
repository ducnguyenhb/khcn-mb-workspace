from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import ChuyenVien


@admin.register(ChuyenVien)
class ChuyenVienAdmin(UserAdmin):
    list_display = ("ma_cv", "username", "ho_ten", "vai_tro", "cap_do", "phong_ban", "is_active")
    search_fields = ("ma_cv", "username", "ho_ten")
    fieldsets = UserAdmin.fieldsets + (("Thông tin chuyên viên", {"fields": ("ma_cv", "ho_ten", "chuc_vu", "cap_do", "phong_ban", "vai_tro")}),)
    add_fieldsets = UserAdmin.add_fieldsets + (("Thông tin chuyên viên", {"fields": ("ma_cv", "ho_ten", "vai_tro")}),)
