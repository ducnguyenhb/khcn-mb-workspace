"""Trang đăng nhập / đăng xuất (Django Templates + form POST, có CSRF)."""
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods


@require_http_methods(["GET", "POST"])
def login_view(request):
    if request.user.is_authenticated:
        return redirect("core:dashboard")
    ctx = {"username": ""}
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        ctx["username"] = username
        errors = {}
        if not username:
            errors["username"] = "Nhập tên đăng nhập"
        if not password:
            errors["password"] = "Nhập mật khẩu"
        if not errors:
            user = authenticate(request, username=username, password=password)
            if user:
                login(request, user)
                return redirect(request.GET.get("next") or "core:dashboard")
            errors["login"] = "Tên đăng nhập hoặc mật khẩu không đúng"
        ctx["errors"] = errors
    return render(request, "accounts/login.html", ctx)


def logout_view(request):
    logout(request)
    messages.info(request, "Bạn đã đăng xuất.")
    return redirect("accounts:login")
