"""REST API nghiệp vụ (/api/transactions) và hồ sơ chứng từ (/api/documents)."""
from apps.core.utils import api_view, body, ok

from . import services


@api_view(["GET", "POST"])
def transactions(request):
    if request.method == "POST":                                                   # POST /api/transactions
        return ok(services.create_nghiep_vu(request.user, body(request)), status=201)
    g = request.GET                                                                # GET /api/transactions?q=&loai=&trangThai=
    return ok(services.list_nghiep_vu(request.user, g.get("q", ""), g.get("loai", ""), g.get("trangThai", ""),
                                      chi_dang_xu_ly=g.get("open") == "1"))


@api_view(["GET"])
def transaction_detail(request, ma_nv):                                            # GET /api/transactions/{id}
    return ok(services.get_nghiep_vu(request.user, ma_nv))


@api_view(["PUT"])
def transaction_status(request, ma_nv):                                            # PUT /api/transactions/{id}/status
    d = body(request)
    return ok(services.change_status(request.user, ma_nv, d.get("trangThai", ""), (d.get("ghiChu") or "").strip()))


@api_view(["GET"])
def documents(request):                                                            # GET /api/documents?q=&trangThai=
    g = request.GET
    return ok(services.list_ho_so(request.user, g.get("q", ""), g.get("trangThai", "")))


@api_view(["PUT"])
def document_update(request, ma_hs):                                               # PUT /api/documents/{id}
    d = body(request)
    return ok(services.update_ho_so(request.user, ma_hs, d.get("trangThai", ""), d.get("ghiChu")))
