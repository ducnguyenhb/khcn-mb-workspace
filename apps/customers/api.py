"""REST API khách hàng: /api/customers"""
from apps.core.scope import my_customers
from apps.core.utils import api_view, body, ok

from . import services


@api_view(["GET", "POST"])
def customers(request):
    if request.method == "POST":                               # POST /api/customers
        return ok(services.save_customer(request.user, body(request)), status=201)
    g = request.GET                                            # GET /api/customers?q=&phanKhuc=&loc=
    return ok(services.list_customers(request.user, g.get("q", ""), g.get("phanKhuc", ""), g.get("loc", "")))


@api_view(["GET", "PUT"])
def customer_detail(request, ma_kh):
    if request.method == "PUT":                                # PUT /api/customers/{id}
        return ok(services.save_customer(request.user, body(request), ma_kh))
    return ok(services.get_customer(request.user, ma_kh))      # GET /api/customers/{id}  (hồ sơ 360°)


@api_view(["GET"])
def customers_lite(request):
    return ok([{"maKH": k.ma_kh, "hoTen": k.ho_ten} for k in my_customers(request.user)])
