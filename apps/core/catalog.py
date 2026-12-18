"""
DANH MỤC NGHIỆP VỤ DÙNG CHUNG (nguồn dữ liệu duy nhất cho cả Backend và Frontend).
- Trạng thái nghiệp vụ + luồng chuyển trạng thái (state machine).
- Loại nghiệp vụ: nhóm, có cần phê duyệt không, danh sách chứng từ bắt buộc.
- Bảng quy đổi điểm KPI (MÔ PHỎNG - không phải quy định thực tế của MB).
- Danh mục loại tài liệu / nhóm nghiệp vụ của kho tài liệu.
Frontend nhận danh mục này qua API /api/catalog hoặc biến toàn cục DANH_MUC trong base.html.
"""

# Trạng thái nghiệp vụ theo thứ tự luồng xử lý
TRANG_THAI_NV = ['Tiếp nhận', 'Đang xử lý', 'Chờ bổ sung', 'Chờ phê duyệt', 'Hoàn tất', 'Từ chối']

TRANG_THAI_KET_THUC = ['Hoàn tất', 'Từ chối']

# Điều kiện chuyển trạng thái: trạng thái hiện tại -> các trạng thái được phép chuyển tới
CHUYEN_TRANG_THAI = {'Tiếp nhận': ['Đang xử lý', 'Từ chối'],
 'Đang xử lý': ['Chờ bổ sung', 'Chờ phê duyệt', 'Hoàn tất', 'Từ chối'],
 'Chờ bổ sung': ['Đang xử lý', 'Từ chối'],
 'Chờ phê duyệt': ['Hoàn tất', 'Chờ bổ sung', 'Từ chối'],
 'Hoàn tất': [],
 'Từ chối': []}

# Trạng thái yêu cầu hồ sơ đầy đủ trước khi chuyển
CAN_DU_HO_SO = ['Chờ phê duyệt', 'Hoàn tất']

# Trạng thái bắt buộc nhập lý do
CAN_LY_DO = ['Chờ bổ sung', 'Từ chối']

# Loại nghiệp vụ: nhóm, cần phê duyệt, danh sách chứng từ
LOAI_NV = {'Mở tài khoản': {'nhom': 'Tài khoản', 'canPheDuyet': False, 'hoSo': ['CCCD', 'Đơn đề nghị mở tài khoản', 'Mẫu chữ ký']},
 'Gửi tiết kiệm': {'nhom': 'Tiền gửi', 'canPheDuyet': False, 'hoSo': ['CCCD', 'Phiếu gửi tiền tiết kiệm']},
 'Tất toán tiết kiệm': {'nhom': 'Tiền gửi', 'canPheDuyet': False, 'hoSo': ['CCCD', 'Sổ tiết kiệm gốc', 'Giấy đề nghị tất toán']},
 'Vay tiêu dùng': {'nhom': 'Khoản vay',
                   'canPheDuyet': True,
                   'hoSo': ['CCCD', 'Đơn đề nghị vay vốn', 'Hợp đồng lao động', 'Sao kê lương 6 tháng', 'Xác nhận cư trú']},
 'Vay mua nhà': {'nhom': 'Khoản vay',
                 'canPheDuyet': True,
                 'hoSo': ['CCCD',
                          'Đơn đề nghị vay vốn',
                          'Hợp đồng mua bán nhà',
                          'Giấy chứng nhận QSDĐ',
                          'Chứng minh thu nhập',
                          'Giấy xác nhận tình trạng hôn nhân']},
 'Phát hành thẻ': {'nhom': 'Thẻ', 'canPheDuyet': True, 'hoSo': ['CCCD', 'Đơn đề nghị phát hành thẻ', 'Chứng minh thu nhập']},
 'Đăng ký dịch vụ': {'nhom': 'Sản phẩm dịch vụ', 'canPheDuyet': False, 'hoSo': ['CCCD', 'Phiếu đăng ký dịch vụ']},
 'Hủy dịch vụ': {'nhom': 'Sản phẩm dịch vụ', 'canPheDuyet': False, 'hoSo': ['CCCD', 'Phiếu đề nghị hủy dịch vụ']},
 'Sao kê tài khoản': {'nhom': 'Tài khoản', 'canPheDuyet': False, 'hoSo': ['CCCD', 'Phiếu yêu cầu sao kê']},
 'Chuyển tiền quốc tế': {'nhom': 'Chuyển tiền',
                         'canPheDuyet': True,
                         'hoSo': ['CCCD / Hộ chiếu',
                                  'Lệnh chuyển tiền',
                                  'Chứng từ chứng minh mục đích',
                                  'Giấy tờ người thụ hưởng']}}

UU_TIEN = ['Cao', 'Trung bình', 'Thấp']

TRANG_THAI_HO_SO = ['Chưa nhận', 'Đã nhận', 'Cần bổ sung']

TRANG_THAI_CONG_VIEC = ['Chưa làm', 'Đang làm', 'Hoàn thành']

PHAN_KHUC_KH = ['Thông thường', 'Ưu tiên']

# Mục tiêu điểm KPI theo nhóm hoạt động (mô phỏng)
KPI_NHOM = [{'nhom': 'Tài khoản', 'mucTieu': 40},
 {'nhom': 'Huy động', 'mucTieu': 100},
 {'nhom': 'Thẻ', 'mucTieu': 30},
 {'nhom': 'Sản phẩm dịch vụ', 'mucTieu': 30},
 {'nhom': 'Khác', 'mucTieu': 30}]

# Bảng quy đổi điểm KPI (mô phỏng)
KPI_QUY_DOI = [{'hoatDong': 'Mở tài khoản', 'dieuKien': '01 tài khoản hợp lệ', 'diem': '+3', 'nhom': 'Tài khoản'},
 {'hoatDong': 'Huy động tiền gửi', 'dieuKien': 'Mỗi 100 triệu đồng', 'diem': '+10', 'nhom': 'Huy động'},
 {'hoatDong': 'Phát hành thẻ', 'dieuKien': '01 thẻ hợp lệ', 'diem': '+5', 'nhom': 'Thẻ'},
 {'hoatDong': 'Đăng ký sản phẩm dịch vụ', 'dieuKien': '01 sản phẩm', 'diem': '+4', 'nhom': 'Sản phẩm dịch vụ'},
 {'hoatDong': 'Giải ngân khoản vay', 'dieuKien': 'Hồ sơ vay hoàn tất', 'diem': '+8', 'nhom': 'Khác'},
 {'hoatDong': 'Chuyển tiền quốc tế', 'dieuKien': '01 giao dịch hoàn tất', 'diem': '+3', 'nhom': 'Khác'},
 {'hoatDong': 'Sao kê / nghiệp vụ khác', 'dieuKien': 'Nghiệp vụ hoàn tất', 'diem': '+1', 'nhom': 'Khác'}]

LOAI_TAI_LIEU = ['Biểu mẫu', 'Chứng từ mẫu', 'Quy trình', 'Quy định – chính sách', 'Hướng dẫn', 'Biểu phí – lãi suất']

NHOM_NGHIEP_VU_TL = ['Tài khoản', 'Tiền gửi', 'Khoản vay', 'Thẻ', 'Sản phẩm dịch vụ', 'Chuyển tiền', 'Chung']



def danh_muc(muc_tieu_thang: int = 230) -> dict:
    """Trả danh mục theo đúng cấu trúc Frontend sử dụng (DANH_MUC trong JS)."""
    return {
        "TRANG_THAI_NV": TRANG_THAI_NV,
        "CHUYEN_TRANG_THAI": CHUYEN_TRANG_THAI,
        "CAN_DU_HO_SO": CAN_DU_HO_SO,
        "LOAI_NV": LOAI_NV,
        "KPI_NHOM": KPI_NHOM,
        "KPI_QUY_DOI": KPI_QUY_DOI,
        "KPI_MUC_TIEU_THANG": muc_tieu_thang,
        "UU_TIEN": UU_TIEN,
        "TRANG_THAI_HO_SO": TRANG_THAI_HO_SO,
        "TRANG_THAI_CONG_VIEC": TRANG_THAI_CONG_VIEC,
        "PHAN_KHUC_KH": PHAN_KHUC_KH,
    }
