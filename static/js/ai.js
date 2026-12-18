/* =========================================================
   MÔ-ĐUN AI HỖ TRỢ (phía giao diện)
   Toàn bộ xử lý chạy ở Backend Python (apps/ai/services.py):
     GET /api/ai/customer-summary/{maKH}   tóm tắt khách hàng (tổng hợp 360° + quy tắc)
     GET /api/ai/kpi-forecast              dự báo KPI (ngoại suy + hồi quy tuyến tính scikit-learn)
     GET /api/ai/priorities                gợi ý việc cần ưu tiên
     GET /api/ai/docs/search?q=            tra cứu tài liệu (TF-IDF + cosine)
   ========================================================= */
const AI = {
  customerSummary: maKH => API.ai.customerSummary(maKH),
  kpiForecast: () => API.ai.kpiForecast(),
  priorities: () => API.ai.priorities(),
  searchDocs: q => API.ai.searchDocs(q)
};
