"""
Phạm vi dữ liệu theo người dùng (phân quyền theo dữ liệu - mục 3.5.6):
- Chuyên viên chỉ thấy khách hàng do mình phụ trách và dữ liệu liên quan.
- Quản lý thấy toàn bộ khách hàng của phòng.
"""
from apps.customers.models import KhachHang


def my_customers(user):
    qs = KhachHang.objects.all()
    return qs if getattr(user, "la_quan_ly", False) else qs.filter(chuyen_vien=user)


def my_customer_ids(user) -> set:
    return set(my_customers(user).values_list("ma_kh", flat=True))


def can_access_customer(user, ma_kh) -> bool:
    return my_customers(user).filter(ma_kh=ma_kh).exists()


def js_round(x: float) -> int:
    """Làm tròn giống Math.round của JavaScript (Python round() làm tròn kiểu ngân hàng)."""
    import math
    return int(math.floor(x + 0.5))
