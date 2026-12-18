"""
KHO TÀI LIỆU NGHIỆP VỤ
- Tìm kiếm không phân biệt dấu, hiểu một số cách gọi khác (sổ đỏ → giấy chứng nhận/thế chấp...).
- Chấm điểm liên quan theo trọng số trường: mã 6, tên 5, từ khóa/mục đích/nghiệp vụ/chứng từ 3, loại 2, mô tả/nội dung 1.
- Ưu tiên kết quả khớp TẤT CẢ điều kiện; nếu không có thì trả kết quả "gần đúng" (khớp ≥ 1/2 điều kiện).
"""
import base64
import binascii
import json
import re
import time

from django.conf import settings
from django.core.files.base import ContentFile
from django.db.models import F

from apps.core import catalog
from apps.core.utils import ApiError, norm, now, today

from .models import TaiLieu, TaiLieuTuongTac

DONG_NGHIA = {
    "so tiet kiem": ["so tiet kiem", "tiet kiem"], "gui tien": ["gui tien", "tiet kiem"], "atm": ["atm", "the ghi no"],
    "credit": ["the tin dung"], "visa": ["visa", "xac nhan so du", "sao ke"], "du hoc": ["du hoc", "hoc phi"],
    "stk": ["tai khoan"], "ho khau": ["ho khau", "cu tru"], "can cuoc": ["can cuoc", "cccd"], "cmnd": ["cccd"],
    "so do": ["so do", "giay chung nhan", "the chap"], "mau don": ["bieu mau", "giay de nghi", "don de nghi"],
    "swift": ["swift", "chuyen tien quoc te"],
}
TRONG_SO = [("ma", 6), ("ten", 5), ("tuKhoa", 3), ("mucDich", 3), ("nghiepVu", 3), ("chungTu", 3), ("loai", 2), ("moTa", 1), ("_noiDung", 1)]


def tach_dieu_kien(q: str) -> list:
    """Tách truy vấn thành các điều kiện: cụm đồng nghĩa trước, sau đó từng từ (≥ 2 ký tự)."""
    nq = norm(q).strip()
    rest = " " + re.sub(r"[,;]", " ", nq) + " "
    terms = []
    for k in sorted(DONG_NGHIA, key=len, reverse=True):
        if f" {k} " in rest:
            terms.append(DONG_NGHIA[k])
            rest = rest.replace(f" {k} ", " ", 1)
    terms += [[w] for w in rest.split() if len(w) >= 2]
    return terms


def _text(t: TaiLieu) -> dict:
    return {"ma": norm(t.ma), "ten": norm(t.ten), "tuKhoa": norm(t.tu_khoa), "mucDich": norm(t.muc_dich),
            "nghiepVu": norm(" ".join(t.nghiep_vu)), "chungTu": norm(" ".join(t.chung_tu or [])), "loai": norm(t.loai),
            "moTa": norm(t.mo_ta), "_noiDung": norm(json.dumps(t.noi_dung or "", ensure_ascii=False))}


def _tuong_tac(user):
    return {x.tai_lieu_id: x for x in TaiLieuTuongTac.objects.filter(chuyen_vien=user)}


def _gan_day(user) -> list:
    return list(TaiLieuTuongTac.objects.filter(chuyen_vien=user, lan_xem_cuoi__isnull=False)
                .order_by("-lan_xem_cuoi").values_list("tai_lieu_id", flat=True)[:12])


def search(user, q="", loai="", nghiep_vu="", dinh_dang="", chi_yeu_thich=False, gan_day=False, sap_xep="lienquan") -> dict:
    tt = _tuong_tac(user)
    kho = list(TaiLieu.objects.all())
    if loai:
        kho = [t for t in kho if t.loai == loai]
    if nghiep_vu:
        kho = [t for t in kho if nghiep_vu in t.nghiep_vu]
    if dinh_dang:
        kho = [t for t in kho if t.dinh_dang == dinh_dang]
    if chi_yeu_thich:
        kho = [t for t in kho if tt.get(t.ma) and tt[t.ma].yeu_thich]
    if gan_day:
        by_id = {t.ma: t for t in kho}
        kho = [by_id[i] for i in _gan_day(user) if i in by_id]

    terms = tach_dieu_kien(q)
    nq = norm(q).strip()
    gan_dung = False
    if terms:
        scored = []
        for t in kho:
            x = _text(t)
            s, matched, truong = 0, 0, set()
            for alts in terms:
                hit = False
                for f, w in TRONG_SO:
                    if any(a in x[f] for a in alts):
                        s += w
                        hit = True
                        if f != "_noiDung":
                            truong.add(f)
                matched += hit
            if len(nq) > 3 and nq in x["ten"]:
                s += 10                                   # khớp nguyên cụm trong tên
            scored.append((t, s, matched, sorted(truong)))
        ket_qua = [r for r in scored if r[2] == len(terms)]
        if not ket_qua:
            ket_qua = [r for r in scored if r[2] > 0 and r[2] >= -(-len(terms) // 2)]
            gan_dung = True
        rows = [(t, s * (m / len(terms)), tr) for t, s, m, tr in ket_qua]
    else:
        rows = [(t, 0, []) for t in kho]

    def item(t, diem, truong):
        x = tt.get(t.ma)
        d = t.to_dict(yeu_thich=bool(x and x.yeu_thich))
        return d | {"diem": diem, "khopTruong": truong}

    items = [item(*r) for r in rows]
    sorters = {
        "lienquan": lambda d: (-d["diem"], -d["luotXem"]),
        "xemnhieu": lambda d: -d["luotXem"],
        "ten": lambda d: norm(d["ten"]),
    }
    if not gan_day or terms:
        if sap_xep == "moinhat":
            items.sort(key=lambda d: d["ngayCapNhat"], reverse=True)
        else:
            items.sort(key=sorters.get(sap_xep, sorters["lienquan"]))
    return {"ketQua": items, "ganDung": gan_dung, "tuKhoa": list(dict.fromkeys(a for alts in terms for a in alts))}


def stats(user) -> dict:
    kho = list(TaiLieu.objects.all())
    tt = _tuong_tac(user)
    return {
        "tong": len(kho), "yeuThich": sum(1 for x in tt.values() if x.yeu_thich), "ganDay": len(_gan_day(user)),
        "theoLoai": [{"ten": l, "so": sum(1 for t in kho if t.loai == l)} for l in catalog.LOAI_TAI_LIEU],
        "theoNghiepVu": [{"ten": n, "so": sum(1 for t in kho if n in t.nghiep_vu)} for n in catalog.NHOM_NGHIEP_VU_TL],
    }


def detail(user, ma, tang_luot_xem=True) -> dict:
    t = TaiLieu.objects.filter(ma=ma).first()
    if not t:
        raise ApiError("Không tìm thấy tài liệu", status=404)
    x, _ = TaiLieuTuongTac.objects.get_or_create(chuyen_vien=user, tai_lieu=t)
    if tang_luot_xem:
        TaiLieu.objects.filter(ma=ma).update(luot_xem=F("luot_xem") + 1)
        t.refresh_from_db()
        x.lan_xem_cuoi = now()
        x.save()
    lien_quan = sorted((o for o in TaiLieu.objects.exclude(ma=ma)
                        if any(n in t.nghiep_vu and n != "Chung" for n in o.nghiep_vu)),
                       key=lambda o: -o.luot_xem)[:5]
    tt = _tuong_tac(user)
    return t.to_dict(yeu_thich=x.yeu_thich) | {
        "lienQuan": [o.to_dict(yeu_thich=bool(tt.get(o.ma) and tt[o.ma].yeu_thich)) for o in lien_quan]}


def toggle_favorite(user, ma) -> bool:
    t = TaiLieu.objects.filter(ma=ma).first()
    if not t:
        raise ApiError("Không tìm thấy tài liệu", status=404)
    x, _ = TaiLieuTuongTac.objects.get_or_create(chuyen_vien=user, tai_lieu=t)
    x.yeu_thich = not x.yeu_thich
    x.save()
    return x.yeu_thich


def add(user, data: dict) -> dict:
    e = {}
    if len(data.get("ten") or "") < 3:
        e["ten"] = "Nhập tên tài liệu"
    if data.get("loai") not in catalog.LOAI_TAI_LIEU:
        e["loai"] = "Chọn loại tài liệu"
    if not data.get("nghiepVu"):
        e["nghiepVu"] = "Chọn ít nhất 1 nghiệp vụ"
    raw = None
    if not data.get("fileData"):
        e["file"] = "Chọn tệp cần tải lên"
    else:
        try:
            raw = base64.b64decode(str(data["fileData"]).split(",", 1)[-1], validate=False)
        except (binascii.Error, ValueError):
            e["file"] = "Tệp không hợp lệ"
        if raw is not None and len(raw) > settings.KHCN["TAI_LIEU_MAX_BYTES"]:
            e["file"] = "Tệp vượt quá 3 MB"
    if e:
        raise ApiError("Dữ liệu không hợp lệ", e)
    so_tai_len = TaiLieu.objects.filter(nguon="Tải lên").count() + 1
    ma = f"TL-{so_tai_len:03d}-{str(int(time.time() * 1000))[-4:]}"
    ten_tep = data.get("fileName") or "tai-lieu"
    t = TaiLieu(ma=ma, ten=data["ten"], loai=data["loai"], nghiep_vu=list(data["nghiepVu"]), muc_dich=data.get("mucDich") or "",
                mo_ta=data.get("moTa") or "", tu_khoa=data.get("tuKhoa") or "", dinh_dang=ten_tep.rsplit(".", 1)[-1].upper(),
                ngay_cap_nhat=today(), ngay_hieu_luc=today(), nguon="Tải lên", nguoi_tai_len=user.ho_ten,
                ten_tep=ten_tep, mime=data.get("mime") or "", kich_thuoc=len(raw))
    t.tep.save(f"{ma}_{re.sub(r'[^A-Za-z0-9._-]', '_', ten_tep)}", ContentFile(raw), save=False)
    t.save()
    return t.to_dict()


def delete(user, ma):
    t = TaiLieu.objects.filter(ma=ma).first()
    if not t or t.nguon != "Tải lên":
        raise ApiError("Chỉ xóa được tài liệu do bạn tải lên")
    if t.nguoi_tai_len != user.ho_ten and not user.la_quan_ly:
        raise ApiError("Bạn không có quyền xóa tài liệu của người khác", status=403)
    if t.tep:
        t.tep.delete(save=False)
    t.delete()


def form_map() -> dict:
    """Tên chứng từ trong hồ sơ nghiệp vụ -> các biểu mẫu tương ứng trong kho."""
    m = {}
    for t in TaiLieu.objects.all():
        for c in t.chung_tu or []:
            m.setdefault(c, []).append({"id": t.ma, "ten": t.ten, "loai": t.loai})
    return m
