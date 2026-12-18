from apps.core.utils import api_view, ok

from .services import compute_kpi


@api_view(["GET"])
def kpi(request):                                    # GET /api/kpi
    return ok(compute_kpi(request.user))
