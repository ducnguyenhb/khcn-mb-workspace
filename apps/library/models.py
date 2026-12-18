"""Kho tài liệu nghiệp vụ: TAILIEU (biểu mẫu, quy trình, quy định, biểu phí...) và TAILIEU_TUONGTAC (yêu thích / xem gần đây)."""
from django.conf import settings
from django.db import models

from apps.core.utils import iso


class TaiLieu(models.Model):
    ma = models.CharField("Mã tài liệu", max_length=30, primary_key=True)
    ten = models.CharField("Tên tài liệu", max_length=255)
    loai = models.CharField("Loại", max_length=50)
    nghiep_vu = models.JSONField("Nhóm nghiệp vụ áp dụng", default=list)
    dinh_dang = models.CharField(max_length=10, blank=True)
    so_trang = models.PositiveIntegerField(null=True, blank=True)
    chung_tu = models.JSONField("Chứng từ liên kết", default=list, blank=True)
    muc_dich = models.TextField(blank=True)
    mo_ta = models.TextField(blank=True)
    tu_khoa = models.TextField(blank=True)
    noi_dung = models.JSONField("Nội dung có cấu trúc", null=True, blank=True)
    phien_ban = models.CharField(max_length=10, default="1.0")
    ngay_cap_nhat = models.DateField()
    ngay_hieu_luc = models.DateField()
    luot_xem = models.PositiveIntegerField(default=0)
    nguon = models.CharField(max_length=20, default="Hệ thống", help_text="Hệ thống | Tải lên")
    nguoi_tai_len = models.CharField(max_length=100, blank=True)
    tep = models.FileField(upload_to="tai-lieu/", null=True, blank=True)
    ten_tep = models.CharField(max_length=255, blank=True)
    mime = models.CharField(max_length=100, blank=True)
    kich_thuoc = models.PositiveIntegerField(null=True, blank=True)

    class Meta:
        db_table = "TAILIEU"
        verbose_name = verbose_name_plural = "Tài liệu"

    def __str__(self):
        return f"{self.ma} - {self.ten}"

    def to_dict(self, yeu_thich=False, chi_tiet=False):
        d = {"id": self.ma, "ma": self.ma, "ten": self.ten, "loai": self.loai, "nghiepVu": self.nghiep_vu,
             "dinhDang": self.dinh_dang, "soTrang": self.so_trang, "chungTu": self.chung_tu, "mucDich": self.muc_dich,
             "moTa": self.mo_ta, "tuKhoa": self.tu_khoa, "phienBan": self.phien_ban,
             "ngayCapNhat": iso(self.ngay_cap_nhat), "ngayHieuLuc": iso(self.ngay_hieu_luc), "luotXem": self.luot_xem,
             "yeuThich": yeu_thich, "nguon": self.nguon, "nguoiTaiLen": self.nguoi_tai_len, "kichThuoc": self.kich_thuoc,
             "fileName": self.ten_tep, "mime": self.mime, "noiDung": self.noi_dung}
        if self.tep:
            d["fileUrl"] = self.tep.url
        return d


class TaiLieuTuongTac(models.Model):
    chuyen_vien = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, to_field="ma_cv", db_column="MaCV")
    tai_lieu = models.ForeignKey(TaiLieu, on_delete=models.CASCADE, db_column="MaTL", related_name="tuong_tac")
    yeu_thich = models.BooleanField(default=False)
    lan_xem_cuoi = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "TAILIEU_TUONGTAC"
        unique_together = [("chuyen_vien", "tai_lieu")]
