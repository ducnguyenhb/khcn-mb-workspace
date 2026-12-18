"""QUẢN LÝ CÔNG VIỆC, "VIỆC CẦN LÀM HÔM NAY" VÀ GHI CHÚ."""
from apps.core.scope import my_customer_ids
from apps.core.utils import ApiError, days_from_today, next_code, now, to_date, today
from apps.customers.models import KhachHang
from apps.operations.models import NghiepVu

from .models import CongViec, GhiChu


def _task_dict(c):
    return c.to_dict() | {"tenKH": c.khach_hang.ho_ten if c.khach_hang else None,
                          "loaiNV": c.nghiep_vu.loai_nv if c.nghiep_vu else None}


def list_tasks(user) -> list:
    return [_task_dict(c) for c in CongViec.objects.select_related("khach_hang", "nghiep_vu").filter(nguoi_thuc_hien=user)]


def viec_hom_nay(user) -> list:
    """Việc chưa xong có deadline ≤ hôm nay + việc đã hoàn thành trong hôm nay."""
    out = []
    for c in CongViec.objects.select_related("khach_hang").filter(nguoi_thuc_hien=user):
        if (c.trang_thai != "Hoàn thành" and days_from_today(c.deadline) <= 0) or \
           (c.trang_thai == "Hoàn thành" and c.ngay_hoan_thanh and days_from_today(c.ngay_hoan_thanh) == 0):
            out.append(c.to_dict() | {"tenKH": c.khach_hang.ho_ten if c.khach_hang else None})
    return sorted(out, key=lambda d: (d["trangThai"] == "Hoàn thành", d["deadline"]))


def _get_task(user, ma):
    c = CongViec.objects.filter(ma_cong_viec=ma, nguoi_thuc_hien=user).first()
    if not c:
        raise ApiError("Không tìm thấy công việc", status=404)
    return c


def save_task(user, data: dict, ma=None) -> dict:
    e = {}
    if len(data.get("tieuDe") or "") < 3:
        e["tieuDe"] = "Nhập nội dung công việc"
    if not data.get("deadline"):
        e["deadline"] = "Chọn deadline"
    mine = my_customer_ids(user)
    ma_kh, ma_nv = data.get("maKH") or None, data.get("maNV") or None
    if ma_kh and ma_kh not in mine:
        e["maKH"] = "Khách hàng không thuộc phạm vi phụ trách"
    if ma_nv and not NghiepVu.objects.filter(ma_nv=ma_nv, khach_hang_id__in=mine).exists():
        e["maNV"] = "Nghiệp vụ không hợp lệ"
    if e:
        raise ApiError("Dữ liệu không hợp lệ", e)
    values = dict(tieu_de=data["tieuDe"], khach_hang=KhachHang.objects.filter(pk=ma_kh).first() if ma_kh else None,
                  nghiep_vu=NghiepVu.objects.filter(pk=ma_nv).first() if ma_nv else None,
                  uu_tien=data.get("uuTien") or "Trung bình", deadline=to_date(data["deadline"]),
                  ghi_chu=data.get("ghiChu") or "", trang_thai=data.get("trangThai") or "Chưa làm")
    if ma:
        c = _get_task(user, ma)
        for f, v in values.items():
            setattr(c, f, v)
        c.ngay_hoan_thanh = (c.ngay_hoan_thanh or now()) if c.trang_thai == "Hoàn thành" else None
        c.save()
    else:
        c = CongViec.objects.create(ma_cong_viec=next_code(CongViec, "ma_cong_viec", "CVI", 5), nguoi_thuc_hien=user,
                                    ngay_bat_dau=today(), ngay_hoan_thanh=None, **values)
    return c.to_dict()


def set_task_status(user, ma, trang_thai) -> dict:
    if trang_thai not in ("Chưa làm", "Đang làm", "Hoàn thành"):
        raise ApiError("Trạng thái không hợp lệ")
    c = _get_task(user, ma)
    c.trang_thai = trang_thai
    c.ngay_hoan_thanh = now() if trang_thai == "Hoàn thành" else None
    c.save()
    return c.to_dict()


def delete_task(user, ma):
    _get_task(user, ma).delete()


# ---------------- Ghi chú ----------------
def list_notes(user) -> list:
    notes = GhiChu.objects.select_related("khach_hang").filter(chuyen_vien=user)
    notes = sorted(notes, key=lambda n: (not n.ghim, -n.ngay_tao.timestamp()))
    return [n.to_dict() | {"tenKH": n.khach_hang.ho_ten if n.khach_hang else None} for n in notes]


def add_note(user, noi_dung, ma_kh=None) -> dict:
    if not (noi_dung or "").strip():
        raise ApiError("Nội dung trống")
    if ma_kh and ma_kh not in my_customer_ids(user):
        raise ApiError("Khách hàng không thuộc phạm vi phụ trách")
    n = GhiChu.objects.create(ma_gc=next_code(GhiChu, "ma_gc", "GC", 3), chuyen_vien=user, noi_dung=noi_dung.strip(),
                              khach_hang_id=ma_kh or None, ngay_tao=now())
    return n.to_dict()


def _get_note(user, ma):
    n = GhiChu.objects.filter(ma_gc=ma, chuyen_vien=user).first()
    if not n:
        raise ApiError("Không tìm thấy ghi chú", status=404)
    return n


def toggle_pin(user, ma) -> dict:
    n = _get_note(user, ma)
    n.ghim = not n.ghim
    n.save()
    return n.to_dict()


def delete_note(user, ma):
    _get_note(user, ma).delete()
