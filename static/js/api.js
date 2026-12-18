/* =========================================================
   LỚP TRUY CẬP DỮ LIỆU (API CLIENT)
   ---------------------------------------------------------
   Mỗi hàm gọi 1 REST API của Backend Python/Django bằng fetch().
   - Xác thực: cookie phiên (session) của Django, gửi kèm X-CSRFToken cho POST/PUT/DELETE.
   - Lỗi nghiệp vụ: Backend trả {message, errors} -> hàm ném ra đúng đối tượng đó
     để các form hiển thị lỗi theo từng trường (U.showErrors).
   Giao diện (pages/*.js) chỉ gọi API.* nên không phụ thuộc cách lưu trữ dữ liệu.
   ========================================================= */
const API = (() => {
  const BASE = '/api';

  function csrfToken() {
    const m = document.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/);
    return m ? decodeURIComponent(m[1]) : '';
  }

  async function request(method, path, { params, data } = {}) {
    let url = BASE + path;
    if (params) {
      const q = new URLSearchParams(Object.entries(params).filter(([, v]) => v !== undefined && v !== null && v !== '' && v !== false));
      if ([...q].length) url += '?' + q;
    }
    const opt = { method, credentials: 'same-origin', headers: { Accept: 'application/json' } };
    if (method !== 'GET') opt.headers['X-CSRFToken'] = csrfToken();
    if (data !== undefined) { opt.headers['Content-Type'] = 'application/json'; opt.body = JSON.stringify(data); }
    let res;
    try { res = await fetch(url, opt); }
    catch (e) { const err = { message: 'Không kết nối được máy chủ. Kiểm tra server Django đang chạy.', errors: {} }; U.toast(err.message, 'err'); throw err; }
    if (res.status === 401) { location.href = '/dang-nhap/?next=' + encodeURIComponent(location.pathname + location.search); throw { message: 'Hết phiên đăng nhập', errors: {} }; }
    const body = await res.json().catch(() => ({}));
    if (!res.ok) throw { message: body.message || `Lỗi máy chủ (${res.status})`, errors: body.errors || {}, status: res.status };
    return body;
  }
  const get = (p, params) => request('GET', p, { params });
  const post = (p, data) => request('POST', p, { data });
  const put = (p, data) => request('PUT', p, { data: data || {} });
  const del = p => request('DELETE', p);
  const enc = encodeURIComponent;
  let formMapCache = null;

  return {
    BASE,
    // ---------- Xác thực ----------
    currentUser: () => window.APP_USER || null,          // do Django nhúng vào base.html
    logout() { location.href = '/dang-xuat/'; },

    // ---------- Khách hàng ----------
    getCustomers: (f = {}) => get('/customers/', f),                                  // GET  /api/customers
    getCustomer: maKH => get('/customers/' + enc(maKH)),                              // GET  /api/customers/{id}
    saveCustomer: (data, maKH) => maKH ? put('/customers/' + enc(maKH), data) : post('/customers/', data),
    getMyCustomersLite: () => get('/customers/lite'),

    // ---------- Nghiệp vụ ----------
    getNghiepVuList: (f = {}) => get('/transactions', f),                             // GET  /api/transactions
    getNghiepVu: maNV => get('/transactions/' + enc(maNV)),                           // GET  /api/transactions/{id}
    createNghiepVu: data => post('/transactions', data),                              // POST /api/transactions
    changeStatus: (maNV, trangThai, ghiChu = '') => put(`/transactions/${enc(maNV)}/status`, { trangThai, ghiChu }),
    getMyOpenNV: () => get('/transactions', { open: 1 }).then(l => l.map(n => ({ maNV: n.maNV, maKH: n.maKH, loaiNV: n.loaiNV, tenKH: n.tenKH }))),

    // ---------- Hồ sơ / chứng từ ----------
    getHoSoList: (f = {}) => get('/documents', f),                                    // GET  /api/documents
    updateHoSo: (maHS, trangThai, ghiChu) => put('/documents/' + enc(maHS), { trangThai, ghiChu }),

    // ---------- Công việc ----------
    getTasks: () => get('/tasks'),
    saveTask: (data, id) => id ? put('/tasks/' + enc(id), data) : post('/tasks', data),
    setTaskStatus: (id, trangThai) => put(`/tasks/${enc(id)}/status`, { trangThai }),
    deleteTask: id => del('/tasks/' + enc(id)),

    // ---------- Ghi chú ----------
    getNotes: () => get('/notes'),
    addNote: (noiDung, maKH) => post('/notes', { noiDung, maKH: maKH || null }),
    togglePin: id => put(`/notes/${enc(id)}/pin`),
    deleteNote: id => del('/notes/' + enc(id)),

    // ---------- KPI, cảnh báo, dashboard ----------
    getKPI: () => get('/kpi/'),
    getAlerts: () => get('/alerts/'),
    resolveAlert: (id, undo) => put(`/alerts/${enc(id)}/resolve`, { undo: !!undo }),
    getDashboard: () => get('/dashboard'),
    search: q => get('/search', { q }),
    getBadgeCounts: () => get('/badges'),

    // ---------- Danh mục ----------
    getDanhMuc: () => Promise.resolve(DANH_MUC),          // danh mục được Django nhúng sẵn (cũng có ở GET /api/catalog)

    // ---------- Kho tài liệu ----------
    searchTaiLieu: (f = {}) => get('/library/', f),
    getTaiLieuStats: () => get('/library/stats'),
    getTaiLieu: (id, { tangLuotXem = true } = {}) => get('/library/' + enc(id), { view: tangLuotXem ? 1 : 0 }),
    toggleYeuThich: id => put(`/library/${enc(id)}/favorite`),
    addTaiLieu: data => post('/library/', data),
    deleteTaiLieu: id => del('/library/' + enc(id)),
    async mauChoChungTu() { return formMapCache || (formMapCache = await get('/library/form-map')); },
    fileUrl: id => `${BASE}/library/${enc(id)}/file`,

    // ---------- Quản trị demo ----------
    resetData: () => post('/demo/reset'),

    // ---------- AI ----------
    ai: {
      customerSummary: maKH => get('/ai/customer-summary/' + enc(maKH)),
      kpiForecast: () => get('/ai/kpi-forecast'),
      priorities: () => get('/ai/priorities'),
      searchDocs: q => get('/ai/docs/search', { q })
    }
  };
})();
