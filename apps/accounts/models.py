from django.contrib.auth.models import AbstractUser
from django.db import models


class ChuyenVien(AbstractUser):
    """
    Bảng CHUYENVIEN - người dùng hệ thống (chuyên viên KHCN, quản lý).
    Kế thừa AbstractUser của Django: tên đăng nhập, mật khẩu (băm PBKDF2), trạng thái hoạt động...
    """
    class VaiTro(models.TextChoices):
        CHUYEN_VIEN = "CHUYEN_VIEN", "Chuyên viên KHCN"
        QUAN_LY = "QUAN_LY", "Quản lý / Trưởng phòng"

    ma_cv = models.CharField("Mã chuyên viên", max_length=10, unique=True)
    ho_ten = models.CharField("Họ tên", max_length=100)
    chuc_vu = models.CharField("Chức vụ", max_length=100, default="Chuyên viên KHCN")
    cap_do = models.CharField("Cấp độ", max_length=100, blank=True)
    phong_ban = models.CharField("Phòng ban", max_length=150, blank=True)
    vai_tro = models.CharField("Vai trò", max_length=20, choices=VaiTro.choices, default=VaiTro.CHUYEN_VIEN)

    class Meta:
        db_table = "CHUYENVIEN"
        verbose_name = "Chuyên viên"
        verbose_name_plural = "Chuyên viên"

    def __str__(self):
        return f"{self.ma_cv} - {self.ho_ten}"

    @property
    def la_quan_ly(self):
        return self.vai_tro == self.VaiTro.QUAN_LY

    def to_dict(self):
        return {
            "maCV": self.ma_cv, "hoTen": self.ho_ten, "tenDangNhap": self.username, "chucVu": self.chuc_vu,
            "capDo": self.cap_do, "phongBan": self.phong_ban, "email": self.email, "vaiTro": self.vai_tro,
            "trangThai": "Hoạt động" if self.is_active else "Ngừng hoạt động",
        }
