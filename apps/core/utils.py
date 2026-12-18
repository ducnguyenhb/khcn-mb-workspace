"""
Tiện ích dùng chung cho Backend:
- Ngày giờ (hôm nay, số ngày so với hôm nay, định dạng ISO trả cho Frontend).
- Chuẩn hóa chuỗi tiếng Việt không dấu để tìm kiếm.
- Sinh mã nghiệp vụ dạng tiền tố + số (KH000001, NV000001...).
- Định dạng tiền tệ rút gọn (1,5 tỷ / 850 tr) dùng trong cảnh báo và AI.
- Decorator / hàm trả lỗi cho REST API.
"""
import json
import re
import unicodedata
from datetime import date, datetime
from functools import wraps

from django.http import JsonResponse
from django.utils import timezone


# ---------------- Ngày giờ ----------------
def today() -> date:
    return timezone.localdate()


def now() -> datetime:
    return timezone.now()


def to_date(v):
    if v is None or v == "":
        return None
    if isinstance(v, datetime):
        return timezone.localtime(v).date() if timezone.is_aware(v) else v.date()
    if isinstance(v, date):
        return v
    s = str(v)
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
        return date.fromisoformat(s)
    return to_date(datetime.fromisoformat(s.replace("Z", "+00:00")))


def days_from_today(v):
    """Số ngày từ hôm nay tới ngày v (âm = đã qua) - giống U.daysFromToday ở Frontend."""
    d = to_date(v)
    return None if d is None else (d - today()).days


def iso(v):
    """Chuẩn hóa giá trị ngày/giờ thành chuỗi ISO cho JSON."""
    if v is None:
        return None
    if isinstance(v, datetime):
        return timezone.localtime(v).isoformat(timespec="seconds") if timezone.is_aware(v) else v.isoformat()
    if isinstance(v, date):
        return v.isoformat()
    return v


def fmt_date(v):
    d = to_date(v)
    return d.strftime("%d/%m/%Y") if d else "—"


def fmt_datetime(v):
    if isinstance(v, datetime):
        v = timezone.localtime(v) if timezone.is_aware(v) else v
        return v.strftime("%d/%m %H:%M")
    return fmt_date(v)


def age(ngay_sinh) -> int:
    d, t = to_date(ngay_sinh), today()
    return t.year - d.year - ((t.month, t.day) < (d.month, d.day))


# ---------------- Chuỗi ----------------
def norm(s) -> str:
    """Chữ thường + bỏ dấu tiếng Việt: 'Chuyển tiền' -> 'chuyen tien'."""
    s = unicodedata.normalize("NFD", str(s or "").lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return s.replace("đ", "d")


def _vi_number(x: float, digits: int) -> str:
    s = f"{x:,.{digits}f}".rstrip("0").rstrip(".") if digits else f"{x:,.0f}"
    return s.replace(",", "_").replace(".", ",").replace("_", ".")


def fmt_short(n) -> str:
    """Rút gọn số tiền: 1,25 tỷ / 850 tr."""
    if n is None:
        return "—"
    a, s = abs(n), "-" if n < 0 else ""
    if a >= 1e9:
        return s + _vi_number(a / 1e9, 2) + " tỷ"
    if a >= 1e6:
        return s + _vi_number(a / 1e6, 1) + " tr"
    return s + _vi_number(a, 0) + " ₫"


def fmt_money(n) -> str:
    return "—" if n is None else _vi_number(round(n), 0) + " ₫"


# ---------------- Sinh mã ----------------
def next_code(model, field: str, prefix: str, width: int) -> str:
    """Mã kế tiếp: lấy số lớn nhất hiện có của trường `field` + 1."""
    mx = 0
    for v in model.objects.values_list(field, flat=True):
        digits = re.sub(r"\D", "", str(v))
        if digits:
            mx = max(mx, int(digits))
    return f"{prefix}{mx + 1:0{width}d}"


# ---------------- REST API helpers ----------------
class ApiError(Exception):
    """Lỗi nghiệp vụ trả về Frontend dạng {message, errors} với HTTP status."""

    def __init__(self, message, errors=None, status=400):
        super().__init__(message)
        self.message, self.errors, self.status = message, errors or {}, status


def ok(data, status=200):
    return JsonResponse(data, status=status, safe=False, json_dumps_params={"ensure_ascii": False})


def fail(message, errors=None, status=400):
    return JsonResponse({"message": message, "errors": errors or {}}, status=status, json_dumps_params={"ensure_ascii": False})


def body(request) -> dict:
    if not request.body:
        return {}
    try:
        return json.loads(request.body.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        raise ApiError("Dữ liệu gửi lên không phải JSON hợp lệ")


def api_view(methods=("GET",)):
    """
    Decorator cho REST API:
    - Bắt buộc đăng nhập (trả 401 JSON thay vì chuyển trang).
    - Giới hạn phương thức HTTP (405).
    - Chuyển ApiError thành response lỗi JSON.
    """
    def deco(fn):
        @wraps(fn)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return fail("Phiên đăng nhập đã hết hạn, vui lòng đăng nhập lại", status=401)
            if request.method not in methods:
                return fail(f"Phương thức {request.method} không được hỗ trợ", status=405)
            try:
                return fn(request, *args, **kwargs)
            except ApiError as e:
                return fail(e.message, e.errors, e.status)
        return wrapper
    return deco
