"""Dữ liệu dùng chung cho mọi template: menu, số đếm (badge), danh mục cho JavaScript."""
from apps.core import catalog

NAV = [
    {"group": "Tổng quan"},
    {"key": "dashboard", "url": "core:dashboard", "icon": "home", "text": "Dashboard"},
    {"key": "cong-viec", "url": "core:cong_viec", "icon": "check", "text": "Công việc & ghi chú", "badge": "viecHomNay"},
    {"key": "canh-bao", "url": "core:canh_bao", "icon": "bell", "text": "Cảnh báo", "badge": "canhBao"},
    {"group": "Nghiệp vụ"},
    {"key": "khach-hang", "url": "core:khach_hang", "icon": "users", "text": "Khách hàng"},
    {"key": "nghiep-vu", "url": "core:nghiep_vu", "icon": "briefcase", "text": "Nghiệp vụ"},
    {"key": "ho-so", "url": "core:ho_so", "icon": "file", "text": "Hồ sơ / chứng từ"},
    {"key": "tai-lieu", "url": "core:tai_lieu", "icon": "book", "text": "Tài liệu"},
    {"group": "Hiệu quả & hỗ trợ"},
    {"key": "kpi", "url": "core:kpi", "icon": "chart", "text": "KPI"},
    {"key": "ai", "url": "core:ai_ho_tro", "icon": "spark", "text": "AI hỗ trợ"},
]


def workspace(request):
    user = getattr(request, "user", None)
    if not user or not user.is_authenticated or not hasattr(user, "ma_cv"):
        return {}
    from apps.core.services import badge_counts
    from apps.kpi.services import muc_tieu_thang
    badges = badge_counts(user)
    nav = [dict(n, count=badges.get(n.get("badge"), 0)) for n in NAV]
    return {
        "nav": nav, "badges": badges, "app_user": user.to_dict(),
        "js_globals": {"DANH_MUC": catalog.danh_muc(muc_tieu_thang(user)), "LOAI_TAI_LIEU": catalog.LOAI_TAI_LIEU,
                       "NHOM_NGHIEP_VU_TL": catalog.NHOM_NGHIEP_VU_TL},
    }
