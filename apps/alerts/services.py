"""
CƠ CHẾ CẢNH BÁO TỰ ĐỘNG (rule engine - mục 3.4.6)
Mỗi quy tắc quét dữ liệu hiện tại và sinh cảnh báo có mã định danh ổn định (để đánh dấu "đã xử lý"):
  TG-*   Sổ tiết kiệm đáo hạn trong ≤ 7 ngày
  KV-*   Khoản vay đến kỳ trả nợ (≤ 5 ngày) hoặc quá hạn
  NVQH-* Nghiệp vụ quá hạn xử lý          NVSH-* Nghiệp vụ đến hạn hôm nay / ngày mai
  CBS-*  Hồ sơ đang chờ khách hàng bổ sung
  CVQH-* Công việc quá hạn
  BD-*   Biến động số dư lớn (≥ 500 triệu) trong 3 ngày gần nhất
  SN-*   Sinh nhật khách hàng trong ≤ 3 ngày
  KPI-*  Tiến độ KPI ở mức "Theo dõi" hoặc "Cảnh báo"
"""
from datetime import date

from django.conf import settings

from apps.core.scope import my_customers
from apps.core.utils import days_from_today, fmt_date, fmt_datetime, fmt_money, fmt_short, iso, today
from apps.customers.models import GiaoDich, KhoanVay, TienGui
from apps.kpi.services import compute_kpi
from apps.operations.models import HoSo, LichSuTrangThai, NghiepVu
from apps.worklist.models import CongViec

from .models import CanhBaoXuLy

THU_TU_MUC_DO = {"Cao": 0, "Trung bình": 1, "Thấp": 2}


def _next_birthday(ns: date, t: date) -> date:
    def on_year(y):
        try:
            return ns.replace(year=y)
        except ValueError:          # 29/02 năm không nhuận -> 01/03
            return date(y, 3, 1)
    nxt = on_year(t.year)
    return nxt if nxt >= t else on_year(t.year + 1)


def compute_alerts(user) -> list:
    t = today()
    khs = {k.ma_kh: k for k in my_customers(user)}
    da_xu_ly = set(CanhBaoXuLy.objects.filter(chuyen_vien=user).values_list("ma_canh_bao", flat=True))
    A = []

    def add(**a):
        a["daXuLy"] = a["id"] in da_xu_ly
        a.setdefault("maKH", None)
        A.append(a)

    # 1. Sổ tiết kiệm sắp đáo hạn
    for tg in TienGui.objects.filter(khach_hang_id__in=khs, trang_thai="Đang hiệu lực"):
        n = days_from_today(tg.ngay_dao_han)
        if 0 <= n <= settings.KHCN["SO_NGAY_DAO_HAN_CANH_BAO"]:
            add(id=f"TG-{tg.ma_so}", loai="Đáo hạn tiết kiệm", mucDo="Cao" if n <= 3 else "Trung bình", icon="piggy",
                tieuDe=f"Sổ {tg.ma_so} của {khs[tg.khach_hang_id].ho_ten} đáo hạn {'hôm nay' if n == 0 else f'sau {n} ngày'}",
                moTa=f"{fmt_short(tg.so_tien)} · kỳ hạn {tg.ky_han} tháng · {tg.hinh_thuc_dao_han}. Liên hệ tư vấn tái tục.",
                ngay=iso(tg.ngay_dao_han), maKH=tg.khach_hang_id, link=f"/khach-hang-360/?id={tg.khach_hang_id}")

    # 2. Khoản vay đến kỳ / quá hạn
    for v in KhoanVay.objects.filter(khach_hang_id__in=khs):
        n = days_from_today(v.ngay_tra_ky_toi)
        if n <= 5:
            add(id=f"KV-{v.ma_kv}-{iso(v.ngay_tra_ky_toi)}", loai="Khoản vay đến kỳ", mucDo="Cao" if n < 0 else "Trung bình", icon="alert",
                tieuDe=(f"Khoản vay {v.ma_kv} của {khs[v.khach_hang_id].ho_ten} quá hạn {-n} ngày" if n < 0
                        else f"Khoản vay {v.ma_kv} đến kỳ trả nợ sau {n} ngày"),
                moTa=f"{v.loai} · kỳ này {fmt_money(v.so_tien_ky_toi)} · dư nợ {fmt_short(v.du_no)}",
                ngay=iso(v.ngay_tra_ky_toi), maKH=v.khach_hang_id, link=f"/khach-hang-360/?id={v.khach_hang_id}")

    # 3. Nghiệp vụ quá hạn / sắp đến hạn / chờ bổ sung
    for nv in NghiepVu.objects.filter(khach_hang_id__in=khs).exclude(trang_thai__in=["Hoàn tất", "Từ chối"]):
        ten = khs[nv.khach_hang_id].ho_ten
        n = days_from_today(nv.han_xu_ly)
        if n < 0:
            add(id=f"NVQH-{nv.ma_nv}", loai="Hồ sơ quá hạn", mucDo="Cao", icon="clock",
                tieuDe=f"{nv.loai_nv} ({nv.ma_nv}) quá hạn xử lý {-n} ngày", moTa=f"{ten} · trạng thái: {nv.trang_thai}",
                ngay=iso(nv.han_xu_ly), maKH=nv.khach_hang_id, link=f"/nghiep-vu/?id={nv.ma_nv}")
        elif n <= 1:
            add(id=f"NVSH-{nv.ma_nv}", loai="Hồ sơ sắp đến hạn", mucDo="Trung bình", icon="clock",
                tieuDe=f"{nv.loai_nv} ({nv.ma_nv}) đến hạn {'hôm nay' if n == 0 else 'ngày mai'}",
                moTa=f"{ten} · trạng thái: {nv.trang_thai}", ngay=iso(nv.han_xu_ly), maKH=nv.khach_hang_id,
                link=f"/nghiep-vu/?id={nv.ma_nv}")
        if nv.trang_thai == "Chờ bổ sung":
            ls = LichSuTrangThai.objects.filter(nghiep_vu=nv, den_trang_thai="Chờ bổ sung").order_by("thoi_gian").last()
            so_ngay = -days_from_today(ls.thoi_gian) if ls else 0
            thieu = list(HoSo.objects.filter(nghiep_vu=nv).exclude(trang_thai="Đã nhận").values_list("ten_tai_lieu", flat=True))
            add(id=f"CBS-{nv.ma_nv}", loai="Hồ sơ chờ bổ sung", mucDo="Cao" if so_ngay >= 3 else "Trung bình", icon="file",
                tieuDe=f"{ten} cần bổ sung hồ sơ {nv.loai_nv}",
                moTa=f"Chờ bổ sung {so_ngay} ngày · còn thiếu: {', '.join(thieu) or '—'}",
                ngay=iso(ls.thoi_gian) if ls else None, maKH=nv.khach_hang_id, link=f"/nghiep-vu/?id={nv.ma_nv}")

    # 4. Công việc quá hạn
    for c in CongViec.objects.filter(nguoi_thuc_hien=user).exclude(trang_thai="Hoàn thành"):
        n = days_from_today(c.deadline)
        if n < 0:
            add(id=f"CVQH-{c.ma_cong_viec}", loai="Công việc quá hạn", mucDo="Cao", icon="check",
                tieuDe=f"Công việc quá hạn: {c.tieu_de}", moTa=f"Hạn {fmt_date(c.deadline)} ({-n} ngày trước)",
                ngay=iso(c.deadline), maKH=c.khach_hang_id, link="/cong-viec/")

    # 5. Biến động số dư lớn
    nguong = settings.KHCN["NGUONG_BIEN_DONG_LON"]
    for g in GiaoDich.objects.filter(khach_hang_id__in=khs):
        if abs(g.so_tien) >= nguong and days_from_today(g.ngay) >= -3:
            add(id=f"BD-{g.ma_gd}", loai="Biến động số dư", mucDo="Trung bình", icon="trend",
                tieuDe=f"Biến động lớn {'+' if g.so_tien > 0 else ''}{fmt_short(g.so_tien)} - {khs[g.khach_hang_id].ho_ten}",
                moTa=(f"{g.noi_dung} · TK {g.tai_khoan_id} · {fmt_datetime(g.ngay)}. "
                      + ("Cơ hội tư vấn gửi tiết kiệm/đầu tư." if g.so_tien > 0 else "Kiểm tra nguy cơ dịch chuyển tiền sang ngân hàng khác.")),
                ngay=iso(g.ngay), maKH=g.khach_hang_id, link=f"/khach-hang-360/?id={g.khach_hang_id}")

    # 6. Sinh nhật khách hàng
    for k in khs.values():
        nxt = _next_birthday(k.ngay_sinh, t)
        n = (nxt - t).days
        if n <= 3:
            add(id=f"SN-{k.ma_kh}-{nxt.year}", loai="Sinh nhật khách hàng", mucDo="Thấp", icon="gift",
                tieuDe=f"Sinh nhật {k.ho_ten} {'hôm nay' if n == 0 else f'sau {n} ngày'}",
                moTa=f"{fmt_date(nxt)} · {k.phan_khuc} · {k.so_dien_thoai}", ngay=iso(nxt), maKH=k.ma_kh,
                link=f"/khach-hang-360/?id={k.ma_kh}")

    # 7. Tiến độ KPI
    kpi = compute_kpi(user)
    if kpi["mucDo"] in ("Cảnh báo", "Theo dõi"):
        add(id=f"KPI-{kpi['thang']}-{iso(t)}", loai="Tiến độ KPI", mucDo="Cao" if kpi["mucDo"] == "Cảnh báo" else "Trung bình",
            icon="chart", tieuDe=f"Tiến độ KPI {'đang thấp' if kpi['mucDo'] == 'Cảnh báo' else 'cần theo dõi'}: {kpi['datDuoc']}/{kpi['mucTieu']} điểm",
            moTa=(f"Bạn còn {kpi['conThieu']} điểm để đạt mục tiêu và còn {kpi['ngayConLai']} ngày trong kỳ đánh giá "
                  f"(kỳ vọng hôm nay: {kpi['diemKyVong']} điểm)."), ngay=iso(t), link="/kpi/")

    A.sort(key=lambda a: (THU_TU_MUC_DO[a["mucDo"]], str(a["ngay"] or "")))
    return A


def open_alerts(user) -> list:
    return [a for a in compute_alerts(user) if not a["daXuLy"]]


def resolve_alert(user, ma_canh_bao: str, undo: bool = False):
    CanhBaoXuLy.objects.filter(chuyen_vien=user, ma_canh_bao=ma_canh_bao).delete()
    if not undo:
        CanhBaoXuLy.objects.create(chuyen_vien=user, ma_canh_bao=ma_canh_bao)
