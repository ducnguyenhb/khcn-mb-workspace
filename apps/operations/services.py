"""
QUẢN LÝ NGHIỆP VỤ & HỒ SƠ (mục 3.4.2 - 3.4.3)
Quy tắc chuyển trạng thái (state machine):
  Tiếp nhận → Đang xử lý → (Chờ bổ sung ⇄ Đang xử lý) → Chờ phê duyệt → Hoàn tất ; có thể Từ chối
  - Chỉ chuyển sang "Chờ phê duyệt" / "Hoàn tất" khi hồ sơ đã ĐỦ chứng từ.
  - Nghiệp vụ cần phê duyệt (vay, thẻ, chuyển tiền quốc tế) phải qua "Chờ phê duyệt".
  - "Chờ bổ sung" / "Từ chối" bắt buộc nhập lý do.
  - Mọi thay đổi được ghi vào LICHSU_TRANGTHAI; khi Hoàn tất tự cộng điểm KPI.
"""
from django.db import transaction

from apps.core import catalog
from apps.core.scope import my_customer_ids
from apps.core.utils import ApiError, days_from_today, next_code, norm, now, to_date
from apps.customers.models import KhachHang
from apps.kpi.services import ghi_nhan_kpi

from .models import HoSo, LichSuTrangThai, NghiepVu


def ho_so_stats(ma_nv, ho_so_list=None) -> dict:
    hs = ho_so_list if ho_so_list is not None else list(HoSo.objects.filter(nghiep_vu_id=ma_nv))
    da = sum(1 for h in hs if h.trang_thai == "Đã nhận")
    return {"tong": len(hs), "daNhan": da, "du": da == len(hs)}


def _ho_so_map(ma_nv_list):
    m = {}
    for h in HoSo.objects.filter(nghiep_vu_id__in=ma_nv_list):
        m.setdefault(h.nghiep_vu_id, []).append(h)
    return m


def _get_nv(user, ma_nv) -> NghiepVu:
    nv = NghiepVu.objects.select_related("khach_hang").filter(ma_nv=ma_nv, khach_hang_id__in=my_customer_ids(user)).first()
    if not nv:
        raise ApiError("Không tìm thấy nghiệp vụ", status=404)
    return nv


def _log(nv, user, tu, den, ghi_chu, loai="trangthai"):
    LichSuTrangThai.objects.create(ma_ls=next_code(LichSuTrangThai, "ma_ls", "LS", 6), nghiep_vu=nv, tu_trang_thai=tu,
                                   den_trang_thai=den, thoi_gian=now(), nguoi_thuc_hien=user, ghi_chu=ghi_chu, loai=loai)


def list_nghiep_vu(user, q="", loai="", trang_thai="", chi_dang_xu_ly=False) -> list:
    qs = NghiepVu.objects.select_related("khach_hang").filter(khach_hang_id__in=my_customer_ids(user))
    if loai:
        qs = qs.filter(loai_nv=loai)
    if trang_thai:
        qs = qs.filter(trang_thai=trang_thai)
    if chi_dang_xu_ly:
        qs = qs.exclude(trang_thai__in=catalog.TRANG_THAI_KET_THUC)
    nvs = list(qs)
    hs_map = _ho_so_map([n.ma_nv for n in nvs])
    out = []
    for n in nvs:
        d = n.to_dict() | {"tenKH": n.khach_hang.ho_ten, "phanKhuc": n.khach_hang.phan_khuc,
                           "hoSo": ho_so_stats(n.ma_nv, hs_map.get(n.ma_nv, []))}
        if q and norm(q) not in norm(f"{n.ma_nv} {d['tenKH']} {n.loai_nv} {n.noi_dung}"):
            continue
        out.append(d)
    return sorted(out, key=lambda d: d["hanXuLy"])


def get_nghiep_vu(user, ma_nv) -> dict:
    nv = _get_nv(user, ma_nv)
    hs = list(nv.ho_so.all())
    return nv.to_dict() | {
        "kh": nv.khach_hang.to_dict(), "hoSoList": [h.to_dict() for h in hs], "hoSo": ho_so_stats(ma_nv, hs),
        "lichSu": [l.to_dict() for l in nv.lich_su.order_by("thoi_gian")],
        "congViec": [c.to_dict() for c in nv.cong_viec.all()],
        "chuyenTiep": catalog.CHUYEN_TRANG_THAI[nv.trang_thai], "cauHinh": catalog.LOAI_NV[nv.loai_nv],
    }


@transaction.atomic
def create_nghiep_vu(user, data: dict) -> dict:
    e = {}
    mine = my_customer_ids(user)
    if not data.get("maKH") or data["maKH"] not in mine:
        e["maKH"] = "Chọn khách hàng"
    if data.get("loaiNV") not in catalog.LOAI_NV:
        e["loaiNV"] = "Chọn loại nghiệp vụ"
    han = data.get("hanXuLy")
    if not han:
        e["hanXuLy"] = "Chọn thời hạn xử lý"
    else:
        try:
            if days_from_today(han) < 0:
                e["hanXuLy"] = "Thời hạn không được ở quá khứ"
        except ValueError:
            e["hanXuLy"] = "Ngày không hợp lệ"
    gia_tri_raw = data.get("giaTri") or 0
    try:
        gia_tri = int(float(gia_tri_raw))
        if gia_tri < 0:
            raise ValueError
    except (TypeError, ValueError):
        gia_tri = 0
        e["giaTri"] = "Giá trị không hợp lệ"
    if data.get("loaiNV") == "Gửi tiết kiệm" and gia_tri <= 0:
        e["giaTri"] = "Nhập số tiền gửi"
    if e:
        raise ApiError("Dữ liệu không hợp lệ", e)

    nv = NghiepVu.objects.create(
        ma_nv=next_code(NghiepVu, "ma_nv", "NV", 6), khach_hang=KhachHang.objects.get(pk=data["maKH"]),
        loai_nv=data["loaiNV"], trang_thai="Tiếp nhận", ngay_tiep_nhan=now(), han_xu_ly=to_date(han),
        uu_tien=data.get("uuTien") or "Trung bình", gia_tri=gia_tri, noi_dung=data.get("noiDung") or "",
        nguoi_xu_ly=user, ngay_cap_nhat=now())
    _log(nv, user, None, "Tiếp nhận", "Tạo mới nghiệp vụ")
    # Sinh danh mục chứng từ bắt buộc theo loại nghiệp vụ
    for i, ten in enumerate(catalog.LOAI_NV[nv.loai_nv]["hoSo"]):
        HoSo.objects.create(ma_hs=next_code(HoSo, "ma_hs", "HS", 6), nghiep_vu=nv, ten_tai_lieu=ten,
                            loai="Giấy tờ tùy thân" if i == 0 else "Chứng từ nghiệp vụ", trang_thai="Chưa nhận",
                            nguoi_cap_nhat=user)
    return nv.to_dict()


def kiem_tra_chuyen_trang_thai(nv, den: str, ghi_chu: str, du_ho_so: bool):
    """Trả về thông báo lỗi nếu không được phép chuyển, None nếu hợp lệ (tách riêng để kiểm thử)."""
    if den not in catalog.CHUYEN_TRANG_THAI.get(nv.trang_thai, []):
        return f'Không thể chuyển từ "{nv.trang_thai}" sang "{den}"'
    if den in catalog.CAN_DU_HO_SO and not du_ho_so:
        return f'Hồ sơ chưa đầy đủ chứng từ - không thể chuyển sang "{den}"'
    if den == "Hoàn tất" and catalog.LOAI_NV[nv.loai_nv]["canPheDuyet"] and nv.trang_thai != "Chờ phê duyệt":
        return 'Nghiệp vụ này cần qua bước "Chờ phê duyệt" trước khi hoàn tất'
    if den in catalog.CAN_LY_DO and not ghi_chu:
        return "Vui lòng nhập lý do / ghi chú"
    return None


@transaction.atomic
def change_status(user, ma_nv, den: str, ghi_chu: str = "") -> dict:
    nv = _get_nv(user, ma_nv)
    loi = kiem_tra_chuyen_trang_thai(nv, den, ghi_chu, ho_so_stats(ma_nv)["du"])
    if loi:
        raise ApiError(loi)
    _log(nv, user, nv.trang_thai, den, ghi_chu)
    nv.trang_thai, nv.ngay_cap_nhat = den, now()
    nv.save(update_fields=["trang_thai", "ngay_cap_nhat"])
    kpi = ghi_nhan_kpi(nv, user) if den == "Hoàn tất" else None
    return {"nv": nv.to_dict(), "kpi": kpi.to_dict() if kpi else None}


def list_ho_so(user, q="", trang_thai="") -> list:
    qs = HoSo.objects.select_related("nghiep_vu__khach_hang").filter(nghiep_vu__khach_hang_id__in=my_customer_ids(user))
    if trang_thai:
        qs = qs.filter(trang_thai=trang_thai)
    out = []
    for h in qs:
        nv = h.nghiep_vu
        d = h.to_dict() | {"loaiNV": nv.loai_nv, "trangThaiNV": nv.trang_thai, "maKH": nv.khach_hang_id,
                           "tenKH": nv.khach_hang.ho_ten, "hanXuLy": nv.to_dict()["hanXuLy"]}
        if q and norm(q) not in norm(f"{h.ma_hs} {h.nghiep_vu_id} {d['tenKH']} {h.ten_tai_lieu} {nv.loai_nv}"):
            continue
        out.append(d)
    return out


@transaction.atomic
def update_ho_so(user, ma_hs, trang_thai: str, ghi_chu=None) -> dict:
    h = HoSo.objects.select_related("nghiep_vu").filter(ma_hs=ma_hs, nghiep_vu__khach_hang_id__in=my_customer_ids(user)).first()
    if not h:
        raise ApiError("Không tìm thấy hồ sơ", status=404)
    if trang_thai not in catalog.TRANG_THAI_HO_SO:
        raise ApiError("Trạng thái chứng từ không hợp lệ")
    cu = h.trang_thai
    h.trang_thai = trang_thai
    if ghi_chu is not None:
        h.ghi_chu = ghi_chu
    h.ngay_nhan = now() if trang_thai == "Đã nhận" else None
    h.nguoi_cap_nhat = user
    h.save()
    if cu != trang_thai:
        _log(h.nghiep_vu, user, None, None, f'Chứng từ "{h.ten_tai_lieu}": {cu} → {trang_thai}', loai="hoso")
    return h.to_dict()
