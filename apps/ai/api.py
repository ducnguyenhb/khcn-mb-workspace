"""REST API AI hỗ trợ: /api/ai/..."""
from apps.core.utils import api_view, ok

from . import services


@api_view(["GET"])
def customer_summary(request, ma_kh):          # GET /api/ai/customer-summary/{maKH}
    return ok(services.customer_summary(request.user, ma_kh))


@api_view(["GET"])
def kpi_forecast(request):                     # GET /api/ai/kpi-forecast
    return ok(services.kpi_forecast(request.user))


@api_view(["GET"])
def priorities(request):                       # GET /api/ai/priorities
    return ok(services.priorities(request.user))


@api_view(["GET"])
def docs_search(request):                      # GET /api/ai/docs/search?q=
    return ok(services.search_docs(request.GET.get("q", "")))
