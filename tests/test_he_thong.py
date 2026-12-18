"""
KIỂM THỬ TỰ ĐỘNG (mục 4.4) - chạy:  python manage.py test tests
Bao gồm: kiểm thử quy tắc nghiệp vụ, KPI, cảnh báo, phân quyền dữ liệu, REST API và mô-đun AI.
Dữ liệu được nạp bằng seed_demo (ngày tháng tương đối so với hôm nay).
"""
import json
from datetime import timedelta
from types import SimpleNamespace

from django.test import Client, TestCase

from apps.ai.services import _hoi_quy_tuyen_tinh, search_docs
from apps.core.management.commands.seed_demo import seed_database
from apps.core.utils import fmt_short, norm, today
from apps.kpi.models import KpiHoatDong
from apps.kpi.services import kpi_from_nghiep_vu, phan_loai_muc_do
from apps.operations.models import HoSo, NghiepVu
from apps.operations.services import kiem_tra_chuyen_trang_thai


class BaseTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        seed_database()

    def setUp(self):
        self.c = Client()
        self.assertTrue(self.c.login(username="cv.ha", password="123456"))

    def api(self, method, url, data=None):
        fn = getattr(self.c, method.lower())
        return fn(url, json.dumps(data) if data is not None else None, content_type="application/json")


# ---------------- 1. Quy tắc nghiệp vụ (không cần HTTP) ----------------
class QuyTacNghiepVuTest(TestCase):
    def nv(self, trang_thai, loai="Mở tài khoản"):
        return SimpleNamespace(trang_thai=trang_thai, loai_nv=loai)

    def test_luong_hop_le(self):
        self.assertIsNone(kiem_tra_chuyen_trang_thai(self.nv("Tiếp nhận"), "Đang xử lý", "", False))

    def test_khong_nhay_coc(self):
        self.assertIn("Không thể chuyển", kiem_tra_chuyen_trang_thai(self.nv("Tiếp nhận"), "Hoàn tất", "", True))

    def test_can_du_ho_so(self):
        self.assertIn("chưa đầy đủ", kiem_tra_chuyen_trang_thai(self.nv("Đang xử lý"), "Hoàn tất", "", False))

    def test_nghiep_vu_can_phe_duyet(self):
        msg = kiem_tra_chuyen_trang_thai(self.nv("Đang xử lý", "Vay tiêu dùng"), "Hoàn tất", "", True)
        self.assertIn("Chờ phê duyệt", msg)

    def test_bat_buoc_ly_do(self):
        self.assertIn("lý do", kiem_tra_chuyen_trang_thai(self.nv("Đang xử lý"), "Chờ bổ sung", "", True))
        self.assertIsNone(kiem_tra_chuyen_trang_thai(self.nv("Đang xử lý"), "Chờ bổ sung", "Thiếu CCCD", True))

    def test_trang_thai_ket_thuc(self):
        self.assertIsNotNone(kiem_tra_chuyen_trang_thai(self.nv("Hoàn tất"), "Đang xử lý", "x", True))


class KpiQuyTacTest(TestCase):
    def test_muc_do(self):
        # Ví dụ trong báo cáo: 180/230, tiến độ kỳ vọng 100% -> 78,26% < 85% -> Cảnh báo
        self.assertEqual(phan_loai_muc_do(180, 230, 1.0), "Cảnh báo")
        self.assertEqual(phan_loai_muc_do(200, 230, 1.0), "Theo dõi")    # 86,96%
        self.assertEqual(phan_loai_muc_do(120, 230, 0.5), "Tốt")         # 104%
        self.assertEqual(phan_loai_muc_do(230, 230, 0.9), "Đạt")
        self.assertEqual(phan_loai_muc_do(241, 230, 1.0), "Vượt")

    def test_quy_doi_diem(self):
        kh = SimpleNamespace(ho_ten="A")
        self.assertEqual(kpi_from_nghiep_vu(SimpleNamespace(loai_nv="Gửi tiết kiệm", gia_tri=350_000_000, khach_hang=kh))[2], 30)
        self.assertIsNone(kpi_from_nghiep_vu(SimpleNamespace(loai_nv="Gửi tiết kiệm", gia_tri=50_000_000, khach_hang=kh)))
        self.assertEqual(kpi_from_nghiep_vu(SimpleNamespace(loai_nv="Phát hành thẻ", gia_tri=0, khach_hang=kh))[2], 5)


class TienIchTest(TestCase):
    def test_bo_dau(self):
        self.assertEqual(norm("Chuyển tiền DU HỌC Đà Nẵng"), "chuyen tien du hoc da nang")

    def test_rut_gon_tien(self):
        self.assertEqual(fmt_short(1_500_000_000), "1,5 tỷ")
        self.assertEqual(fmt_short(-850_000_000), "-850 tr")


# ---------------- 2. REST API + cơ sở dữ liệu ----------------
class ApiTest(BaseTest):
    def test_bat_buoc_dang_nhap(self):
        self.assertEqual(Client().get("/api/customers/").status_code, 401)
        self.assertEqual(Client().get("/dashboard/").status_code, 302)

    def test_dang_nhap_sai(self):
        r = Client().post("/api/auth/login", json.dumps({"username": "cv.ha", "password": "sai"}), content_type="application/json")
        self.assertEqual(r.status_code, 401)

    def test_phan_quyen_du_lieu(self):
        """cv.minh không xem được khách hàng của cv.ha; quản lý xem được tất cả."""
        c = Client()
        c.login(username="cv.minh", password="123456")
        self.assertEqual(c.get("/api/customers/KH000001").status_code, 404)
        self.assertEqual(len(c.get("/api/customers/").json()), 2)
        q = Client()
        q.login(username="ql.tuan", password="123456")
        self.assertEqual(len(q.get("/api/customers/").json()), 24)

    def test_tao_khach_hang_validate(self):
        r = self.api("POST", "/api/customers/", {"hoTen": "A", "soDienThoai": "123", "cccd": "1", "ngaySinh": ""})
        self.assertEqual(r.status_code, 400)
        self.assertEqual(set(r.json()["errors"]), {"hoTen", "soDienThoai", "cccd", "ngaySinh"})
        r = self.api("POST", "/api/customers/", {"hoTen": "Nguyễn Văn Test", "soDienThoai": "0912345678", "cccd": "001099000111",
                                                 "ngaySinh": "1995-05-05", "phanKhuc": "Thông thường"})
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.json()["maKH"], "KH000025")
        r = self.api("POST", "/api/customers/", {"hoTen": "Trùng CCCD", "soDienThoai": "0912345679", "cccd": "001099000111", "ngaySinh": "1990-01-01"})
        self.assertIn("cccd", r.json()["errors"])

    def test_vong_doi_nghiep_vu_va_kpi(self):
        """Tạo nghiệp vụ gửi tiết kiệm 300 triệu -> nhận đủ chứng từ -> Hoàn tất -> +30 điểm KPI."""
        kpi_truoc = self.c.get("/api/kpi/").json()["datDuoc"]
        r = self.api("POST", "/api/transactions", {"maKH": "KH000002", "loaiNV": "Gửi tiết kiệm", "giaTri": 300_000_000,
                                                   "hanXuLy": (today() + timedelta(days=2)).isoformat()})
        self.assertEqual(r.status_code, 201)
        ma = r.json()["maNV"]
        self.assertEqual(HoSo.objects.filter(nghiep_vu_id=ma).count(), 2)               # sinh đủ danh mục chứng từ
        self.assertEqual(self.api("PUT", f"/api/transactions/{ma}/status", {"trangThai": "Đang xử lý"}).status_code, 200)
        r = self.api("PUT", f"/api/transactions/{ma}/status", {"trangThai": "Hoàn tất"})
        self.assertEqual(r.status_code, 400)                                             # chưa đủ hồ sơ
        for h in HoSo.objects.filter(nghiep_vu_id=ma):
            self.assertEqual(self.api("PUT", f"/api/documents/{h.ma_hs}", {"trangThai": "Đã nhận"}).status_code, 200)
        r = self.api("PUT", f"/api/transactions/{ma}/status", {"trangThai": "Hoàn tất"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["kpi"]["diem"], 30)
        self.assertEqual(self.c.get("/api/kpi/").json()["datDuoc"], kpi_truoc + 30)
        lich_su = self.c.get(f"/api/transactions/{ma}").json()["lichSu"]
        self.assertEqual([l["denTrangThai"] for l in lich_su if l.get("loai") != "hoso"], ["Tiếp nhận", "Đang xử lý", "Hoàn tất"])

    def test_han_xu_ly_qua_khu(self):
        r = self.api("POST", "/api/transactions", {"maKH": "KH000002", "loaiNV": "Mở tài khoản", "hanXuLy": "2000-01-01"})
        self.assertIn("hanXuLy", r.json()["errors"])

    def test_cong_viec_va_ghi_chu(self):
        r = self.api("POST", "/api/tasks", {"tieuDe": "Gọi KH test", "deadline": today().isoformat(), "uuTien": "Cao"})
        self.assertEqual(r.status_code, 201)
        ma = r.json()["maCongViec"]
        self.assertEqual(self.api("PUT", f"/api/tasks/{ma}/status", {"trangThai": "Hoàn thành"}).json()["trangThai"], "Hoàn thành")
        self.assertEqual(self.api("DELETE", f"/api/tasks/{ma}").status_code, 200)
        n = self.api("POST", "/api/notes", {"noiDung": "Ghi chú test"}).json()
        self.assertTrue(self.api("PUT", f"/api/notes/{n['id']}/pin").json()["ghim"])

    def test_csrf_bat_buoc(self):
        c = Client(enforce_csrf_checks=True)
        c.login(username="cv.ha", password="123456")
        r = c.post("/api/tasks", json.dumps({"tieuDe": "abc", "deadline": "2030-01-01"}), content_type="application/json")
        self.assertEqual(r.status_code, 403)


# ---------------- 3. Cảnh báo ----------------
class CanhBaoTest(BaseTest):
    def test_sinh_du_loai_canh_bao(self):
        loai = {a["loai"] for a in self.c.get("/api/alerts/").json()}
        for l in ["Đáo hạn tiết kiệm", "Khoản vay đến kỳ", "Hồ sơ quá hạn", "Hồ sơ chờ bổ sung", "Công việc quá hạn",
                  "Biến động số dư", "Sinh nhật khách hàng"]:
            self.assertIn(l, loai)

    def test_danh_dau_da_xu_ly(self):
        a = self.c.get("/api/alerts/").json()[0]
        before = self.c.get("/api/badges").json()["canhBao"]
        self.api("PUT", f"/api/alerts/{a['id']}/resolve", {})
        self.assertEqual(self.c.get("/api/badges").json()["canhBao"], before - 1)
        self.api("PUT", f"/api/alerts/{a['id']}/resolve", {"undo": True})
        self.assertEqual(self.c.get("/api/badges").json()["canhBao"], before)


# ---------------- 4. AI ----------------
class AiTest(BaseTest):
    def test_tom_tat_khach_hang(self):
        s = self.c.get("/api/ai/customer-summary/KH000001").json()
        self.assertIn("Nguyễn Văn An", s["tongQuan"])
        self.assertIn(s["mucDoQuanTam"], ["Cao", "Trung bình", "Thấp"])

    def test_hoi_quy_tuyen_tinh(self):
        series = [{"ngay": i, "luyKe": 8 * i} for i in range(1, 16)]           # 8 điểm/ngày đều đặn
        du_kien, r2 = _hoi_quy_tuyen_tinh(series, 30)
        self.assertAlmostEqual(du_kien, 240, delta=0.5)
        self.assertAlmostEqual(r2, 1.0, places=3)

    def test_du_bao_kpi(self):
        f = self.c.get("/api/ai/kpi-forecast").json()
        self.assertIn(f["phanLoai"], ["Có khả năng đạt", "Cần theo dõi", "Nguy cơ không đạt"])
        self.assertGreaterEqual(f["duKien"], f["datDuoc"])

    def test_tra_cuu_tai_lieu(self):
        r = search_docs("chuyển tiền du học")
        self.assertTrue(r["ketQua"])
        self.assertIn("chuyển tiền", r["ketQua"][0]["ten"].lower())

    def test_uu_tien(self):
        items = self.c.get("/api/ai/priorities").json()
        self.assertLessEqual(len(items), 10)
        self.assertEqual(items, sorted(items, key=lambda x: -x["diem"]))


class TaiLieuTest(BaseTest):
    def test_tim_kiem_dong_nghia(self):
        r = self.c.get("/api/library/", {"q": "sổ đỏ"}).json()
        self.assertTrue(any("thế chấp" in t["ten"].lower() for t in r["ketQua"][:3]))

    def test_tai_len_va_xoa(self):
        import base64
        data = "data:text/plain;base64," + base64.b64encode("Nội dung thử".encode()).decode()
        r = self.api("POST", "/api/library/", {"ten": "Tài liệu thử", "loai": "Hướng dẫn", "nghiepVu": ["Chung"],
                                               "fileName": "thu.txt", "mime": "text/plain", "fileData": data})
        self.assertEqual(r.status_code, 201)
        ma = r.json()["id"]
        self.assertEqual(self.c.get(f"/api/library/{ma}/file").status_code, 200)
        self.assertEqual(self.api("DELETE", f"/api/library/{ma}").status_code, 200)
        self.assertEqual(self.api("DELETE", "/api/library/BM-TK-01").status_code, 400)   # tài liệu hệ thống không xóa được
