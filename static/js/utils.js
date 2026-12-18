/* =========================================================
   TIỆN ÍCH DÙNG CHUNG: định dạng, icon, modal, toast...
   ========================================================= */
const U = {
  today() { const t = new Date(); t.setHours(0, 0, 0, 0); return t; },

  // 'YYYY-MM-DD' hoặc ISO -> Date (theo giờ địa phương)
  toDate(v) {
    if (!v) return null;
    if (v instanceof Date) return v;
    if (/^\d{4}-\d{2}-\d{2}$/.test(v)) { const [y, m, d] = v.split('-').map(Number); return new Date(y, m - 1, d); }
    return new Date(v);
  },
  // Số ngày từ hôm nay tới ngày v (âm = đã qua)
  daysFromToday(v) {
    const d = U.toDate(v); if (!d) return null;
    const x = new Date(d); x.setHours(0, 0, 0, 0);
    return Math.round((x - U.today()) / 86400000);
  },
  isoDate(d) { const x = U.toDate(d); return `${x.getFullYear()}-${String(x.getMonth() + 1).padStart(2, '0')}-${String(x.getDate()).padStart(2, '0')}`; },
  fmtDate(v) { const d = U.toDate(v); if (!d) return '—'; const p = n => String(n).padStart(2, '0'); return `${p(d.getDate())}/${p(d.getMonth() + 1)}/${d.getFullYear()}`; },
  fmtDateTime(v) { const d = U.toDate(v); if (!d) return '—'; const p = n => String(n).padStart(2, '0'); return `${p(d.getDate())}/${p(d.getMonth() + 1)} ${p(d.getHours())}:${p(d.getMinutes())}`; },
  fmtMoney(n, cur = 'VND') {
    if (n === null || n === undefined) return '—';
    if (cur === 'USD') return n.toLocaleString('en-US') + ' USD';
    return Math.round(n).toLocaleString('vi-VN') + ' ₫';
  },
  // Rút gọn: 1,25 tỷ / 850 tr
  fmtShort(n) {
    if (n === null || n === undefined) return '—';
    const a = Math.abs(n), s = n < 0 ? '-' : '';
    if (a >= 1e9) return s + (a / 1e9).toLocaleString('vi-VN', { maximumFractionDigits: 2 }) + ' tỷ';
    if (a >= 1e6) return s + (a / 1e6).toLocaleString('vi-VN', { maximumFractionDigits: 1 }) + ' tr';
    return s + a.toLocaleString('vi-VN') + ' ₫';
  },
  fmtPct(x, digits = 1) { return (x * 100).toLocaleString('vi-VN', { maximumFractionDigits: digits }) + '%'; },
  age(ns) { const d = U.toDate(ns), t = new Date(); let a = t.getFullYear() - d.getFullYear(); if (t.getMonth() < d.getMonth() || (t.getMonth() === d.getMonth() && t.getDate() < d.getDate())) a--; return a; },

  relDays(v, doneLabel) {
    const n = U.daysFromToday(v);
    if (n === null) return '';
    if (n === 0) return 'Hôm nay';
    if (n === 1) return 'Ngày mai';
    if (n === -1) return 'Hôm qua';
    if (n > 0) return `Còn ${n} ngày`;
    return doneLabel || `Quá hạn ${-n} ngày`;
  },
  deadlineHtml(v, finished) {
    const n = U.daysFromToday(v);
    let cls = 'muted';
    if (!finished) { if (n < 0) cls = 'text-red bold'; else if (n === 0) cls = 'text-orange bold'; else if (n <= 2) cls = 'text-orange'; }
    return `<span class="${cls}">${U.fmtDate(v)}</span>${finished ? '' : `<div class="small ${cls}">${U.relDays(v)}</div>`}`;
  },

  esc(s) { return String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c])); },
  initials(name) { const p = (name || '?').trim().split(/\s+/); return (p.length > 1 ? p[p.length - 2][0] : '') + p[p.length - 1][0]; },
  // Tô sáng từ khóa (không phân biệt dấu): "chuyen tien" khớp "Chuyển tiền"
  highlight(text, terms) {
    text = String(text ?? '');
    if (!terms || !terms.length) return U.esc(text);
    const chars = Array.from(text); const normChars = chars.map(c => U.norm(c) || c);
    const normStr = normChars.join(''); const mark = new Array(chars.length).fill(false);
    // vị trí ký tự gốc tương ứng mỗi ký tự trong chuỗi chuẩn hóa
    const idx = []; normChars.forEach((n, i) => { for (let k = 0; k < n.length; k++) idx.push(i); });
    terms.filter(t => t.length >= 2).forEach(t => { let p = normStr.indexOf(t); while (p !== -1) { for (let k = p; k < p + t.length; k++) mark[idx[k]] = true; p = normStr.indexOf(t, p + t.length); } });
    let out = '', open = false;
    chars.forEach((c, i) => { if (mark[i] && !open) { out += '<mark>'; open = true; } if (!mark[i] && open) { out += '</mark>'; open = false; } out += U.esc(c); });
    return out + (open ? '</mark>' : '');
  },
  fmtSize(b) { if (!b) return ''; return b > 1048576 ? (b / 1048576).toFixed(1) + ' MB' : Math.max(1, Math.round(b / 1024)) + ' KB'; },
  qs(name) { return new URLSearchParams(location.search).get(name); },
  norm(s) { return String(s || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/đ/g, 'd'); },

  STATUS_CLS: {
    'Tiếp nhận': 'bg-gray', 'Đang xử lý': 'bg-blue', 'Chờ bổ sung': 'bg-orange', 'Chờ phê duyệt': 'bg-purple', 'Hoàn tất': 'bg-green', 'Từ chối': 'bg-red',
    'Chưa làm': 'bg-gray', 'Đang làm': 'bg-blue', 'Hoàn thành': 'bg-green',
    'Đã nhận': 'bg-green', 'Chưa nhận': 'bg-gray', 'Cần bổ sung': 'bg-orange',
    'Cao': 'bg-red', 'Trung bình': 'bg-orange', 'Thấp': 'bg-gray',
    'Ưu tiên': 'bg-purple', 'Thông thường': 'bg-gray',
    'Hoạt động': 'bg-green', 'Tạm khóa': 'bg-red', 'Đang hiệu lực': 'bg-green', 'Đang sử dụng': 'bg-green', 'Trong hạn': 'bg-green', 'Quá hạn': 'bg-red',
    'Tốt': 'bg-green', 'Theo dõi': 'bg-orange', 'Cảnh báo': 'bg-red', 'Đạt': 'bg-green', 'Vượt': 'bg-cyan'
  },
  pill(text, cls) { return `<span class="pill ${cls || U.STATUS_CLS[text] || 'bg-gray'}">${U.esc(text)}</span>`; },

  icons: {
    home: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 10.5 12 3l9 7.5V20a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z"/></svg>',
    users: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="9" cy="8" r="4"/><path d="M2 21c0-3.9 3.1-7 7-7s7 3.1 7 7"/><path d="M16 4a4 4 0 0 1 0 8M22 21c0-3-1.7-5.6-4.2-6.7"/></svg>',
    briefcase: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="2" y="7" width="20" height="14" rx="2"/><path d="M16 7V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v2M2 13h20"/></svg>',
    file: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M8 13h8M8 17h5"/></svg>',
    check: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M9 11l3 3L22 4"/><path d="M21 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11"/></svg>',
    chart: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 3v18h18"/><path d="M7 15l4-4 3 3 6-7"/></svg>',
    bell: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9M13.7 21a2 2 0 0 1-3.4 0"/></svg>',
    spark: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 3l1.9 5.6L19.5 10l-5.6 1.9L12 17.5l-1.9-5.6L4.5 10l5.6-1.4z"/><path d="M19 15l.9 2.1L22 18l-2.1.9L19 21l-.9-2.1L16 18l2.1-.9z"/></svg>',
    search: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="7"/><path d="m21 21-4.3-4.3"/></svg>',
    plus: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4"><path d="M12 5v14M5 12h14"/></svg>',
    logout: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4M16 17l5-5-5-5M21 12H9"/></svg>',
    menu: '<svg viewBox="0 0 24 24" width="22" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 6h18M3 12h18M3 18h18"/></svg>',
    clock: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>',
    piggy: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M19 9c1.1 0 2 .9 2 2v2h-2l-1 3h-2v2h-3v-2h-3v2H7v-2.3A6 6 0 0 1 4 10a6 6 0 0 1 6-6h4a5 5 0 0 1 5 5z"/><circle cx="15" cy="9" r=".6" fill="currentColor"/></svg>',
    gift: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="8" width="18" height="4"/><path d="M12 8v13M19 12v9H5v-9M7.5 8a2.5 2.5 0 1 1 0-5C11 3 12 8 12 8s1-5 4.5-5a2.5 2.5 0 1 1 0 5"/></svg>',
    trend: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="m22 7-8.5 8.5-5-5L2 17"/><path d="M16 7h6v6"/></svg>',
    alert: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0zM12 9v4M12 17h.01"/></svg>',
    card: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="2" y="5" width="20" height="14" rx="2"/><path d="M2 10h20"/></svg>',
    book: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20V3H6.5A2.5 2.5 0 0 0 4 5.5z"/><path d="M4 19.5A2.5 2.5 0 0 0 6.5 22H20v-5"/></svg>',
    edit: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 20h9M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4z"/></svg>',
    trash: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 6h18M8 6V4h8v2M19 6l-1 14H6L5 6"/></svg>',
    phone: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2z"/></svg>',
    refresh: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 12a9 9 0 1 1-3-6.7L21 8M21 3v5h-5"/></svg>'
  },
  ico(name) { return U.icons[name] || ''; },

  // ---------- Toast ----------
  toast(msg, type = 'ok') {
    let w = document.querySelector('.toast-wrap');
    if (!w) { w = document.createElement('div'); w.className = 'toast-wrap'; document.body.appendChild(w); }
    const t = document.createElement('div'); t.className = 'toast ' + type; t.textContent = msg; w.appendChild(t);
    setTimeout(() => t.remove(), 3200);
  },

  // ---------- Modal động ----------
  // U.modal({ title, body (html), okText, onOk(modalEl) -> true để đóng })
  modal({ title, body, okText = 'Lưu', cancelText = 'Hủy', onOk, wide }) {
    U.closeModal();
    const ov = document.createElement('div'); ov.className = 'overlay show'; ov.id = 'dynOverlay';
    const m = document.createElement('div'); m.className = 'modal show'; m.id = 'dynModal';
    if (wide) m.style.width = 'min(820px, calc(100vw - 32px))';
    m.innerHTML = `<div class="modal-head"><h3>${title}</h3><button class="x-btn" data-close>&times;</button></div>
      <div class="modal-body">${body}</div>
      <div class="modal-foot"><button class="btn" data-close>${cancelText}</button>${onOk ? `<button class="btn btn-primary" data-ok>${okText}</button>` : ''}</div>`;
    document.body.append(ov, m);
    m.querySelectorAll('[data-close]').forEach(b => b.onclick = U.closeModal);
    ov.onclick = U.closeModal;
    if (onOk) m.querySelector('[data-ok]').onclick = async () => { const r = await onOk(m); if (r !== false) U.closeModal(); };
    const first = m.querySelector('input, select, textarea'); if (first) setTimeout(() => first.focus(), 50);
    return m;
  },
  closeModal() { document.getElementById('dynOverlay')?.remove(); document.getElementById('dynModal')?.remove(); },

  // ---------- Drawer ----------
  drawer(title, html) {
    let ov = document.getElementById('drawerOverlay'), dr = document.getElementById('drawer');
    if (!dr) {
      ov = document.createElement('div'); ov.className = 'overlay'; ov.id = 'drawerOverlay';
      dr = document.createElement('div'); dr.className = 'drawer'; dr.id = 'drawer';
      document.body.append(ov, dr); ov.onclick = U.closeDrawer;
    }
    dr.innerHTML = `<div class="modal-head"><h3>${title}</h3><button class="x-btn" onclick="U.closeDrawer()">&times;</button></div><div class="drawer-body">${html}</div>`;
    requestAnimationFrame(() => { ov.classList.add('show'); dr.classList.add('show'); });
    return dr;
  },
  closeDrawer() { document.getElementById('drawerOverlay')?.classList.remove('show'); document.getElementById('drawer')?.classList.remove('show'); },

  // ---------- Form helpers ----------
  formData(root) {
    const o = {}; root.querySelectorAll('[name]').forEach(el => { o[el.name] = el.type === 'checkbox' ? el.checked : el.value.trim(); }); return o;
  },
  showErrors(root, errors) {
    root.querySelectorAll('.err').forEach(e => e.textContent = '');
    root.querySelectorAll('.invalid').forEach(e => e.classList.remove('invalid'));
    Object.entries(errors || {}).forEach(([k, v]) => {
      const el = root.querySelector(`[name="${k}"]`); if (el) el.classList.add('invalid');
      const er = root.querySelector(`[data-err="${k}"]`); if (er) er.textContent = v;
    });
  },
  field(label, name, { type = 'text', value = '', required, options, placeholder = '', rows } = {}) {
    let input;
    if (options) input = `<select class="input" name="${name}">${options.map(o => { const [v, t] = Array.isArray(o) ? o : [o, o]; return `<option value="${U.esc(v)}" ${String(v) === String(value) ? 'selected' : ''}>${U.esc(t)}</option>`; }).join('')}</select>`;
    else if (type === 'textarea') input = `<textarea class="input" name="${name}" rows="${rows || 3}" placeholder="${U.esc(placeholder)}">${U.esc(value)}</textarea>`;
    else input = `<input class="input" type="${type}" name="${name}" value="${U.esc(value)}" placeholder="${U.esc(placeholder)}">`;
    return `<div class="field"><label>${label}${required ? ' <span class="req">*</span>' : ''}</label>${input}<div class="err" data-err="${name}"></div></div>`;
  },

  // ---------- Tabs ----------
  initTabs(root = document) {
    root.querySelectorAll('.tabs').forEach(tabs => {
      tabs.querySelectorAll('.tab').forEach(t => t.addEventListener('click', () => {
        tabs.querySelectorAll('.tab').forEach(x => x.classList.remove('active')); t.classList.add('active');
        const scope = tabs.parentElement;
        scope.querySelectorAll(':scope > .tab-panel').forEach(p => p.classList.toggle('active', p.dataset.panel === t.dataset.tab));
      }));
    });
  },

  // ---------- Vòng tròn tiến độ (SVG) ----------
  ring(pct, color = 'var(--primary)', size = 150, label = '', sub = '') {
    const r = size / 2 - 10, c = 2 * Math.PI * r, p = Math.max(0, Math.min(1, pct));
    return `<div class="ring" style="width:${size}px;height:${size}px">
      <svg width="${size}" height="${size}"><circle cx="${size / 2}" cy="${size / 2}" r="${r}" fill="none" stroke="#eef1f6" stroke-width="12"/>
      <circle cx="${size / 2}" cy="${size / 2}" r="${r}" fill="none" stroke="${color}" stroke-width="12" stroke-linecap="round" stroke-dasharray="${c * p} ${c}"/></svg>
      <div class="ring-text"><div><b>${label}</b><span class="small muted">${sub}</span></div></div></div>`;
  }
};
