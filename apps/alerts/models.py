"""
Cảnh báo được SINH ĐỘNG theo quy tắc từ dữ liệu hiện có (xem services.py) nên không lưu bảng cảnh báo.
Bảng CANHBAO_XULY chỉ lưu những cảnh báo chuyên viên đã đánh dấu "đã xử lý".
"""
from django.conf import settings
from django.db import models


class CanhBaoXuLy(models.Model):
    chuyen_vien = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, to_field="ma_cv",
                                    db_column="MaCV", related_name="canh_bao_xu_ly")
    ma_canh_bao = models.CharField("Mã cảnh báo", max_length=80)
    thoi_gian = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "CANHBAO_XULY"
        verbose_name = verbose_name_plural = "Cảnh báo đã xử lý"
        unique_together = [("chuyen_vien", "ma_canh_bao")]
