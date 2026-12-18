"""Tổng hợp cho Dashboard, tìm kiếm nhanh và số đếm trên menu."""
from apps.alerts.services import open_alerts
from apps.core import catalog
from apps.core.scope import my_customers
from apps.core.utils import days_from_today, norm
from apps.kpi.services import compute_kpi
from apps.operations.models import NghiepVu
from apps.operations.services import list_nghiep_vu
from apps.worklist.models import CongViec
from apps.worklist.services import viec_hom_nay


def dashboard(user) -> dict:
    nv_dang = list_nghiep_vu(user, chi_dang_xu_ly=True)
    return {
        "viecHomNay": viec_hom_nay(user), "nvDang": nv_dang, "alerts": open_alerts(user), "kpi": compute_kpi(user),
        "soKH": my_customers(user).count(),
        "nvTheoTrangThai": [{"trangThai": t, "so": sum(1 for n in nv_dang if n["trangThai"] == t)} for t in catalog.TRANG_THAI_NV[:4]],
    }


def badge_counts(user) -> dict:
    a = open_alerts(user)
    viec = sum(1 for c in CongViec.objects.filter(nguoi_thuc_hien=user).exclude(trang_thai="Hoàn thành")
               if days_from_today(c.deadline) <= 0)
    return {"canhBao": len(a), "canhBaoCao": sum(1 for x in a if x["mucDo"] == "Cao"), "viecHomNay": viec}


def quick_search(user, q: str) -> list:
    nq = norm(q)
    if len(nq) < 2:
        return []
    r = []
    khs = list(my_customers(user))
    for k in [k for k in khs if nq in norm(f"{k.ma_kh} {k.ho_ten} {k.so_dien_thoai} {k.cccd}")][:6]:
        r.append({"loai": "Khách hàng", "ten": k.ho_ten, "sub": f"{k.ma_kh} · {k.so_dien_thoai}", "link": f"/khach-hang-360/?id={k.ma_kh}"})
    nvs = NghiepVu.objects.select_related("khach_hang").filter(khach_hang__in=khs)
    for n in [n for n in nvs if nq in norm(f"{n.ma_nv} {n.loai_nv} {n.khach_hang.ho_ten}")][:5]:
        r.append({"loai": "Nghiệp vụ", "ten": f"{n.loai_nv} - {n.khach_hang.ho_ten}", "sub": f"{n.ma_nv} · {n.trang_thai}",
                  "link": f"/nghiep-vu/?id={n.ma_nv}"})
    return r
