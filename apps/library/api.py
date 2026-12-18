"""REST API kho tài liệu: /api/library"""
from django.http import FileResponse, Http404

from apps.core.utils import api_view, body, ok

from . import services
from .models import TaiLieu


@api_view(["GET", "POST"])
def library(request):
    if request.method == "POST":                                    # POST /api/library (tải tài liệu lên)
        return ok(services.add(request.user, body(request)), status=201)
    g = request.GET                                                 # GET /api/library?q=&loai=&nghiepVu=&dinhDang=&sapXep=
    return ok(services.search(request.user, g.get("q", ""), g.get("loai", ""), g.get("nghiepVu", ""), g.get("dinhDang", ""),
                              g.get("chiYeuThich") in ("1", "true"), g.get("ganDay") in ("1", "true"), g.get("sapXep", "lienquan")))


@api_view(["GET"])
def stats(request):
    return ok(services.stats(request.user))


@api_view(["GET"])
def form_map(request):
    return ok(services.form_map())


@api_view(["GET", "DELETE"])
def detail(request, ma):
    if request.method == "DELETE":
        services.delete(request.user, ma)
        return ok(True)
    return ok(services.detail(request.user, ma, request.GET.get("view", "1") != "0"))


@api_view(["PUT"])
def favorite(request, ma):
    return ok(services.toggle_favorite(request.user, ma))


@api_view(["GET"])
def download(request, ma):
    t = TaiLieu.objects.filter(ma=ma).first()
    if not t or not t.tep:
        raise Http404
    return FileResponse(t.tep.open("rb"), as_attachment=request.GET.get("inline") != "1", filename=t.ten_tep)
