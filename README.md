# KHCN Workspace – Hệ thống hỗ trợ xử lý công việc cho chuyên viên KHCN (MB)

Sản phẩm khóa luận tốt nghiệp 2026. Kiến trúc: **Python/Django làm Backend + REST API**, giao diện **Django Templates + HTML/CSS/JavaScript**, CSDL **SQLite** (một tệp `db.sqlite3`, không cần cài máy chủ CSDL), mô-đun **AI/ML bằng scikit-learn** chạy chung Backend.

> Toàn bộ dữ liệu là **giả lập**, không phải dữ liệu thật của ngân hàng.

## 1. Chuẩn bị (làm một lần)
1. Cài **Python ≥ 3.10** (khi cài nhớ tích *Add python.exe to PATH*).
2. Mở thư mục dự án bằng VS Code, mở Terminal (Ctrl+`) và gõ:
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate      # tạo tệp db.sqlite3 với 18 bảng nghiệp vụ
python manage.py seed_demo    # nạp dữ liệu giả lập (ngày tháng dịch theo hôm nay)
```

## 2. Chạy hệ thống
- **Trong VS Code:** tab *Run and Debug* (Ctrl+Shift+D) → chọn **Django: Chạy server** → **F5** → mở `http://127.0.0.1:8000`.
- Hoặc gõ lệnh: `python manage.py runserver`. Hoặc nhấp đúp `run_demo.bat` (tự làm cả bước chuẩn bị).

| Tài khoản | Mật khẩu | Vai trò |
|---|---|---|
| `cv.ha` | 123456 | Chuyên viên chính (22 khách hàng, đầy đủ dữ liệu demo) |
| `cv.minh` | 123456 | Chuyên viên (2 khách hàng – dùng để kiểm tra phân quyền dữ liệu) |
| `ql.tuan` | 123456 | Quản lý (xem toàn bộ khách hàng; xem dữ liệu ở `/quan-tri/`) |
| `admin` | 123456 | Quản trị hệ thống (toàn quyền trang `/quan-tri/`) |

- **Nạp lại dữ liệu ban đầu** (sau khi đã thêm/sửa/xóa): `python manage.py seed_demo`, hoặc cấu hình **Django: Nạp lại dữ liệu giả lập** trong VS Code, hoặc `khoi_phuc_du_lieu.bat`.
- **Kiểm thử tự động** (27 ca): `python manage.py test tests` hoặc `chay_kiem_thu.bat`.
- **Xem trực tiếp CSDL:** mở tệp `db.sqlite3` bằng *DB Browser for SQLite* hoặc tiện ích *SQLite Viewer* của VS Code.
- **Sao lưu CSDL:** dừng server rồi sao chép tệp `db.sqlite3`.

## 3. Cấu trúc thư mục
```
Project Khóa Luận/
├── manage.py                 # công cụ dòng lệnh Django
├── requirements.txt          # thư viện Python
├── run_demo.bat              # chạy demo 1 chạm (Windows)
├── db.sqlite3                # CSDL SQLite (tự sinh khi chạy migrate, không đưa lên Git)
├── .vscode/launch.json       # cấu hình chạy / debug trong VS Code
├── config/                   # cấu hình dự án: settings, urls (trang + /api), wsgi
├── apps/                     # các module nghiệp vụ (mỗi module: models · services · api · admin)
│   ├── core/                 # danh mục dùng chung, tiện ích, phân quyền dữ liệu, Dashboard,
│   │                         #   tìm kiếm nhanh, trang giao diện, lệnh seed_demo
│   ├── accounts/             # CHUYENVIEN (người dùng), đăng nhập/đăng xuất
│   ├── customers/            # KHACHHANG, TAIKHOAN, TIENGUI, KHOANVAY, THE, DICHVU, GIAODICH – hồ sơ 360°
│   ├── operations/           # NGHIEPVU, LICHSU_TRANGTHAI, HOSO – luồng trạng thái, chứng từ
│   ├── worklist/             # CONGVIEC, GHICHU – "Việc cần làm hôm nay"
│   ├── kpi/                  # KPI_KY, KPI_HOATDONG – tính điểm, tiến độ, mức độ
│   ├── alerts/               # CANHBAO_XULY + bộ quy tắc sinh cảnh báo tự động
│   ├── library/              # TAILIEU, TAILIEU_TUONGTAC – kho biểu mẫu/quy trình/quy định
│   └── ai/                   # AI hỗ trợ: tóm tắt KH, dự báo KPI (scikit-learn), ưu tiên, tra cứu TF-IDF
├── templates/                # Django Templates: base.html, partials (sidebar/topbar), pages/*, accounts/login
├── static/                   # CSS, ảnh, JavaScript (api.js gọi REST API; pages/*.js cho từng màn hình)
├── data/seed_demo.json       # dữ liệu giả lập (lệnh seed_demo đọc tệp này để nạp vào CSDL)
├── docs/API.md               # danh sách REST API
└── tests/                    # kiểm thử tự động (nghiệp vụ, KPI, cảnh báo, phân quyền, API, AI)
```
Mỗi module tách 3 lớp: **models.py** (bảng CSDL – ORM) → **services.py** (quy tắc nghiệp vụ) → **api.py** (REST API JSON). Tương ứng mô hình *Controller → Service → Repository → Database* trong báo cáo.

## 4. Luồng hoạt động
Trình duyệt → Django view trả **template** (khung trang, menu, số đếm dựng sẵn ở server) → JavaScript của trang gọi **`/api/...`** (fetch, cookie phiên + CSRF) → `services.py` xử lý quy tắc → ORM → **SQLite** (`db.sqlite3`). Mô-đun AI được gọi trực tiếp trong Backend (không cần service riêng).

## 5. Quản trị
`/quan-tri/` – trang Django Admin: xem/sửa khách hàng, nghiệp vụ (kèm chứng từ, lịch sử), công việc, KPI, tài liệu, người dùng.
