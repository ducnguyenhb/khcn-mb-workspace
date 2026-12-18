"""
Nạp DỮ LIỆU GIẢ LẬP phục vụ demo / kiểm thử:   python manage.py seed_demo
- Đọc data/seed_demo.json (24 KH, 31 TK, 23 sổ TK, 6 khoản vay, 17 nghiệp vụ, 54 chứng từ, 41 tài liệu...).
- Toàn bộ ngày tháng được DỊCH theo ngày hiện tại để lúc demo luôn có cảnh báo, việc hôm nay, đáo hạn...
- Hoạt động KPI của tháng hiện tại được sinh lại theo ngày chạy lệnh (~88% tiến độ kỳ vọng -> mức "Theo dõi").
- KHÔNG phải dữ liệu thật của ngân hàng.
"""
import calendar
import json
import random
from datetime import date, datetime, timedelta, time as dtime

from django.conf import settings
from django.contrib.auth.models import Permission
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from apps.accounts.models import ChuyenVien
from apps.alerts.models import CanhBaoXuLy
from apps.customers.models import DichVu, GiaoDich, KhachHang, KhoanVay, TaiKhoan, The, TienGui
from apps.kpi.models import KpiHoatDong, KpiKy
from apps.library.models import TaiLieu, TaiLieuTuongTac
from apps.operations.models import HoSo, LichSuTrangThai, NghiepVu
from apps.worklist.models import CongViec, GhiChu

SEED_FILE = settings.BASE_DIR / "data" / "seed_demo.json"


class Command(BaseCommand):
    help = "Xóa và nạp lại dữ liệu giả lập (ngày tháng dịch theo hôm nay)."

    def add_arguments(self, parser):
        parser.add_argument("--password", default="123456", help="Mật khẩu cho các tài khoản demo")

    def handle(self, *args, **opts):
        seed_database(password=opts["password"])
        self.stdout.write(self.style.SUCCESS("Đã nạp dữ liệu demo. Đăng nhập: cv.ha / 123456 (hoặc cv.minh, ql.tuan; quản trị: admin / 123456 tại /quan-tri/)."))


def seed_database(password="123456"):
    raw = json.loads(SEED_FILE.read_text(encoding="utf-8"))
    today = timezone.localdate()
    delta = today - date.fromisoformat(raw["_generatedDate"])

    def D(s):                       # 'YYYY-MM-DD' -> date đã dịch
        return date.fromisoformat(s[:10]) + delta if s else None

    def DT(s):                      # ISO (UTC) -> datetime aware đã dịch
        return datetime.fromisoformat(s.replace("Z", "+00:00")) + delta if s else None

    with transaction.atomic():
        for m in (CanhBaoXuLy, TaiLieuTuongTac, TaiLieu, KpiHoatDong, KpiKy, GhiChu, CongViec, LichSuTrangThai, HoSo,
                  NghiepVu, GiaoDich, DichVu, The, KhoanVay, TienGui, TaiKhoan, KhachHang):
            m.objects.all().delete()
        # Tài khoản demo: cập nhật nếu đã có (giữ nguyên phiên đăng nhập đang mở), tạo mới nếu chưa có
        def upsert(username, ma_cv, **fields):
            u = ChuyenVien.objects.filter(username=username).first() or ChuyenVien(username=username)
            u.ma_cv = ma_cv
            for k, v in fields.items():
                setattr(u, k, v)
            if not u.pk or not u.check_password(password):
                u.set_password(password)
            u.save()
            return u

        users = {}
        for c in raw["chuyenVien"]:
            users[c["maCV"]] = upsert(c["tenDangNhap"], c["maCV"], ho_ten=c["hoTen"], chuc_vu=c["chucVu"], cap_do=c["capDo"],
                                      phong_ban=c["phongBan"], email=c["email"], first_name=c["hoTen"].split()[-1],
                                      vai_tro=ChuyenVien.VaiTro.CHUYEN_VIEN, is_active=True)
        ql = upsert("ql.tuan", "QL001", ho_ten="Nguyễn Anh Tuấn", chuc_vu="Trưởng phòng KHCN", cap_do="Quản lý",
                    phong_ban="Phòng KHCN - CN Hai Bà Trưng", email="tuan.na@demo.local", first_name="Tuấn",
                    vai_tro=ChuyenVien.VaiTro.QUAN_LY, is_staff=True, is_active=True)
        # Quản lý: được XEM toàn bộ dữ liệu trong trang quản trị (/quan-tri/), không sửa/xóa
        ql.user_permissions.set(Permission.objects.filter(codename__startswith="view_", content_type__app_label__in=[
            "accounts", "customers", "operations", "worklist", "kpi", "alerts", "library"]))
        # Quản trị hệ thống: toàn quyền trang quản trị Django
        upsert("admin", "AD001", ho_ten="Quản trị hệ thống", chuc_vu="Quản trị viên", cap_do="Admin", phong_ban="Khối CNTT",
               vai_tro=ChuyenVien.VaiTro.QUAN_LY, is_staff=True, is_superuser=True, is_active=True)

        KhachHang.objects.bulk_create([KhachHang(
            ma_kh=k["maKH"], ho_ten=k["hoTen"], gioi_tinh=k["gioiTinh"], ngay_sinh=D(k["ngaySinh"]), cccd=k["cccd"],
            so_dien_thoai=k["soDienThoai"], email=k["email"], dia_chi=k["diaChi"], nghe_nghiep=k["ngheNghiep"],
            phan_khuc=k["phanKhuc"], chuyen_vien=users[k["maCV"]], ngay_tao=D(k["ngayTao"])) for k in raw["khachHang"]])
        TaiKhoan.objects.bulk_create([TaiKhoan(so_tk=t["soTK"], khach_hang_id=t["maKH"], loai=t["loai"], tien_te=t["tienTe"],
                                               so_du=t["soDu"], trang_thai=t["trangThai"], ngay_mo=D(t["ngayMo"])) for t in raw["taiKhoan"]])
        GiaoDich.objects.bulk_create([GiaoDich(ma_gd=g["maGD"], tai_khoan_id=g["soTK"], khach_hang_id=g["maKH"], ngay=DT(g["ngay"]),
                                               so_tien=g["soTien"], noi_dung=g["noiDung"]) for g in raw["giaoDich"]])
        TienGui.objects.bulk_create([TienGui(ma_so=t["maSo"], khach_hang_id=t["maKH"], so_tien=t["soTien"], ky_han=t["kyHan"],
                                             lai_suat=t["laiSuat"], ngay_gui=D(t["ngayGui"]), ngay_dao_han=D(t["ngayDaoHan"]),
                                             hinh_thuc_dao_han=t["hinhThucDaoHan"], trang_thai=t["trangThai"]) for t in raw["tienGui"]])
        KhoanVay.objects.bulk_create([KhoanVay(ma_kv=v["maKV"], khach_hang_id=v["maKH"], loai=v["loai"], so_tien_vay=v["soTienVay"],
                                               du_no=v["duNo"], lai_suat=v["laiSuat"], thoi_han=v["thoiHan"],
                                               ngay_giai_ngan=D(v["ngayGiaiNgan"]), ngay_tra_ky_toi=D(v["ngayTraKyToi"]),
                                               so_tien_ky_toi=v["soTienKyToi"], trang_thai=v["trangThai"]) for v in raw["khoanVay"]])
        The.objects.bulk_create([The(so_the=t["soThe"], khach_hang_id=t["maKH"], loai=t["loai"], hang=t["hang"], han_muc=t["hanMuc"],
                                     trang_thai=t["trangThai"], ngay_het_han=D(t["ngayHetHan"])) for t in raw["the"]])
        DichVu.objects.bulk_create([DichVu(ma_dv=d["maDV"], khach_hang_id=d["maKH"], ten_dv=d["tenDV"], ngay_dang_ky=D(d["ngayDangKy"]),
                                           trang_thai=d["trangThai"]) for d in raw["dichVu"]])
        NghiepVu.objects.bulk_create([NghiepVu(
            ma_nv=n["maNV"], khach_hang_id=n["maKH"], loai_nv=n["loaiNV"], trang_thai=n["trangThai"], ngay_tiep_nhan=DT(n["ngayTiepNhan"]),
            han_xu_ly=D(n["hanXuLy"]), uu_tien=n["uuTien"], gia_tri=n["giaTri"], noi_dung=n["noiDung"],
            nguoi_xu_ly=users[n["nguoiXuLy"]], ngay_cap_nhat=DT(n["ngayCapNhat"])) for n in raw["nghiepVu"]])
        LichSuTrangThai.objects.bulk_create([LichSuTrangThai(
            ma_ls=l["id"], nghiep_vu_id=l["maNV"], tu_trang_thai=l["tuTrangThai"], den_trang_thai=l["denTrangThai"],
            thoi_gian=DT(l["thoiGian"]), nguoi_thuc_hien=users[l["nguoiThucHien"]], ghi_chu=l["ghiChu"]) for l in raw["lichSu"]])
        HoSo.objects.bulk_create([HoSo(ma_hs=h["maHS"], nghiep_vu_id=h["maNV"], ten_tai_lieu=h["tenTaiLieu"], loai=h["loai"],
                                       trang_thai=h["trangThai"], ngay_nhan=DT(h["ngayNhan"]), nguoi_cap_nhat=users[h["nguoiCapNhat"]],
                                       ghi_chu=h["ghiChu"]) for h in raw["hoSo"]])
        CongViec.objects.bulk_create([CongViec(
            ma_cong_viec=c["maCongViec"], tieu_de=c["tieuDe"], khach_hang_id=c["maKH"], nghiep_vu_id=c["maNV"],
            nguoi_thuc_hien=users[c["nguoiThucHien"]], uu_tien=c["uuTien"], trang_thai=c["trangThai"], ngay_bat_dau=D(c["ngayBatDau"]),
            deadline=D(c["deadline"]), ghi_chu=c["ghiChu"], ngay_hoan_thanh=DT(c["ngayHoanThanh"])) for c in raw["congViec"]])
        GhiChu.objects.bulk_create([GhiChu(ma_gc=g["id"], chuyen_vien=users["CV001"], noi_dung=g["noiDung"], khach_hang_id=g["maKH"],
                                           ngay_tao=DT(g["ngayTao"]), ghim=g["ghim"]) for g in raw["ghiChu"]])
        TaiLieu.objects.bulk_create([TaiLieu(
            ma=t["ma"], ten=t["ten"], loai=t["loai"], nghiep_vu=t["nghiepVu"], dinh_dang=t.get("dinhDang") or "", so_trang=t.get("soTrang"),
            chung_tu=t.get("chungTu") or [], muc_dich=t.get("mucDich") or "", mo_ta=t.get("moTa") or "", tu_khoa=t.get("tuKhoa") or "",
            noi_dung=t.get("noiDung"), phien_ban=t.get("phienBan") or "1.0", ngay_cap_nhat=D(t["ngayCapNhat"]),
            ngay_hieu_luc=D(t["ngayHieuLuc"]), luot_xem=t.get("luotXem") or 0, nguon=t.get("nguon") or "Hệ thống",
            kich_thuoc=t.get("kichThuoc")) for t in raw["khoTaiLieu"]])

        khs = list(KhachHang.objects.filter(chuyen_vien=users["CV001"]).order_by("ma_kh"))
        sinh_kpi(users["CV001"], khs, today, ty_le_ky_vong=0.88, seed=20260914,
                 lich_su=[212, 238, 225, 247, 219, 241])
        sinh_kpi(users["CV002"], list(KhachHang.objects.filter(chuyen_vien=users["CV002"])), today, ty_le_ky_vong=1.05, seed=7,
                 lich_su=[205, 231, 236, 228, 240, 233])


LOAI_HD = [("Tài khoản", "Mở tài khoản", 3, 0.25), ("Huy động", "Huy động tiền gửi", 10, 0.2), ("Thẻ", "Phát hành thẻ", 5, 0.2),
           ("Sản phẩm dịch vụ", "Đăng ký sản phẩm dịch vụ", 4, 0.2), ("Khác", "Giải ngân khoản vay", 8, 0.05),
           ("Khác", "Chuyển tiền quốc tế", 3, 0.1)]


def sinh_kpi(user, khs, today, ty_le_ky_vong, seed, lich_su):
    """Sinh hoạt động KPI từ đầu tháng đến hôm nay sao cho đạt ~ty_le_ky_vong tiến độ kỳ vọng + 6 tháng lịch sử."""
    rnd = random.Random(seed)
    muc_tieu = settings.KHCN["KPI_MUC_TIEU_THANG"]
    so_ngay = calendar.monthrange(today.year, today.month)[1]
    target = round(muc_tieu * (today.day / so_ngay) * ty_le_ky_vong)
    tz = timezone.get_current_timezone()
    tong, guard, rows = 0, 0, []
    while tong < target and guard < 500 and khs:
        guard += 1
        r, acc, chosen = rnd.random(), 0, LOAI_HD[0]
        for l in LOAI_HD:
            acc += l[3]
            if r <= acc:
                chosen = l
                break
        nhom, ten, diem = chosen[:3]
        kh = rnd.choice(khs)
        ngay = today.replace(day=rnd.randint(1, today.day))
        mo_ta, pts = f"{ten} - {kh.ho_ten}", diem
        if nhom == "Huy động":
            tram = 1 if rnd.random() < 0.8 else 2
            pts, mo_ta = tram * 10, f"Huy động {tram * 100} triệu - {kh.ho_ten}"
        if tong + pts > target + 2:
            continue
        rows.append((ngay, rnd.randint(9, 16), rnd.randint(0, 59), nhom, ten, mo_ta, pts, kh))
        tong += pts
    rows.sort(key=lambda x: (x[0], x[1], x[2]))
    start = KpiHoatDong.objects.count()
    KpiHoatDong.objects.bulk_create([KpiHoatDong(
        ma_hd=f"HD{start + i + 1:05d}", chuyen_vien=user, ngay=timezone.make_aware(datetime.combine(d, dtime(h, m)), tz),
        nhom=nhom, hoat_dong=ten, mo_ta=mo_ta, diem=pts, khach_hang=kh) for i, (d, h, m, nhom, ten, mo_ta, pts, kh) in enumerate(rows)])

    first = today.replace(day=1)
    KpiKy.objects.create(chuyen_vien=user, thang=first, muc_tieu=muc_tieu)
    for i, dat in enumerate(lich_su):          # 6 tháng trước, cũ -> mới
        m = first
        for _ in range(6 - i):
            m = (m - timedelta(days=1)).replace(day=1)
        KpiKy.objects.create(chuyen_vien=user, thang=m, muc_tieu=muc_tieu, dat_duoc=dat)
