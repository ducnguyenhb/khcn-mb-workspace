"""Nhóm dữ liệu công việc và ghi chú (mục 2.5.4.f, 2.5.4.h): CONGVIEC, GHICHU."""
from django.conf import settings
from django.db import models

from apps.core.utils import iso


class CongViec(models.Model):
    ma_cong_viec = models.CharField(max_length=10, primary_key=True)
    tieu_de = models.CharField("Nội dung công việc", max_length=255)
    khach_hang = models.ForeignKey("customers.KhachHang", on_delete=models.SET_NULL, null=True, blank=True,
                                   db_column="MaKH", related_name="cong_viec", verbose_name="Khách hàng")
    nghiep_vu = models.ForeignKey("operations.NghiepVu", on_delete=models.SET_NULL, null=True, blank=True,
                                  db_column="MaNV", related_name="cong_viec")
    nguoi_thuc_hien = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, to_field="ma_cv",
                                        db_column="NguoiThucHien", related_name="cong_viec", verbose_name="Người thực hiện")
    uu_tien = models.CharField(max_length=15, default="Trung bình")
    trang_thai = models.CharField(max_length=15, default="Chưa làm")
    ngay_bat_dau = models.DateField()
    deadline = models.DateField()
    ghi_chu = models.TextField(blank=True)
    ngay_hoan_thanh = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "CONGVIEC"
        verbose_name = verbose_name_plural = "Công việc"
        ordering = ["deadline"]

    def to_dict(self):
        return {"maCongViec": self.ma_cong_viec, "tieuDe": self.tieu_de, "maKH": self.khach_hang_id,
                "maNV": self.nghiep_vu_id, "nguoiThucHien": self.nguoi_thuc_hien_id, "uuTien": self.uu_tien,
                "trangThai": self.trang_thai, "ngayBatDau": iso(self.ngay_bat_dau), "deadline": iso(self.deadline),
                "ghiChu": self.ghi_chu, "ngayHoanThanh": iso(self.ngay_hoan_thanh)}


class GhiChu(models.Model):
    ma_gc = models.CharField(max_length=10, primary_key=True)
    chuyen_vien = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, to_field="ma_cv",
                                    db_column="MaCV", related_name="ghi_chu")
    noi_dung = models.TextField()
    khach_hang = models.ForeignKey("customers.KhachHang", on_delete=models.SET_NULL, null=True, blank=True,
                                   db_column="MaKH", related_name="ghi_chu")
    ngay_tao = models.DateTimeField()
    ghim = models.BooleanField(default=False)

    class Meta:
        db_table = "GHICHU"
        verbose_name = verbose_name_plural = "Ghi chú"

    def to_dict(self):
        return {"id": self.ma_gc, "noiDung": self.noi_dung, "maKH": self.khach_hang_id,
                "ngayTao": iso(self.ngay_tao), "ghim": self.ghim}
