"""
Các TRANG GIAO DIỆN (Django Templates).
Mỗi view chỉ trả template của màn hình; khung chung (sidebar, topbar, số đếm) được dựng sẵn ở base.html
phía máy chủ. Dữ liệu động của từng màn hình được JavaScript lấy qua REST API /api/...
"""
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

PAGES = {
    # key: (template, tiêu đề, mô tả, menu active)
    "dashboard": ("pages/dashboard.html", "Tổng quan công việc", "Tổng quan công việc, việc cần làm hôm nay, cảnh báo và tiến độ KPI", "dashboard"),
    "khach-hang": ("pages/khach-hang.html", "Quản lý khách hàng", "Danh sách khách hàng do bạn phụ trách", "khach-hang"),
    "khach-hang-360": ("pages/khach-hang-360.html", "Hồ sơ khách hàng 360°", "Toàn bộ thông tin, sản phẩm, nghiệp vụ và công việc của khách hàng", "khach-hang"),
    "nghiep-vu": ("pages/nghiep-vu.html", "Quản lý nghiệp vụ", "Theo dõi trạng thái xử lý: Tiếp nhận → Đang xử lý → Chờ bổ sung → Chờ phê duyệt → Hoàn tất", "nghiep-vu"),
    "ho-so": ("pages/ho-so.html", "Quản lý hồ sơ / chứng từ", "Theo dõi chứng từ đã nhận, còn thiếu và cần bổ sung của từng nghiệp vụ", "ho-so"),
    "cong-viec": ("pages/cong-viec.html", "Công việc & ghi chú", "Quản lý công việc, deadline và ghi chú cá nhân", "cong-viec"),
    "kpi": ("pages/kpi.html", "Theo dõi KPI", "Mục tiêu, điểm đã đạt, điểm còn thiếu và tiến độ theo nhóm hoạt động", "kpi"),
    "canh-bao": ("pages/canh-bao.html", "Cảnh báo", "Các trường hợp cần chú ý được hệ thống tự động phát hiện theo quy tắc", "canh-bao"),
    "ai-ho-tro": ("pages/ai-ho-tro.html", "AI hỗ trợ", "Tóm tắt khách hàng, dự báo KPI, gợi ý ưu tiên và tra cứu quy trình", "ai"),
    "tai-lieu": ("pages/tai-lieu.html", "Kho tài liệu", "Biểu mẫu, chứng từ mẫu, quy trình, quy định và biểu phí – tra cứu theo tên, mục đích, nghiệp vụ", "tai-lieu"),
}


def home(request):
    return redirect("core:dashboard" if request.user.is_authenticated else "accounts:login")


def make_page(key):
    template, title, sub, active = PAGES[key]

    @login_required
    def view(request):
        return render(request, template, {"page_key": key, "page_title": title, "page_sub": sub, "active": active})
    view.__name__ = key.replace("-", "_")
    return view
