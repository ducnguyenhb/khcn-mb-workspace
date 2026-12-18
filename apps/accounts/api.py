"""API xác thực: đăng nhập / đăng xuất / thông tin người dùng (dùng cho Postman và kiểm thử API)."""
from django.contrib.auth import authenticate, login, logout
from django.views.decorators.http import require_POST

from apps.core.utils import api_view, body, fail, ok


@require_POST
def login_api(request):
    """POST /api/auth/login  {username, password} -> thông tin chuyên viên + cookie phiên."""
    data = body(request)
    user = authenticate(request, username=data.get("username", ""), password=data.get("password", ""))
    if not user:
        return fail("Tên đăng nhập hoặc mật khẩu không đúng", status=401)
    login(request, user)
    return ok(user.to_dict())


@require_POST
def logout_api(request):
    logout(request)
    return ok(True)


@api_view(["GET"])
def me(request):
    return ok(request.user.to_dict())
