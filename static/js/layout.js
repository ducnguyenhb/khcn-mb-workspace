/* =========================================================
   LAYOUT CHUNG
   Sidebar, topbar, số đếm được Django dựng sẵn ở phía máy chủ (templates/partials).
   File này chỉ gắn hành vi: menu trên điện thoại, tìm kiếm nhanh, ngày hiện tại,
   khôi phục dữ liệu demo và cập nhật số đếm sau mỗi thao tác.
   ========================================================= */
const Layout = {
  init(active) {
    const user = API.currentUser();
    if (!user) { location.href = '/dang-nhap/'; return null; }
    if (this._ready) return user;
    this._ready = true;
    document.getElementById('todayLbl').textContent = new Date().toLocaleDateString('vi-VN', { weekday: 'long', day: '2-digit', month: '2-digit', year: 'numeric' });
    document.getElementById('menuBtn').onclick = () => document.getElementById('sidebar').classList.toggle('open');
    document.getElementById('resetData').onclick = async e => {
      e.preventDefault();
      if (!confirm('Khôi phục toàn bộ dữ liệu demo về trạng thái ban đầu?')) return;
      try { await API.resetData(); location.reload(); } catch (err) { U.toast(err.message, 'err'); }
    };
    this.initSearch();
    return user;
  },

  initSearch() {
    const inp = document.getElementById('gSearch'), res = document.getElementById('gResults');
    let timer;
    inp.addEventListener('input', () => {
      clearTimeout(timer);
      timer = setTimeout(async () => {
        if (!inp.value.trim()) { res.style.display = 'none'; return; }
        const r = await API.search(inp.value);
        res.innerHTML = r.length ? r.map(x => `<a href="${x.link}"><span class="tag">${x.loai}</span> <b>${U.esc(x.ten)}</b><div class="small muted">${U.esc(x.sub)}</div></a>`).join('') : '<div class="empty">Không tìm thấy kết quả</div>';
        res.style.display = 'block';
      }, 200);
    });
    document.addEventListener('click', e => { if (!e.target.closest('.global-search')) res.style.display = 'none'; });
  },

  // Cập nhật số đếm trên menu và chuông cảnh báo sau khi dữ liệu thay đổi
  async refreshBadges() {
    try {
      const b = await API.getBadgeCounts();
      document.querySelectorAll('[data-badge]').forEach(el => { const n = b[el.dataset.badge] || 0; el.textContent = n; el.hidden = !n; });
    } catch (e) { /* bỏ qua */ }
  }
};
