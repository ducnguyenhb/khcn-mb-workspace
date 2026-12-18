# Danh sách REST API (tiền tố `/api`)

Xác thực bằng cookie phiên Django. Mọi API (trừ đăng nhập) yêu cầu đăng nhập – chưa đăng nhập trả `401`. Các phương thức POST/PUT/DELETE cần header `X-CSRFToken` (lấy từ cookie `csrftoken`). Lỗi nghiệp vụ trả `400` dạng `{"message": "...", "errors": {"tenTruong": "..."}}`.

| Nhóm | Phương thức & đường dẫn | Mô tả |
|---|---|---|
| Xác thực | `POST /api/auth/login` | Đăng nhập `{username, password}` |
| | `POST /api/auth/logout` | Đăng xuất |
| | `GET /api/auth/me` | Thông tin người dùng hiện tại |
| Khách hàng | `GET /api/customers/?q=&phanKhuc=&loc=canhbao\|dangxuly` | Danh sách KH phụ trách (kèm số sản phẩm, tiền gửi, dư nợ, cảnh báo) |
| | `POST /api/customers/` | Thêm KH (kiểm tra họ tên, SĐT, CCCD 12 số – không trùng, tuổi ≥ 15, email) |
| | `GET /api/customers/{maKH}` | Hồ sơ 360°: tài khoản, tiền gửi, vay, thẻ, dịch vụ, giao dịch, nghiệp vụ, công việc, ghi chú, cảnh báo |
| | `PUT /api/customers/{maKH}` | Cập nhật KH |
| | `GET /api/customers/lite` | Danh sách rút gọn (mã, tên) cho ô chọn |
| Nghiệp vụ | `GET /api/transactions?q=&loai=&trangThai=&open=1` | Danh sách nghiệp vụ (kèm tiến độ chứng từ) |
| | `POST /api/transactions` | Tạo nghiệp vụ – tự sinh danh mục chứng từ theo loại |
| | `GET /api/transactions/{maNV}` | Chi tiết: chứng từ, lịch sử, công việc, trạng thái được phép chuyển |
| | `PUT /api/transactions/{maNV}/status` | Chuyển trạng thái `{trangThai, ghiChu}` – kiểm tra luồng, đủ hồ sơ, phê duyệt, lý do; Hoàn tất → cộng KPI |
| Hồ sơ | `GET /api/documents?q=&trangThai=` | Danh sách chứng từ |
| | `PUT /api/documents/{maHS}` | Cập nhật trạng thái chứng từ (ghi lịch sử) |
| Công việc | `GET/POST /api/tasks` · `PUT/DELETE /api/tasks/{id}` · `PUT /api/tasks/{id}/status` | Quản lý công việc |
| Ghi chú | `GET/POST /api/notes` · `DELETE /api/notes/{id}` · `PUT /api/notes/{id}/pin` | Ghi chú cá nhân |
| KPI | `GET /api/kpi/` | Mục tiêu, đạt, thiếu, tỷ lệ, mức độ, theo nhóm, lũy kế theo ngày, lịch sử 6 tháng |
| Cảnh báo | `GET /api/alerts/` · `PUT /api/alerts/{id}/resolve` `{undo}` | Cảnh báo sinh tự động; đánh dấu đã xử lý / mở lại |
| Tổng hợp | `GET /api/dashboard` · `GET /api/search?q=` · `GET /api/badges` · `GET /api/catalog` | Dashboard, tìm nhanh, số đếm menu, danh mục |
| Tài liệu | `GET /api/library/?q=&loai=&nghiepVu=&dinhDang=&chiYeuThich=&ganDay=&sapXep=` | Tìm kiếm có chấm điểm, không phân biệt dấu, hiểu từ đồng nghĩa |
| | `GET /api/library/stats` · `GET /api/library/form-map` | Thống kê; bản đồ chứng từ → biểu mẫu |
| | `GET /api/library/{id}` · `PUT /api/library/{id}/favorite` · `DELETE /api/library/{id}` | Chi tiết (tăng lượt xem), yêu thích, xóa (chỉ tài liệu tải lên) |
| | `POST /api/library/` · `GET /api/library/{id}/file` | Tải tài liệu lên (≤ 3 MB, base64) / tải tệp về |
| AI | `GET /api/ai/customer-summary/{maKH}` | Tóm tắt khách hàng + điểm cần chú ý + gợi ý |
| | `GET /api/ai/kpi-forecast` | Dự báo KPI (ngoại suy + hồi quy tuyến tính scikit-learn) |
| | `GET /api/ai/priorities` | 10 việc nên ưu tiên (chấm điểm) |
| | `GET /api/ai/docs/search?q=` | Tra cứu tài liệu bằng TF-IDF + cosine |
| Demo | `POST /api/demo/reset` | Nạp lại dữ liệu giả lập (chỉ khi DEBUG) |
