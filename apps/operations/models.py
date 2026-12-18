"""
Nhóm dữ liệu nghiệp vụ và hồ sơ (mục 2.5.4.d, 2.5.4.e):
NGHIEPVU, LICHSU_TRANGTHAI, HOSO.
"""
from django.conf import settings
from django.db import models

from apps.core.utils import iso


class NghiepVu(models.Model):
    ma_nv = models.CharField("Mã nghiệp vụ", max_length=10, primary_key=True)
    khach_hang = models.ForeignKey("customers.KhachHang", on_delete=models.PROTECT, db_column="MaKH", related_name="nghiep_vu", verbose_name="Khách hàng")
    loai_nv = models.CharField("Loại nghiệp vụ", max_length=50)
    trang_thai = models.CharField("Trạng thái", max_length=20, default="Tiếp nhận", db_index=True)
    ngay_tiep_nhan = models.DateTimeField()
    han_xu_ly = models.DateField("Thời hạn xử lý")
    uu_tien = models.CharField("Ưu tiên", max_length=15, default="Trung bình")
    gia_tri = models.BigIntegerField("Giá trị", default=0)
    noi_dung = models.TextField(blank=True)
    nguoi_xu_ly = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, to_field="ma_cv",
                                    db_column="NguoiXuLy", related_name="nghiep_vu", verbose_name="Người xử lý")
    ngay_cap_nhat = models.DateTimeField()

    class Meta:
        db_table = "NGHIEPVU"
        verbose_name = verbose_name_plural = "Nghiệp vụ"
        ordering = ["han_xu_ly"]

    def __str__(self):
        return f"{self.ma_nv} - {self.loai_nv}"

    def to_dict(self):
        return {"maNV": self.ma_nv, "maKH": self.khach_hang_id, "loaiNV": self.loai_nv, "trangThai": self.trang_thai,
                "ngayTiepNhan": iso(self.ngay_tiep_nhan), "hanXuLy": iso(self.han_xu_ly), "uuTien": self.uu_tien,
                "giaTri": self.gia_tri, "noiDung": self.noi_dung, "nguoiXuLy": self.nguoi_xu_ly_id,
                "ngayCapNhat": iso(self.ngay_cap_nhat)}


class LichSuTrangThai(models.Model):
    """Nhật ký thay đổi trạng thái nghiệp vụ và cập nhật chứng từ (audit trail)."""
    ma_ls = models.CharField(max_length=10, primary_key=True)
    nghiep_vu = models.ForeignKey(NghiepVu, on_delete=models.CASCADE, db_column="MaNV", related_name="lich_su")
    tu_trang_thai = models.CharField(max_length=20, null=True, blank=True)
    den_trang_thai = models.CharField(max_length=20, null=True, blank=True)
    thoi_gian = models.DateTimeField()
    nguoi_thuc_hien = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, to_field="ma_cv",
                                        db_column="NguoiThucHien", related_name="+")
    ghi_chu = models.TextField(blank=True)
    loai = models.CharField(max_length=10, default="trangthai", help_text="trangthai | hoso")

    class Meta:
        db_table = "LICHSU_TRANGTHAI"
        verbose_name = verbose_name_plural = "Lịch sử trạng thái"
        ordering = ["thoi_gian"]

    def to_dict(self):
        d = {"id": self.ma_ls, "maNV": self.nghiep_vu_id, "tuTrangThai": self.tu_trang_thai,
             "denTrangThai": self.den_trang_thai, "thoiGian": iso(self.thoi_gian),
             "nguoiThucHien": self.nguoi_thuc_hien_id, "ghiChu": self.ghi_chu}
        if self.loai == "hoso":
            d["loai"] = "hoso"
        return d


class HoSo(models.Model):
    """Chứng từ thuộc bộ hồ sơ của một nghiệp vụ."""
    ma_hs = models.CharField(max_length=10, primary_key=True)
    nghiep_vu = models.ForeignKey(NghiepVu, on_delete=models.CASCADE, db_column="MaNV", related_name="ho_so")
    ten_tai_lieu = models.CharField(max_length=150)
    loai = models.CharField(max_length=50)
    trang_thai = models.CharField(max_length=20, default="Chưa nhận")
    ngay_nhan = models.DateTimeField(null=True, blank=True)
    nguoi_cap_nhat = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, to_field="ma_cv",
                                       db_column="NguoiCapNhat", related_name="+")
    ghi_chu = models.TextField(blank=True)

    class Meta:
        db_table = "HOSO"
        verbose_name = verbose_name_plural = "Hồ sơ / chứng từ"
        ordering = ["ma_hs"]

    def to_dict(self):
        return {"maHS": self.ma_hs, "maNV": self.nghiep_vu_id, "tenTaiLieu": self.ten_tai_lieu, "loai": self.loai,
                "trangThai": self.trang_thai, "ngayNhan": iso(self.ngay_nhan), "nguoiCapNhat": self.nguoi_cap_nhat_id,
                "ghiChu": self.ghi_chu}
