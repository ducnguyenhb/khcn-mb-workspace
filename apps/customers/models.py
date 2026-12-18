"""
Nhóm dữ liệu khách hàng và sản phẩm (mục 2.5.4.b, 2.5.4.c của báo cáo):
KHACHHANG, TAIKHOAN, TIENGUI, KHOANVAY, THE, DICHVU, GIAODICH.
"""
from django.conf import settings
from django.db import models

from apps.core.utils import iso


class KhachHang(models.Model):
    ma_kh = models.CharField("Mã KH", max_length=10, primary_key=True)
    ho_ten = models.CharField("Họ tên", max_length=100)
    gioi_tinh = models.CharField("Giới tính", max_length=5, blank=True)
    ngay_sinh = models.DateField("Ngày sinh")
    cccd = models.CharField("Số CCCD", max_length=12, unique=True)
    so_dien_thoai = models.CharField("Số điện thoại", max_length=10)
    email = models.EmailField(blank=True)
    dia_chi = models.CharField("Địa chỉ", max_length=255, blank=True)
    nghe_nghiep = models.CharField("Nghề nghiệp", max_length=100, blank=True)
    phan_khuc = models.CharField("Phân khúc", max_length=20, default="Thông thường")
    chuyen_vien = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, to_field="ma_cv",
                                    db_column="MaCV", related_name="khach_hang", verbose_name="Chuyên viên phụ trách")
    ngay_tao = models.DateField("Ngày tạo hồ sơ")

    class Meta:
        db_table = "KHACHHANG"
        verbose_name = verbose_name_plural = "Khách hàng"
        ordering = ["ma_kh"]

    def __str__(self):
        return f"{self.ma_kh} - {self.ho_ten}"

    def to_dict(self):
        return {
            "maKH": self.ma_kh, "hoTen": self.ho_ten, "gioiTinh": self.gioi_tinh, "ngaySinh": iso(self.ngay_sinh),
            "cccd": self.cccd, "soDienThoai": self.so_dien_thoai, "email": self.email, "diaChi": self.dia_chi,
            "ngheNghiep": self.nghe_nghiep, "phanKhuc": self.phan_khuc, "maCV": self.chuyen_vien_id, "ngayTao": iso(self.ngay_tao),
        }


class TaiKhoan(models.Model):
    so_tk = models.CharField("Số tài khoản", max_length=20, primary_key=True)
    khach_hang = models.ForeignKey(KhachHang, on_delete=models.CASCADE, db_column="MaKH", related_name="tai_khoan")
    loai = models.CharField(max_length=100)
    tien_te = models.CharField(max_length=3, default="VND")
    so_du = models.BigIntegerField(default=0)
    trang_thai = models.CharField(max_length=30, default="Hoạt động")
    ngay_mo = models.DateField()

    class Meta:
        db_table = "TAIKHOAN"
        verbose_name = verbose_name_plural = "Tài khoản thanh toán"

    def to_dict(self):
        return {"soTK": self.so_tk, "maKH": self.khach_hang_id, "loai": self.loai, "tienTe": self.tien_te,
                "soDu": self.so_du, "trangThai": self.trang_thai, "ngayMo": iso(self.ngay_mo)}


class TienGui(models.Model):
    ma_so = models.CharField("Mã sổ", max_length=12, primary_key=True)
    khach_hang = models.ForeignKey(KhachHang, on_delete=models.CASCADE, db_column="MaKH", related_name="tien_gui")
    so_tien = models.BigIntegerField()
    ky_han = models.PositiveSmallIntegerField("Kỳ hạn (tháng)")
    lai_suat = models.DecimalField("Lãi suất %/năm", max_digits=5, decimal_places=2)
    ngay_gui = models.DateField()
    ngay_dao_han = models.DateField()
    hinh_thuc_dao_han = models.CharField(max_length=100)
    trang_thai = models.CharField(max_length=30, default="Đang hiệu lực")

    class Meta:
        db_table = "TIENGUI"
        verbose_name = verbose_name_plural = "Tiền gửi tiết kiệm"

    def to_dict(self):
        return {"maSo": self.ma_so, "maKH": self.khach_hang_id, "soTien": self.so_tien, "kyHan": self.ky_han,
                "laiSuat": float(self.lai_suat), "ngayGui": iso(self.ngay_gui), "ngayDaoHan": iso(self.ngay_dao_han),
                "hinhThucDaoHan": self.hinh_thuc_dao_han, "trangThai": self.trang_thai}


class KhoanVay(models.Model):
    ma_kv = models.CharField("Mã khoản vay", max_length=12, primary_key=True)
    khach_hang = models.ForeignKey(KhachHang, on_delete=models.CASCADE, db_column="MaKH", related_name="khoan_vay")
    loai = models.CharField(max_length=100)
    so_tien_vay = models.BigIntegerField()
    du_no = models.BigIntegerField()
    lai_suat = models.DecimalField(max_digits=5, decimal_places=2)
    thoi_han = models.PositiveSmallIntegerField("Thời hạn (tháng)")
    ngay_giai_ngan = models.DateField()
    ngay_tra_ky_toi = models.DateField()
    so_tien_ky_toi = models.BigIntegerField()
    trang_thai = models.CharField(max_length=30, default="Trong hạn")

    class Meta:
        db_table = "KHOANVAY"
        verbose_name = verbose_name_plural = "Khoản vay"

    def to_dict(self):
        return {"maKV": self.ma_kv, "maKH": self.khach_hang_id, "loai": self.loai, "soTienVay": self.so_tien_vay,
                "duNo": self.du_no, "laiSuat": float(self.lai_suat), "thoiHan": self.thoi_han,
                "ngayGiaiNgan": iso(self.ngay_giai_ngan), "ngayTraKyToi": iso(self.ngay_tra_ky_toi),
                "soTienKyToi": self.so_tien_ky_toi, "trangThai": self.trang_thai}


class The(models.Model):
    so_the = models.CharField("Số thẻ (che)", max_length=25)
    khach_hang = models.ForeignKey(KhachHang, on_delete=models.CASCADE, db_column="MaKH", related_name="the")
    loai = models.CharField(max_length=100)
    hang = models.CharField(max_length=30, blank=True)
    han_muc = models.BigIntegerField(null=True, blank=True)
    trang_thai = models.CharField(max_length=30, default="Hoạt động")
    ngay_het_han = models.DateField()

    class Meta:
        db_table = "THE"
        verbose_name = verbose_name_plural = "Thẻ"

    def to_dict(self):
        return {"soThe": self.so_the, "maKH": self.khach_hang_id, "loai": self.loai, "hang": self.hang,
                "hanMuc": self.han_muc, "trangThai": self.trang_thai, "ngayHetHan": iso(self.ngay_het_han)}


class DichVu(models.Model):
    ma_dv = models.CharField(max_length=10, primary_key=True)
    khach_hang = models.ForeignKey(KhachHang, on_delete=models.CASCADE, db_column="MaKH", related_name="dich_vu")
    ten_dv = models.CharField("Tên dịch vụ", max_length=100)
    ngay_dang_ky = models.DateField()
    trang_thai = models.CharField(max_length=30, default="Đang sử dụng")

    class Meta:
        db_table = "DICHVU"
        verbose_name = verbose_name_plural = "Sản phẩm dịch vụ"

    def to_dict(self):
        return {"maDV": self.ma_dv, "maKH": self.khach_hang_id, "tenDV": self.ten_dv,
                "ngayDangKy": iso(self.ngay_dang_ky), "trangThai": self.trang_thai}


class GiaoDich(models.Model):
    ma_gd = models.CharField(max_length=12, primary_key=True)
    tai_khoan = models.ForeignKey(TaiKhoan, on_delete=models.CASCADE, db_column="SoTK", related_name="giao_dich")
    khach_hang = models.ForeignKey(KhachHang, on_delete=models.CASCADE, db_column="MaKH", related_name="giao_dich")
    ngay = models.DateTimeField()
    so_tien = models.BigIntegerField(help_text="Âm = tiền ra, dương = tiền vào")
    noi_dung = models.CharField(max_length=255)

    class Meta:
        db_table = "GIAODICH"
        verbose_name = verbose_name_plural = "Giao dịch"
        ordering = ["-ngay"]

    def to_dict(self):
        return {"maGD": self.ma_gd, "soTK": self.tai_khoan_id, "maKH": self.khach_hang_id, "ngay": iso(self.ngay),
                "soTien": self.so_tien, "noiDung": self.noi_dung}
