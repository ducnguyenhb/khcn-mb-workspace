"""Nhóm dữ liệu KPI (mục 2.5.4.g): KPI_KY (mục tiêu/kết quả theo tháng), KPI_HOATDONG (điểm từng hoạt động)."""
from django.conf import settings
from django.db import models

from apps.core.utils import iso


class KpiKy(models.Model):
    """Kỳ đánh giá KPI theo tháng. Kỳ đã qua lưu kết quả cuối kỳ (dùng cho dự báo)."""
    chuyen_vien = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, to_field="ma_cv",
                                    db_column="MaCV", related_name="kpi_ky")
    thang = models.DateField("Tháng (ngày 01)")
    muc_tieu = models.PositiveIntegerField("Mục tiêu điểm", default=230)
    dat_duoc = models.PositiveIntegerField("Điểm đạt cuối kỳ", null=True, blank=True)

    class Meta:
        db_table = "KPI_KY"
        verbose_name = verbose_name_plural = "Kỳ KPI"
        unique_together = [("chuyen_vien", "thang")]
        ordering = ["thang"]

    def to_dict(self):
        return {"thang": self.thang.strftime("%m/%Y"), "mucTieu": self.muc_tieu, "datDuoc": self.dat_duoc}


class KpiHoatDong(models.Model):
    """Một hoạt động tạo điểm KPI (tự sinh khi nghiệp vụ Hoàn tất)."""
    ma_hd = models.CharField(max_length=10, primary_key=True)
    chuyen_vien = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, to_field="ma_cv",
                                    db_column="MaCV", related_name="kpi_hoat_dong")
    ngay = models.DateTimeField(db_index=True)
    nhom = models.CharField(max_length=30)
    hoat_dong = models.CharField(max_length=100)
    mo_ta = models.CharField(max_length=255, blank=True)
    diem = models.IntegerField()
    khach_hang = models.ForeignKey("customers.KhachHang", on_delete=models.SET_NULL, null=True, blank=True, db_column="MaKH")
    nghiep_vu = models.ForeignKey("operations.NghiepVu", on_delete=models.SET_NULL, null=True, blank=True, db_column="MaNV")

    class Meta:
        db_table = "KPI_HOATDONG"
        verbose_name = verbose_name_plural = "Hoạt động KPI"
        ordering = ["-ngay"]

    def to_dict(self):
        return {"id": self.ma_hd, "maCV": self.chuyen_vien_id, "ngay": iso(self.ngay), "nhom": self.nhom,
                "hoatDong": self.hoat_dong, "moTa": self.mo_ta, "diem": self.diem,
                "maKH": self.khach_hang_id, "maNV": self.nghiep_vu_id}
