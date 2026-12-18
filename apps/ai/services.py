"""
MÔ-ĐUN AI HỖ TRỢ (mục 2.4.4, 2.7.4, 3.4.7) - chạy trực tiếp trong Backend Python.

1. Tóm tắt thông tin khách hàng     : tổng hợp dữ liệu 360° + quy tắc chuyên gia (rule-based).
2. Dự báo khả năng hoàn thành KPI   : kết hợp ngoại suy có trọng số + hồi quy tuyến tính (scikit-learn)
                                      trên chuỗi điểm lũy kế theo ngày, hiệu chỉnh theo tỷ lệ hoàn thành lịch sử.
3. Gợi ý việc cần ưu tiên           : chấm điểm ưu tiên (mức ưu tiên + độ khẩn cấp + đóng góp KPI + KH ưu tiên).
4. Tra cứu tài liệu / quy trình     : TF-IDF + độ tương đồng cosine (scikit-learn) trên kho tài liệu.

Nguyên tắc: AI chỉ HỖ TRỢ, kết quả mang tính tham khảo, không thay thế quyết định của chuyên viên.
Nếu chưa cài scikit-learn, các chức năng tự chuyển về phương pháp quy tắc (không lỗi).
"""
import math

from apps.alerts.services import compute_alerts
from apps.core.scope import js_round
from apps.core.utils import age, days_from_today, fmt_date, fmt_money, fmt_short, iso, norm, now
from apps.customers.services import get_customer
from apps.kpi.services import compute_kpi
from apps.library.models import TaiLieu
from apps.operations.services import list_nghiep_vu
from apps.worklist.services import list_tasks

try:                                    # scikit-learn là tùy chọn
    import numpy as np
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LinearRegression
    from sklearn.metrics.pairwise import cosine_similarity
    HAS_SKLEARN = True
except ImportError:                     # pragma: no cover
    HAS_SKLEARN = False

DANG_MO = ("Hoàn tất", "Từ chối")


# =====================================================================
# 1. TÓM TẮT THÔNG TIN KHÁCH HÀNG
# =====================================================================
def customer_summary(user, ma_kh) -> dict:
    c = get_customer(user, ma_kh)
    kh, tai_khoan, tien_gui, khoan_vay = c["kh"], c["taiKhoan"], c["tienGui"], c["khoanVay"]
    the, dich_vu, giao_dich, nghiep_vu, cong_viec, canh_bao = c["the"], c["dichVu"], c["giaoDich"], c["nghiepVu"], c["congViec"], c["canhBao"]
    tong_tg = sum(t["soTien"] for t in tien_gui)
    so_du_vnd = sum(t["soDu"] for t in tai_khoan if t["tienTe"] == "VND")
    du_no = sum(v["duNo"] for v in khoan_vay)
    nam_qh = max(0, (-days_from_today(kh["ngayTao"])) // 365)
    nv_mo = [n for n in nghiep_vu if n["trangThai"] not in DANG_MO]
    cv_mo = [x for x in cong_viec if x["trangThai"] != "Hoàn thành"]

    sp = []
    if tai_khoan:
        sp.append(f"{len(tai_khoan)} tài khoản thanh toán (số dư VND {fmt_short(so_du_vnd)})")
    if tien_gui:
        sp.append(f"{len(tien_gui)} sổ tiết kiệm (tổng {fmt_short(tong_tg)})")
    if khoan_vay:
        sp.append(f"{len(khoan_vay)} khoản vay (dư nợ {fmt_short(du_no)})")
    if the:
        sp.append(f"{len(the)} thẻ ({', '.join(dict.fromkeys(t['loai'] for t in the)).lower()})")
    dv = [d["tenDV"] for d in dich_vu if d["trangThai"] == "Đang sử dụng"]

    tong_quan = (f"{kh['hoTen']} là khách hàng {kh['phanKhuc'].lower()}, {age(kh['ngaySinh'])} tuổi, nghề nghiệp "
                 f"{kh['ngheNghiep'].lower()}, quan hệ với ngân hàng {f'{nam_qh} năm' if nam_qh > 0 else 'dưới 1 năm'}. "
                 f"Khách hàng đang sử dụng {'; '.join(sp) or 'chưa có sản phẩm'}{'; dịch vụ: ' + ', '.join(dv) if dv else ''}. ")
    if nv_mo:
        tong_quan += f"Hiện có {len(nv_mo)} nghiệp vụ đang xử lý" + (
            ", trong đó có hồ sơ đang chờ bổ sung" if any(n["trangThai"] == "Chờ bổ sung" for n in nv_mo) else "") + "."
    else:
        tong_quan += "Không có nghiệp vụ đang xử lý."

    can_chu_y = []
    for n in nv_mo:
        q = days_from_today(n["hanXuLy"])
        han = f'<b class="text-red">quá hạn {-q} ngày</b>' if q < 0 else "hạn " + fmt_date(n["hanXuLy"])
        can_chu_y.append(f"{n['loaiNV']} ({n['maNV']}) – {n['trangThai']}, hồ sơ {n['hoSo']['daNhan']}/{n['hoSo']['tong']}, {han}")
    for t in tien_gui:
        if 0 <= days_from_today(t["ngayDaoHan"]) <= 30:
            can_chu_y.append(f"Sổ {t['maSo']} ({fmt_short(t['soTien'])}) đáo hạn {fmt_date(t['ngayDaoHan'])} – {t['hinhThucDaoHan'].lower()}")
    for v in khoan_vay:
        if days_from_today(v["ngayTraKyToi"]) <= 7:
            can_chu_y.append(f"Kỳ trả nợ {v['maKV']}: {fmt_money(v['soTienKyToi'])} ngày {fmt_date(v['ngayTraKyToi'])}"
                             + (' <b class="text-red">(quá hạn)</b>' if v["trangThai"] == "Quá hạn" else ""))
    for g in giao_dich:
        if abs(g["soTien"]) >= 5e8 and days_from_today(g["ngay"]) >= -7:
            can_chu_y.append(f"Biến động lớn {'+' if g['soTien'] > 0 else ''}{fmt_short(g['soTien'])} ngày {fmt_date(g['ngay'])} ({g['noiDung'].lower()})")
    for x in cv_mo:
        can_chu_y.append(f"Công việc: {x['tieuDe']} – hạn {fmt_date(x['deadline'])}")
    if any(a["loai"] == "Sinh nhật khách hàng" for a in canh_bao):
        can_chu_y.append("Sắp đến sinh nhật khách hàng – nên gọi điện/gửi lời chúc")

    # Gợi ý bán chéo / chăm sóc (quy tắc chuyên gia)
    goi_y = []
    co_td = any("tín dụng" in t["loai"] for t in the)
    co_bh = any("Bảo hiểm" in d["tenDV"] for d in dich_vu)
    if not co_td and (kh["phanKhuc"] == "Ưu tiên" or tong_tg >= 3e8):
        goi_y.append("Tư vấn mở thẻ tín dụng quốc tế (KH có tài sản tốt, chưa có thẻ tín dụng).")
    if not co_bh and tong_tg >= 5e8:
        goi_y.append("Giới thiệu sản phẩm bảo hiểm – tổng tiền gửi lớn, chưa có bảo hiểm.")
    if any(0 <= days_from_today(t["ngayDaoHan"]) <= 7 for t in tien_gui):
        goi_y.append("Chủ động liên hệ trước ngày đáo hạn để tư vấn tái tục, tránh dịch chuyển tiền gửi.")
    if any(g["soTien"] >= 5e8 and days_from_today(g["ngay"]) >= -7 for g in giao_dich):
        goi_y.append("Khoản tiền về lớn gần đây – cơ hội tư vấn gửi tiết kiệm (đóng góp KPI huy động).")
    if any(g["soTien"] <= -5e8 and days_from_today(g["ngay"]) >= -7 for g in giao_dich):
        goi_y.append("Có giao dịch chuyển đi lớn – nên hỏi thăm nhu cầu, kiểm tra nguy cơ rời bỏ.")
    if not any(d["tenDV"] == "SMS Banking" for d in dich_vu):
        goi_y.append("Đề xuất đăng ký SMS Banking để nhận biến động số dư.")
    if any(n["trangThai"] == "Chờ bổ sung" for n in nv_mo):
        goi_y.append("Nhắc khách hàng bổ sung chứng từ còn thiếu để không trễ hạn xử lý.")

    diem = (sum(1 for n in nv_mo if days_from_today(n["hanXuLy"]) < 0) * 30 + len(nv_mo) * 8
            + sum(1 for a in canh_bao if a["mucDo"] == "Cao") * 20 + len(canh_bao) * 5 + (10 if kh["phanKhuc"] == "Ưu tiên" else 0))
    muc_do = "Cao" if diem >= 50 else "Trung bình" if diem >= 20 else "Thấp"
    return {"maKH": ma_kh, "tongQuan": tong_quan, "canChuY": can_chu_y, "goiY": goi_y, "mucDoQuanTam": muc_do,
            "diemQuanTam": diem, "thoiGian": iso(now()), "phuongPhap": "Tổng hợp dữ liệu 360° + quy tắc chuyên gia (Python)"}


# =====================================================================
# 2. DỰ BÁO KHẢ NĂNG HOÀN THÀNH KPI
# =====================================================================
def _hoi_quy_tuyen_tinh(theo_ngay: list, so_ngay: int):
    """Hồi quy tuyến tính điểm lũy kế theo ngày (scikit-learn). Trả (dự kiến cuối tháng, R²) hoặc (None, None)."""
    if not HAS_SKLEARN or len(theo_ngay) < 5:
        return None, None
    X = np.array([[p["ngay"]] for p in theo_ngay], dtype=float)
    y = np.array([p["luyKe"] for p in theo_ngay], dtype=float)
    if np.ptp(y) == 0:
        return None, None
    model = LinearRegression().fit(X, y)
    du_kien = float(model.predict(np.array([[so_ngay]], dtype=float))[0])
    return max(du_kien, float(y[-1])), float(model.score(X, y))


def kpi_forecast(user) -> dict:
    k = compute_kpi(user)
    td = k["theoNgay"]
    toc_do_tb = k["datDuoc"] / k["ngayHienTai"]
    last7 = td[-7:]
    toc_do_7 = ((last7[-1]["luyKe"] - (td[-8]["luyKe"] if len(td) >= 8 else 0)) / len(last7)) if len(last7) > 1 else toc_do_tb
    toc_do = 0.6 * toc_do_tb + 0.4 * toc_do_7                      # ưu tiên xu hướng gần đây
    lich_su_tb = (sum(x["datDuoc"] / x["mucTieu"] for x in k["lichSu"]) / len(k["lichSu"])) if k["lichSu"] else 1.0
    du_kien_ngoai_suy = k["datDuoc"] + toc_do * k["ngayConLai"]
    du_kien_hq, r2 = _hoi_quy_tuyen_tinh(td, k["soNgay"])
    if du_kien_hq is not None:
        w = 0.5 * max(0.0, min(1.0, r2))                           # mô hình càng khớp (R² cao) càng được tin cậy
        du_kien_tho = (1 - w) * du_kien_ngoai_suy + w * du_kien_hq
        phuong_phap = f"Ngoại suy có trọng số + hồi quy tuyến tính scikit-learn (R² = {r2:.2f}) + hiệu chỉnh theo lịch sử 6 tháng"
    else:
        du_kien_tho = du_kien_ngoai_suy
        phuong_phap = "Ngoại suy tuyến tính có trọng số + hiệu chỉnh theo lịch sử (chưa đủ dữ liệu để chạy hồi quy)"
    du_kien = js_round(du_kien_tho * (0.85 + 0.15 * min(lich_su_tb, 1.1)))
    ty_le_du_kien = du_kien / k["mucTieu"]
    phan_loai = "Có khả năng đạt" if ty_le_du_kien >= 1 else "Cần theo dõi" if ty_le_du_kien >= 0.9 else "Nguy cơ không đạt"

    # Gợi ý phân bổ điểm còn thiếu vào nhóm có khoảng cách lớn nhất
    DIEM = {"Tài khoản": (3, "mở tài khoản"), "Huy động": (10, " 100 triệu huy động"), "Thẻ": (5, "thẻ phát hành"),
            "Sản phẩm dịch vụ": (4, "sản phẩm dịch vụ"), "Khác": (8, "hồ sơ vay giải ngân")}
    can, goi_y = k["conThieu"], []
    for g in sorted(k["nhom"], key=lambda g: -max(0, g["mucTieu"] - g["datDuoc"])):
        gap = max(0, g["mucTieu"] - g["datDuoc"])
        if can <= 0 or gap <= 0:
            continue
        d, ten = DIEM[g["nhom"]]
        sl = math.ceil(min(gap, can) / d)
        goi_y.append({"nhom": g["nhom"], "soLuong": sl, "donVi": ten, "diem": sl * d})
        can -= sl * d
    return k | {"tocDoTB": toc_do_tb, "tocDo7": toc_do_7, "tocDo": toc_do, "duKien": du_kien, "tyLeDuKien": ty_le_du_kien,
                "duKienNgoaiSuy": round(du_kien_ngoai_suy, 1), "duKienHoiQuy": round(du_kien_hq, 1) if du_kien_hq is not None else None,
                "r2": r2, "phanLoai": phan_loai, "lichSuTB": lich_su_tb, "goiY": goi_y, "phuongPhap": phuong_phap}


# =====================================================================
# 3. GỢI Ý VIỆC CẦN ƯU TIÊN
# =====================================================================
W_UU_TIEN = {"Cao": 40, "Trung bình": 20, "Thấp": 8}


def _khan_cap(n: int) -> int:
    return 35 + min(-n, 10) * 2 if n < 0 else 30 if n == 0 else 20 if n == 1 else 10 if n <= 3 else 0


def _han(n: int) -> str:
    return f"quá hạn {-n} ngày" if n < 0 else "đến hạn hôm nay" if n == 0 else f"còn {n} ngày"


def priorities(user) -> list:
    items = []
    for t in list_tasks(user):
        if t["trangThai"] == "Hoàn thành":
            continue
        n = days_from_today(t["deadline"])
        items.append({"loai": "Công việc", "tieuDe": t["tieuDe"], "sub": t["tenKH"] or "Việc nội bộ",
                      "diem": W_UU_TIEN[t["uuTien"]] + _khan_cap(n), "lyDo": [_han(n), "ưu tiên " + t["uuTien"].lower()],
                      "link": "/cong-viec/"})
    for nv in list_nghiep_vu(user, chi_dang_xu_ly=True):
        d = days_from_today(nv["hanXuLy"])
        kpi_bonus = (min(20, (nv["giaTri"] // 100_000_000) * 2) if nv["loaiNV"] == "Gửi tiết kiệm"
                     else 8 if nv["loaiNV"] in ("Phát hành thẻ", "Vay mua nhà", "Vay tiêu dùng") else 0)
        ly_do = [_han(d), nv["trangThai"].lower()]
        if kpi_bonus:
            ly_do.append("đóng góp KPI")
        if nv["phanKhuc"] == "Ưu tiên":
            ly_do.append("KH ưu tiên")
        items.append({"loai": "Nghiệp vụ", "tieuDe": f"{nv['loaiNV']} – {nv['tenKH']}",
                      "sub": f"{nv['maNV']} · hồ sơ {nv['hoSo']['daNhan']}/{nv['hoSo']['tong']}",
                      "diem": W_UU_TIEN[nv["uuTien"]] + _khan_cap(d) + kpi_bonus + (8 if nv["phanKhuc"] == "Ưu tiên" else 0),
                      "lyDo": ly_do, "link": f"/nghiep-vu/?id={nv['maNV']}"})
    for a in compute_alerts(user):
        if not a["daXuLy"] and a["loai"] in ("Đáo hạn tiết kiệm", "Biến động số dư", "Khoản vay đến kỳ", "Sinh nhật khách hàng"):
            items.append({"loai": a["loai"], "tieuDe": a["tieuDe"], "sub": a["moTa"],
                          "diem": W_UU_TIEN[a["mucDo"]] + (15 if a["loai"] == "Đáo hạn tiết kiệm" else 0),
                          "lyDo": ["cảnh báo mức " + a["mucDo"].lower()], "link": a["link"]})
    return sorted(items, key=lambda x: -x["diem"])[:10]


# =====================================================================
# 4. TRA CỨU TÀI LIỆU / QUY TRÌNH (TF-IDF)
# =====================================================================
def _docs():
    out = []
    for t in TaiLieu.objects.all():
        tom_tat = t.mo_ta
        if isinstance(t.noi_dung, dict) and t.noi_dung.get("kieu") == "steps":
            tom_tat += " Các bước: " + " → ".join(t.noi_dung.get("buoc", []))
        out.append({"id": t.ma, "ten": t.ten, "nhom": ", ".join(t.nghiep_vu), "loai": t.loai,
                    "tuKhoa": f"{t.tu_khoa} {t.muc_dich}", "tomTat": tom_tat})
    return out


def search_docs(q: str) -> dict:
    docs = _docs()
    terms = [w for w in norm(q).split() if len(w) >= 2]
    if not terms:
        return {"ketQua": [d | {"diem": 0} for d in docs], "traLoi": None, "phuongPhap": None}
    if HAS_SKLEARN:
        # Tên tài liệu được lặp lại để tăng trọng số; n-gram (1,2) để bắt cụm như "chuyen tien", "tiet kiem"
        corpus = [norm(f"{d['ten']} {d['ten']} {d['tuKhoa']} {d['tuKhoa']} {d['tomTat']} {d['nhom']}") for d in docs]
        vec = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)
        M = vec.fit_transform(corpus)
        sims = cosine_similarity(vec.transform([norm(q)]), M).ravel()
        kq = [d | {"diem": round(float(s) * 100, 1)} for d, s in zip(docs, sims) if s > 0.05]
        phuong_phap = "TF-IDF + cosine similarity (scikit-learn)"
    else:
        kq = []
        for d in docs:
            ten, kw, tt = norm(d["ten"]), norm(d["tuKhoa"]), norm(d["tomTat"])
            s = sum((3 if w in ten else 0) + (2 if w in kw else 0) + (1 if w in tt else 0) for w in terms)
            if s:
                kq.append(d | {"diem": s})
        phuong_phap = "So khớp từ khóa có trọng số"
    kq.sort(key=lambda d: -d["diem"])
    tra_loi = f'Theo tài liệu "{kq[0]["ten"]}": {kq[0]["tomTat"]}' if kq else None
    return {"ketQua": kq, "traLoi": tra_loi, "phuongPhap": phuong_phap}
