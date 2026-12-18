"""
Cấu hình Django cho hệ thống KHCN Workspace
(Hệ thống hỗ trợ xử lý công việc cho chuyên viên KHCN - MB).

- CSDL: SQLite (tệp db.sqlite3) - không cần cài đặt thêm.
- File .env (không bắt buộc, xem .env.example) chỉ dùng để đổi khóa bí mật / chế độ DEBUG khi triển khai.
"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def _load_env_file():
    """Đọc file .env đơn giản (KEY=VALUE) nếu có - không cần thư viện ngoài."""
    env_path = BASE_DIR / ".env"
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())


_load_env_file()

SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "dev-only-khcn-workspace-khoa-luan-2026-doi-khi-trien-khai")
DEBUG = os.environ.get("DJANGO_DEBUG", "1") == "1"
ALLOWED_HOSTS = os.environ.get("DJANGO_ALLOWED_HOSTS", "127.0.0.1,localhost,testserver").split(",")

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Các module nghiệp vụ của hệ thống
    "apps.core",
    "apps.accounts",
    "apps.customers",
    "apps.operations",
    "apps.worklist",
    "apps.kpi",
    "apps.alerts",
    "apps.library",
    "apps.ai",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "apps.core.context_processors.workspace",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# ---------------- Cơ sở dữ liệu ----------------
# SQLite: toàn bộ CSDL nằm trong 1 tệp db.sqlite3 ở thư mục gốc dự án, không cần cài đặt máy chủ CSDL.
# Tệp được tạo bằng lệnh  python manage.py migrate ; sao lưu = sao chép tệp này.
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
AUTH_USER_MODEL = "accounts.ChuyenVien"

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 6}},
]

LOGIN_URL = "accounts:login"
LOGIN_REDIRECT_URL = "core:dashboard"
LOGOUT_REDIRECT_URL = "accounts:login"

# ---------------- Ngôn ngữ, múi giờ ----------------
LANGUAGE_CODE = "vi"
TIME_ZONE = "Asia/Ho_Chi_Minh"
USE_I18N = True
USE_TZ = True

# ---------------- Static / media ----------------
STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"
DATA_UPLOAD_MAX_MEMORY_SIZE = 8 * 1024 * 1024   # tài liệu tải lên ≤ 3 MB (base64 ~ 4 MB)

# ---------------- Tham số nghiệp vụ ----------------
KHCN = {
    "KPI_MUC_TIEU_THANG": 230,       # mục tiêu KPI mặc định / tháng (mô phỏng)
    "NGUONG_BIEN_DONG_LON": 500_000_000,
    "SO_NGAY_DAO_HAN_CANH_BAO": 7,
    "TAI_LIEU_MAX_BYTES": 3 * 1024 * 1024,
}
X_FRAME_OPTIONS = "SAMEORIGIN"   # cho phép xem trước PDF tải lên trong iframe cùng nguồn
