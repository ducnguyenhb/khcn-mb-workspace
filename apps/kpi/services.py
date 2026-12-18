"""
TÍNH TOÁN KPI (mục 2.4.2 - 2.4.3 của báo cáo)
    KPI_đạt       = Σ điểm các hoạt động trong kỳ
    KPI_thiếu     = max(0, KPI_mục tiêu − KPI_đạt)
    Tỷ lệ HT      = KPI_đạt / KPI_mục tiêu
    Tiến độ KV    = ngày hiện tại / số ngày của tháng
    Mức độ        = so sánh (Tỷ lệ HT / Tiến độ KV): Tốt ≥ 1; Theo dõi ≥ 0,85; Cảnh báo < 0,85; Đạt / Vượt khi ≥ mục tiêu
"""
import calendar
from datetime import date

from django.conf import settings

from apps.core import catalog
from apps.core.scope import js_round
from apps.core.utils import fmt_short, now, to_date, today

from .models import KpiHoatDong, KpiKy

NGUONG_TOT, NGUONG_THEO_DOI = 1.0, 0.85


def muc_tieu_thang(user, thang: date = None) -> int:
    thang = (thang or today()).replace(day=1)
    ky = KpiKy.objects.filter(chuyen_vien=user, thang=thang).first()
    return ky.muc_tieu if ky else settings.KHCN["KPI_MUC_TIEU_THANG"]


def phan_loai_muc_do(dat_duoc: int, muc_tieu: int, tien_do_ky_vong: float) -> str:
    if dat_duoc > muc_tieu:
        return "Vượt"
    if dat_duoc == muc_tieu:
        return "Đạt"
    ratio = (dat_duoc / muc_tieu) / tien_do_ky_vong if tien_do_ky_vong else 0
    if ratio >= NGUONG_TOT:
        return "Tốt"
    if ratio >= NGUONG_THEO_DOI:
        return "Theo dõi"
    return "Cảnh báo"


def kpi_from_nghiep_vu(nv):
    """Quy đổi một nghiệp vụ vừa Hoàn tất thành hoạt động KPI (None nếu không tạo điểm)."""
    kh = nv.khach_hang.ho_ten
    loai = nv.loai_nv
    if loai == "Mở tài khoản":
        return ("Tài khoản", "Mở tài khoản", 3, f"Mở tài khoản - {kh}")
    if loai == "Gửi tiết kiệm":
        tram = (nv.gia_tri or 0) // 100_000_000
        return ("Huy động", "Huy động tiền gửi", tram * 10, f"Huy động {fmt_short(nv.gia_tri)} - {kh}") if tram > 0 else None
    if loai == "Phát hành thẻ":
        return ("Thẻ", "Phát hành thẻ", 5, f"Phát hành thẻ - {kh}")
    if loai == "Đăng ký dịch vụ":
        return ("Sản phẩm dịch vụ", "Đăng ký sản phẩm dịch vụ", 4, f"Đăng ký dịch vụ - {kh}")
    if loai in ("Vay tiêu dùng", "Vay mua nhà"):
        return ("Khác", "Giải ngân khoản vay", 8, f"{loai} - {kh}")
    if loai == "Chuyển tiền quốc tế":
        return ("Khác", "Chuyển tiền quốc tế", 3, f"Chuyển tiền quốc tế - {kh}")
    if loai == "Sao kê tài khoản":
        return ("Khác", "Sao kê / nghiệp vụ khác", 1, f"Sao kê tài khoản - {kh}")
    return None


def ghi_nhan_kpi(nv, user):
    """Tạo bản ghi KPI_HOATDONG khi nghiệp vụ hoàn tất."""
    from apps.core.utils import next_code
    q = kpi_from_nghiep_vu(nv)
    if not q:
        return None
    nhom, hoat_dong, diem, mo_ta = q
    return KpiHoatDong.objects.create(
        ma_hd=next_code(KpiHoatDong, "ma_hd", "HD", 5), chuyen_vien=nv.nguoi_xu_ly or user, ngay=now(),
        nhom=nhom, hoat_dong=hoat_dong, mo_ta=mo_ta, diem=diem, khach_hang=nv.khach_hang, nghiep_vu=nv)


def compute_kpi(user) -> dict:
    t = today()
    so_ngay = calendar.monthrange(t.year, t.month)[1]
    ngay_hien_tai = t.day
    hd = [h for h in KpiHoatDong.objects.filter(chuyen_vien=user) if (d := to_date(h.ngay)).year == t.year and d.month == t.month]
    muc_tieu = muc_tieu_thang(user, t)
    dat_duoc = sum(h.diem for h in hd)
    con_thieu = max(0, muc_tieu - dat_duoc)
    ty_le = dat_duoc / muc_tieu
    tien_do_ky_vong = ngay_hien_tai / so_ngay
    nhom = [{**g, "datDuoc": sum(h.diem for h in hd if h.nhom == g["nhom"])} for g in catalog.KPI_NHOM]

    theo_ngay, cum = [], 0
    for i in range(1, ngay_hien_tai + 1):
        cum += sum(h.diem for h in hd if to_date(h.ngay).day == i)
        theo_ngay.append({"ngay": i, "luyKe": cum})
    ngay_con_lai = so_ngay - ngay_hien_tai
    lich_su = [k.to_dict() for k in KpiKy.objects.filter(chuyen_vien=user, dat_duoc__isnull=False, thang__lt=t.replace(day=1))
               .order_by("-thang")[:6]][::-1]
    return {
        "thang": t.strftime("%m/%Y"), "mucTieu": muc_tieu, "datDuoc": dat_duoc, "conThieu": con_thieu, "tyLe": ty_le,
        "soNgay": so_ngay, "ngayHienTai": ngay_hien_tai, "ngayConLai": ngay_con_lai, "tienDoKyVong": tien_do_ky_vong,
        "diemKyVong": js_round(muc_tieu * tien_do_ky_vong), "mucDo": phan_loai_muc_do(dat_duoc, muc_tieu, tien_do_ky_vong),
        "nhom": nhom, "theoNgay": theo_ngay, "canMoiNgay": con_thieu / ngay_con_lai if ngay_con_lai > 0 else con_thieu,
        "hoatDong": [h.to_dict() for h in sorted(hd, key=lambda h: h.ngay, reverse=True)],
        "quyDoi": catalog.KPI_QUY_DOI, "lichSu": lich_su,
    }
