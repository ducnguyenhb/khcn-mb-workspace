"""REST API dùng chung: dashboard, tìm kiếm nhanh, số đếm menu, danh mục, khôi phục dữ liệu demo."""
from django.conf import settings

from apps.core import catalog
from apps.kpi.services import muc_tieu_thang

from . import services
from .utils import api_view, ok


@api_view(["GET"])
def dashboard(request):                               # GET /api/dashboard
    return ok(services.dashboard(request.user))


@api_view(["GET"])
def search(request):                                  # GET /api/search?q=
    return ok(services.quick_search(request.user, request.GET.get("q", "")))


@api_view(["GET"])
def badges(request):                                  # GET /api/badges
    return ok(services.badge_counts(request.user))


@api_view(["GET"])
def catalog_api(request):                             # GET /api/catalog
    return ok(catalog.danh_muc(muc_tieu_thang(request.user)))


@api_view(["POST"])
def demo_reset(request):                              # POST /api/demo/reset  (chỉ dùng khi DEBUG)
    if not settings.DEBUG:
        return ok({"message": "Chỉ khả dụng ở chế độ demo"}, status=403)
    from .management.commands.seed_demo import seed_database
    seed_database()
    return ok(True)
