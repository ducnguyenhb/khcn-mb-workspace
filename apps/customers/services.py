"""QUẢN LÝ KHÁCH HÀNG & HỒ SƠ KHÁCH HÀNG 360° (mục 3.4.1)."""
import re

from apps.alerts.services import open_alerts
from apps.core.scope import my_customers
from apps.core.utils import ApiError, age, next_code, norm, to_date, today
from apps.operations.services import _ho_so_map, ho_so_stats

from .models import KhachHang


def list_customers(user, q="", phan_khuc="", loc="") -> list:
    khs = list(my_customers(user).prefetch_related("tai_khoan", "tien_gui", "khoan_vay", "the", "dich_vu", "nghiep_vu"))
    alerts = open_alerts(user)
    out = []
    for k in khs:
        tg, kv = list(k.tien_gui.all()), list(k.khoan_vay.all())
        d = k.to_dict() | {
            "soSanPham": len(k.tai_khoan.all()) + len(tg) + len(kv) + len(k.the.all())
                         + sum(1 for v in k.dich_vu.all() if v.trang_thai == "Đang sử dụng"),
            "tongTienGui": sum(t.so_tien for t in tg), "duNo": sum(v.du_no for v in kv),
            "nvDangXuLy": sum(1 for n in k.nghiep_vu.all() if n.trang_thai not in ("Hoàn tất", "Từ chối")),
            "soCanhBao": sum(1 for a in alerts if a["maKH"] == k.ma_kh),
        }
        if q and norm(q) not in norm(f"{k.ma_kh} {k.ho_ten} {k.so_dien_thoai} {k.cccd}"):
            continue
        if phan_khuc and k.phan_khuc != phan_khuc:
            continue
        if loc == "canhbao" and not d["soCanhBao"]:
            continue
        if loc == "dangxuly" and not d["nvDangXuLy"]:
            continue
        out.append(d)
    return out


def get_customer(user, ma_kh) -> dict:
    """Hồ sơ khách hàng 360°: thông tin + toàn bộ sản phẩm, giao dịch, nghiệp vụ, công việc, ghi chú, cảnh báo."""
    k = my_customers(user).filter(ma_kh=ma_kh).first()
    if not k:
        raise ApiError("Không tìm thấy khách hàng", status=404)
    nvs = list(k.nghiep_vu.all())
    hs_map = _ho_so_map([n.ma_nv for n in nvs])
    return {
        "kh": k.to_dict(),
        "taiKhoan": [x.to_dict() for x in k.tai_khoan.all()],
        "tienGui": [x.to_dict() for x in k.tien_gui.all()],
        "khoanVay": [x.to_dict() for x in k.khoan_vay.all()],
        "the": [x.to_dict() for x in k.the.all()],
        "dichVu": [x.to_dict() for x in k.dich_vu.all()],
        "giaoDich": [x.to_dict() for x in k.giao_dich.order_by("-ngay")],
        "nghiepVu": sorted([n.to_dict() | {"hoSo": ho_so_stats(n.ma_nv, hs_map.get(n.ma_nv, []))} for n in nvs],
                           key=lambda d: d["ngayTiepNhan"], reverse=True),
        "congViec": [c.to_dict() for c in k.cong_viec.all()],
        "ghiChu": [g.to_dict() for g in k.ghi_chu.filter(chuyen_vien=user)],
        "canhBao": [a for a in open_alerts(user) if a["maKH"] == ma_kh],
    }


FIELDS = {"hoTen": "ho_ten", "gioiTinh": "gioi_tinh", "ngaySinh": "ngay_sinh", "cccd": "cccd", "soDienThoai": "so_dien_thoai",
          "email": "email", "diaChi": "dia_chi", "ngheNghiep": "nghe_nghiep", "phanKhuc": "phan_khuc"}


def validate_customer(data: dict, ma_kh=None) -> dict:
    e = {}
    if len(data.get("hoTen") or "") < 3:
        e["hoTen"] = "Họ tên tối thiểu 3 ký tự"
    if not re.fullmatch(r"0\d{9}", data.get("soDienThoai") or ""):
        e["soDienThoai"] = "Số điện thoại gồm 10 số, bắt đầu bằng 0"
    if not re.fullmatch(r"\d{12}", data.get("cccd") or ""):
        e["cccd"] = "CCCD gồm 12 chữ số"
    elif KhachHang.objects.filter(cccd=data["cccd"]).exclude(ma_kh=ma_kh).exists():
        e["cccd"] = "CCCD đã tồn tại trong hệ thống"
    if not data.get("ngaySinh"):
        e["ngaySinh"] = "Chọn ngày sinh"
    else:
        try:
            if age(data["ngaySinh"]) < 15:
                e["ngaySinh"] = "Khách hàng phải từ 15 tuổi"
        except ValueError:
            e["ngaySinh"] = "Ngày sinh không hợp lệ"
    if data.get("email") and not re.fullmatch(r"\S+@\S+\.\S+", data["email"]):
        e["email"] = "Email không hợp lệ"
    return e


def save_customer(user, data: dict, ma_kh=None) -> dict:
    e = validate_customer(data, ma_kh)
    if e:
        raise ApiError("Dữ liệu không hợp lệ", e)
    values = {FIELDS[k]: v for k, v in data.items() if k in FIELDS}
    values["ngay_sinh"] = to_date(values["ngay_sinh"])
    if ma_kh:
        k = my_customers(user).filter(ma_kh=ma_kh).first()
        if not k:
            raise ApiError("Không tìm thấy khách hàng", status=404)
        for f, v in values.items():
            setattr(k, f, v)
        k.save()
        return k.to_dict()
    k = KhachHang.objects.create(ma_kh=next_code(KhachHang, "ma_kh", "KH", 6), chuyen_vien=user, ngay_tao=today(), **values)
    return k.to_dict()
