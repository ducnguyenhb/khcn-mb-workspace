/* ===== KHO TÀI LIỆU: biểu mẫu, chứng từ mẫu, quy trình, quy định, biểu phí ===== */
(async function () {
  if (!Layout.init('tai-lieu')) return;
  const page = document.getElementById('page');
  const st = { q: U.qs('q') || '', loai: '', nghiepVu: '', dinhDang: '', chiYeuThich: false, ganDay: false, sapXep: 'lienquan', view: 'grid' };
  try { st.view = localStorage.getItem('khcn_tl_view') || 'grid'; } catch (e) { }
  const GOI_Y = ['vay mua nhà', 'chuyển tiền du học', 'tất toán', 'lãi suất', 'thẻ tín dụng', 'sao kê', 'cccd', 'mở tài khoản'];
  const ICON_LOAI = { 'Biểu mẫu': '📝', 'Chứng từ mẫu': '📎', 'Quy trình': '🔁', 'Quy định – chính sách': '⚖️', 'Hướng dẫn': '💡', 'Biểu phí – lãi suất': '💰' };

  document.getElementById('pageActions').innerHTML = `<button class="btn btn-primary" id="uploadBtn">${U.ico('plus')} Tải tài liệu lên</button>`;
  page.innerHTML = `
    <div class="card mb"><div class="card-body">
      <div class="doc-search">${U.ico('search')}<input id="q" placeholder="Tìm theo tên, mã, mục đích, nghiệp vụ, từ khóa… (vd: hồ sơ vay mua nhà, chuyen tien du hoc)" autocomplete="off"></div>
      <div class="flex wrap small" style="margin-top:10px"><span class="muted">Gợi ý:</span>${GOI_Y.map(g => `<button class="chip" data-goiy="${g}">${g}</button>`).join('')}</div>
      <div class="chips" id="loaiChips" style="margin-top:12px"></div>
    </div></div>
    <div class="grid g-side">
      <div class="card" style="align-self:start">
        <div class="side-list" id="sideTop" style="padding:8px 0"></div>
        <div class="card-body" style="padding:10px 18px 4px;border-top:1px solid var(--line)"><b class="small">THEO NGHIỆP VỤ</b></div>
        <div class="side-list" id="sideNV" style="padding-bottom:8px"></div>
        <div class="card-body" style="padding:10px 18px 4px;border-top:1px solid var(--line)"><b class="small">ĐỊNH DẠNG</b></div>
        <div class="side-list" id="sideDD" style="padding-bottom:8px"></div>
      </div>
      <div>
        <div class="flex between wrap mb">
          <div id="resultInfo" class="muted"></div>
          <div class="flex">
            <select class="input" id="sapXep" style="width:auto"><option value="lienquan">Phù hợp nhất</option><option value="moinhat">Mới cập nhật</option><option value="xemnhieu">Xem nhiều nhất</option><option value="ten">Tên A → Z</option></select>
            <div class="flex" style="gap:0"><button class="btn btn-sm" data-view="grid" title="Dạng lưới">▦</button><button class="btn btn-sm" data-view="list" title="Dạng danh sách">☰</button></div>
          </div>
        </div>
        <div id="results"></div>
      </div>
    </div>`;

  const $q = document.getElementById('q'); $q.value = st.q;

  // ---------- Bộ lọc bên trái + chip loại ----------
  async function renderFilters() {
    const s = await API.getTaiLieuStats();
    document.getElementById('loaiChips').innerHTML = [['', 'Tất cả', s.tong], ...s.theoLoai.map(l => [l.ten, `${ICON_LOAI[l.ten]} ${l.ten}`, l.so])]
      .map(([v, t, n]) => `<button class="chip ${st.loai === v ? 'active' : ''}" data-loai="${v}">${t}<span class="n">${n}</span></button>`).join('');
    document.getElementById('sideTop').innerHTML = `
      <a href="#" data-top="all" class="${!st.chiYeuThich && !st.ganDay ? 'active' : ''}"><span>📚 Tất cả tài liệu</span><span>${s.tong}</span></a>
      <a href="#" data-top="fav" class="${st.chiYeuThich ? 'active' : ''}"><span>⭐ Yêu thích</span><span>${s.yeuThich}</span></a>
      <a href="#" data-top="recent" class="${st.ganDay ? 'active' : ''}"><span>🕘 Xem gần đây</span><span>${s.ganDay}</span></a>`;
    document.getElementById('sideNV').innerHTML = [['', 'Tất cả nghiệp vụ', s.tong], ...s.theoNghiepVu.map(n => [n.ten, n.ten, n.so])]
      .map(([v, t, n]) => `<a href="#" data-nv="${v}" class="${st.nghiepVu === v ? 'active' : ''}"><span>${t}</span><span class="muted">${n}</span></a>`).join('');
    const dds = [...new Set((await API.searchTaiLieu({})).ketQua.map(t => t.dinhDang))].sort();
    document.getElementById('sideDD').innerHTML = ['', ...dds].map(v => `<a href="#" data-dd="${v}" class="${st.dinhDang === v ? 'active' : ''}"><span>${v || 'Tất cả định dạng'}</span></a>`).join('');

    document.querySelectorAll('[data-loai]').forEach(b => b.onclick = () => { st.loai = b.dataset.loai; refresh(); });
    document.querySelectorAll('[data-top]').forEach(a => a.onclick = e => { e.preventDefault(); st.chiYeuThich = a.dataset.top === 'fav'; st.ganDay = a.dataset.top === 'recent'; refresh(); });
    document.querySelectorAll('[data-nv]').forEach(a => a.onclick = e => { e.preventDefault(); st.nghiepVu = a.dataset.nv; refresh(); });
    document.querySelectorAll('[data-dd]').forEach(a => a.onclick = e => { e.preventDefault(); st.dinhDang = a.dataset.dd; refresh(); });
  }

  // ---------- Kết quả ----------
  async function renderResults() {
    st.q = $q.value;
    const r = await API.searchTaiLieu(st);
    const list = r.ketQua; const terms = r.tuKhoa;
    const boLoc = [st.loai, st.nghiepVu, st.dinhDang, st.chiYeuThich && 'Yêu thích', st.ganDay && 'Xem gần đây'].filter(Boolean);
    document.getElementById('resultInfo').innerHTML = (st.q.trim() ? `Tìm thấy <b>${list.length}</b> tài liệu cho “<b>${U.esc(st.q)}</b>”` : `<b>${list.length}</b> tài liệu`) +
      (boLoc.length ? ` · lọc: ${boLoc.map(b => `<span class="tag">${U.esc(b)}</span>`).join(' ')} <a href="#" id="clearF" class="small">Xóa lọc</a>` : '') +
      (r.ganDung && list.length ? `<div class="small text-orange">Không có tài liệu khớp đủ tất cả từ khóa – đang hiển thị kết quả gần đúng.</div>` : '');
    document.querySelectorAll('[data-view]').forEach(b => b.classList.toggle('btn-primary', b.dataset.view === st.view));
    const box = document.getElementById('results');
    if (!list.length) { box.innerHTML = `<div class="card empty">Không tìm thấy tài liệu phù hợp.<br><span class="small">Thử từ khóa khác, bỏ bớt bộ lọc, hoặc <a href="#" id="emptyUpload">tải tài liệu mới lên</a>.</span></div>`; document.getElementById('emptyUpload').onclick = e => { e.preventDefault(); openUpload(); }; }
    else if (st.view === 'grid') {
      box.innerHTML = `<div class="doc-grid">${list.map(t => `
        <div class="doc-card" data-open="${t.id}">
          <div class="doc-top">${fileIcon(t.dinhDang)}
            <div style="flex:1;min-width:0"><div class="small muted">${U.highlight(t.ma, terms)} · ${ICON_LOAI[t.loai] || ''} ${t.loai}</div><h4>${U.highlight(t.ten, terms)}</h4></div>
            <button class="star ${t.yeuThich ? 'on' : ''}" data-star="${t.id}" title="Yêu thích">★</button></div>
          <div class="doc-desc"><b>Mục đích:</b> ${U.highlight(t.mucDich || t.moTa, terms)}</div>
          <div class="flex wrap" style="gap:4px">${t.nghiepVu.map(n => `<span class="tag">${U.highlight(n, terms)}</span>`).join('')}${t.nguon === 'Tải lên' ? '<span class="pill bg-cyan no-dot">Tải lên</span>' : ''}</div>
          ${st.q.trim() && t.khopTruong.length ? `<div class="small muted">Khớp: ${t.khopTruong.map(f => TEN_TRUONG[f]).join(', ')}</div>` : ''}
          <div class="doc-foot"><span>Cập nhật ${U.fmtDate(t.ngayCapNhat)}</span><span>👁 ${t.luotXem}${t.soTrang ? ' · ' + t.soTrang + ' tr' : ''}${t.kichThuoc ? ' · ' + U.fmtSize(t.kichThuoc) : ''}</span></div>
        </div>`).join('')}</div>`;
    } else {
      box.innerHTML = `<div class="card doc-list"><div class="table-wrap"><table class="tbl">
        <thead><tr><th style="width:40px"></th><th>Tài liệu</th><th>Loại</th><th>Nghiệp vụ</th><th>Cập nhật</th><th class="num">Lượt xem</th><th></th></tr></thead>
        <tbody>${list.map(t => `<tr class="clickable" data-open="${t.id}">
          <td>${fileIcon(t.dinhDang, true)}</td>
          <td><b>${U.highlight(t.ten, terms)}</b><div class="small muted">${U.highlight(t.ma, terms)} · ${U.highlight(t.mucDich || t.moTa, terms)}</div></td>
          <td class="small">${t.loai}</td><td class="small">${t.nghiepVu.map(n => U.highlight(n, terms)).join(', ')}</td>
          <td class="small">${U.fmtDate(t.ngayCapNhat)}</td><td class="num">${t.luotXem}</td>
          <td><button class="star ${t.yeuThich ? 'on' : ''}" data-star="${t.id}">★</button></td></tr>`).join('')}</tbody></table></div></div>`;
    }
    box.querySelectorAll('[data-open]').forEach(el => el.addEventListener('click', e => { if (!e.target.closest('[data-star]')) openPreview(el.dataset.open); }));
    box.querySelectorAll('[data-star]').forEach(b => b.onclick = async e => { e.stopPropagation(); const on = await API.toggleYeuThich(b.dataset.star); U.toast(on ? 'Đã thêm vào Yêu thích' : 'Đã bỏ khỏi Yêu thích'); refresh(); });
    document.getElementById('clearF')?.addEventListener('click', e => { e.preventDefault(); Object.assign(st, { loai: '', nghiepVu: '', dinhDang: '', chiYeuThich: false, ganDay: false }); refresh(); });
  }
  const TEN_TRUONG = { ma: 'mã', ten: 'tên', tuKhoa: 'từ khóa', mucDich: 'mục đích', nghiepVu: 'nghiệp vụ', chungTu: 'chứng từ', loai: 'loại', moTa: 'mô tả' };
  const fileIcon = (dd, sm) => `<div class="file-ico f-${['PDF', 'DOCX', 'DOC', 'XLSX', 'XLS', 'CSV', 'PNG', 'JPG', 'JPEG'].includes(dd) ? dd : 'OTHER'}" ${sm ? 'style="width:30px;height:36px;font-size:9px"' : ''}>${U.esc(dd || '?')}</div>`;
  function refresh() { renderFilters(); renderResults(); }

  // ---------- Xem trước ----------
  async function openPreview(id) {
    let t; try { t = await API.getTaiLieu(id); } catch (e) { U.toast(e.message, 'err'); return; }
    history.replaceState(null, '', '?id=' + encodeURIComponent(id));
    const m = U.modal({ title: `${ICON_LOAI[t.loai] || '📄'} ${U.esc(t.ten)}`, cancelText: 'Đóng', body: `
      <div class="preview-layout">
        <div style="min-width:0">${t.nguon === 'Tải lên' ? uploadedView(t) : `<div class="paper">${renderPaper(t)}</div>`}</div>
        <div>
          <div class="flex wrap" style="margin-bottom:12px">
            <button class="btn btn-primary btn-sm" id="pvDown">⬇ Tải về</button>
            ${t.nguon === 'Tải lên' ? '' : '<button class="btn btn-sm" id="pvPrint">🖨 In</button>'}
            <button class="btn btn-sm" id="pvStar">${t.yeuThich ? '★ Bỏ yêu thích' : '☆ Yêu thích'}</button>
            ${t.nguon === 'Tải lên' ? '<button class="btn btn-sm btn-danger" id="pvDel">Xóa</button>' : ''}
          </div>
          <dl class="info-list" style="grid-template-columns:95px 1fr">
            <dt>Mã</dt><dd>${t.ma}</dd><dt>Loại</dt><dd>${t.loai}</dd><dt>Nghiệp vụ</dt><dd>${t.nghiepVu.join(', ')}</dd>
            <dt>Mục đích</dt><dd style="font-weight:400">${U.esc(t.mucDich || '—')}</dd>
            <dt>Định dạng</dt><dd>${t.dinhDang}${t.soTrang ? ' · ' + t.soTrang + ' trang' : ''}${t.kichThuoc ? ' · ' + U.fmtSize(t.kichThuoc) : ''}</dd>
            <dt>Phiên bản</dt><dd>${t.phienBan}</dd><dt>Hiệu lực</dt><dd>${U.fmtDate(t.ngayHieuLuc)}</dd><dt>Cập nhật</dt><dd>${U.fmtDate(t.ngayCapNhat)}</dd>
            <dt>Lượt xem</dt><dd>${t.luotXem}</dd><dt>Nguồn</dt><dd>${t.nguon}${t.nguoiTaiLen ? ' · ' + U.esc(t.nguoiTaiLen) : ''}</dd>
          </dl>
          ${t.chungTu?.length ? `<div class="small" style="margin-top:12px"><b>Dùng để lập chứng từ:</b><br>${t.chungTu.map(c => `<span class="tag">${U.esc(c)}</span>`).join(' ')}</div>` : ''}
          ${t.tuKhoa ? `<div class="small" style="margin-top:12px"><b>Từ khóa:</b><div class="flex wrap" style="gap:4px;margin-top:4px">${t.tuKhoa.split(',').map(k => `<a href="#" class="tag" data-kw="${U.esc(k.trim())}">${U.esc(k.trim())}</a>`).join('')}</div></div>` : ''}
          ${t.lienQuan.length ? `<div style="margin-top:14px"><b class="small">Tài liệu liên quan</b>${t.lienQuan.map(x => `<a href="#" class="list-item" data-rel="${x.id}" style="padding:8px 0;color:inherit;text-decoration:none"><span class="li-main small"><b>${U.esc(x.ten)}</b><br><span class="muted">${x.loai}</span></span></a>`).join('')}</div>` : ''}
        </div>
      </div>` });
    m.style.width = 'min(1080px, calc(100vw - 32px))';
    const closeAll = () => { history.replaceState(null, '', location.pathname); };
    m.querySelectorAll('[data-close]').forEach(b => b.addEventListener('click', closeAll));
    document.getElementById('dynOverlay').addEventListener('click', closeAll);
    m.querySelector('#pvDown').onclick = () => download(t);
    m.querySelector('#pvPrint')?.addEventListener('click', () => printDoc(t));
    m.querySelector('#pvStar').onclick = async () => { await API.toggleYeuThich(t.id); refresh(); openPreview(t.id); };
    m.querySelector('#pvDel')?.addEventListener('click', async () => { if (!confirm('Xóa tài liệu này khỏi kho?')) return; await API.deleteTaiLieu(t.id); U.closeModal(); closeAll(); U.toast('Đã xóa tài liệu'); refresh(); });
    m.querySelectorAll('[data-rel]').forEach(a => a.onclick = e => { e.preventDefault(); openPreview(a.dataset.rel); });
    m.querySelectorAll('[data-kw]').forEach(a => a.onclick = e => { e.preventDefault(); U.closeModal(); closeAll(); $q.value = a.dataset.kw; refresh(); });
    renderResults();   // cập nhật lượt xem
  }

  // Hiển thị nội dung tài liệu dạng trang giấy
  function renderPaper(t, word) {
    const nd = t.noiDung || {};
    const head = word
      ? `<table style="width:100%;border:0"><tr><td style="border:0;text-align:center;width:50%"><b>NGÂN HÀNG TMCP (MẪU MINH HỌA)</b><br>Chi nhánh / PGD: ……………</td><td style="border:0;text-align:center"><b>CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM</b><br><u>Độc lập – Tự do – Hạnh phúc</u></td></tr></table>`
      : `<div class="p-head"><div><b>NGÂN HÀNG TMCP (MẪU MINH HỌA)</b>Chi nhánh / PGD: ……………</div><div><b>CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM</b><u>Độc lập – Tự do – Hạnh phúc</u></div></div>`;
    const dot = l => word ? `<p>${U.esc(l)}: ………………………………………………………………</p>` : `<div class="dots"><span>${U.esc(l)}:</span><span></span></div>`;
    let body = '';
    if (nd.kieu === 'form') {
      body = nd.phan.map(p => `<h3>${p.tieuDe}</h3>${p.truong.map(dot).join('')}`).join('') + `<p style="margin-top:14px"><i>${U.esc(nd.camKet)}</i></p>` +
        (word ? `<table style="width:100%;margin-top:24px"><tr><td style="border:0;text-align:center"><b>CÁN BỘ NGÂN HÀNG</b><br><i>(Ký, ghi rõ họ tên)</i></td><td style="border:0;text-align:center"><i>……, ngày … tháng … năm ……</i><br><b>KHÁCH HÀNG</b><br><i>(Ký, ghi rõ họ tên)</i></td></tr></table>`
              : `<div class="sign"><div><b>CÁN BỘ NGÂN HÀNG</b><br><i>(Ký, ghi rõ họ tên)</i></div><div><i>……, ngày … tháng … năm ……</i><br><b>KHÁCH HÀNG</b><br><i>(Ký, ghi rõ họ tên)</i></div></div>`);
    } else if (nd.kieu === 'steps') {
      body = `<p><b>Mục đích:</b> ${U.esc(t.mucDich)}</p><p>${U.esc(t.moTa)}</p><h3>${t.loai === 'Chứng từ mẫu' ? 'Tiêu chí / điểm cần kiểm tra' : 'Các bước thực hiện'}</h3><ol>${nd.buoc.map(b => `<li>${U.esc(b)}</li>`).join('')}</ol>`;
    } else if (nd.kieu === 'table') {
      body = `<p><b>Mục đích:</b> ${U.esc(t.mucDich)}</p><table><thead><tr>${nd.cot.map(c => `<th>${U.esc(c)}</th>`).join('')}</tr></thead><tbody>${nd.dong.map(r => `<tr>${r.map(c => `<td>${U.esc(c)}</td>`).join('')}</tr>`).join('')}</tbody></table>${nd.ghiChu ? `<p><i>Ghi chú: ${U.esc(nd.ghiChu)}</i></p>` : ''}<p><i>Ngày hiệu lực: ${U.fmtDate(t.ngayHieuLuc)}</i></p>`;
    } else if (nd.kieu === 'text') {
      body = `<p><b>Mục đích:</b> ${U.esc(t.mucDich)}</p><p>${U.esc(t.moTa)}</p>${nd.doan.map(p => `<p>${U.esc(p)}</p>`).join('')}`;
    }
    return `${t.loai === 'Biểu mẫu' ? head : ''}<h2>${U.esc(t.ten)}</h2><div class="p-sub">Mã: ${t.ma} · Phiên bản ${t.phienBan} · Hiệu lực từ ${U.fmtDate(t.ngayHieuLuc)}</div>${body}
      <div class="watermark">Tài liệu minh họa phục vụ khóa luận – không phải biểu mẫu / quy định chính thức của ngân hàng.</div>`;
  }

  function uploadedView(t) {
    if (t.mime?.startsWith('image/')) return `<img src="${API.fileUrl(t.id)}?inline=1" alt="${U.esc(t.ten)}" style="max-width:100%;border:1px solid var(--line);border-radius:8px">`;
    if (t.mime === 'application/pdf') { const url = API.fileUrl(t.id) + '?inline=1'; return `<iframe src="${url}" style="width:100%;height:70vh;border:1px solid var(--line);border-radius:8px"></iframe>`; }
    return `<div class="card empty">${fileIcon(t.dinhDang)}<p><b>${U.esc(t.fileName)}</b></p>Định dạng ${t.dinhDang} không xem trước được trên trình duyệt.<br>Bấm <b>Tải về</b> để mở bằng ứng dụng tương ứng.${t.moTa ? `<p class="small">${U.esc(t.moTa)}</p>` : ''}</div>`;
  }
  function dataUrlToBlob(du) { const [h, b] = du.split(','); const mime = h.match(/:(.*?);/)[1]; const bin = atob(b); const arr = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) arr[i] = bin.charCodeAt(i); return new Blob([arr], { type: mime }); }

  // ---------- Tải về / In ----------
  function saveBlob(blob, name) { const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name; document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 500); }
  function download(t) {
    const safe = `${t.ma} - ${t.ten}`.replace(/[\\/:*?"<>|]/g, '');
    if (t.nguon === 'Tải lên') { location.href = API.fileUrl(t.id); return; }
    if (t.noiDung?.kieu === 'table') {   // Biểu phí -> CSV mở bằng Excel
      const csv = [t.noiDung.cot, ...t.noiDung.dong].map(r => r.map(c => `"${String(c).replace(/"/g, '""')}"`).join(',')).join('\r\n');
      saveBlob(new Blob(['﻿' + csv], { type: 'text/csv;charset=utf-8' }), safe + '.csv'); U.toast('Đã tải về file CSV (mở bằng Excel)'); return;
    }
    const html = `<html xmlns:o="urn:schemas-microsoft-com:office:office" xmlns:w="urn:schemas-microsoft-com:office:word"><head><meta charset="utf-8"><title>${U.esc(t.ten)}</title>
      <style>body{font-family:'Times New Roman';font-size:13pt;line-height:1.5} h2{text-align:center;text-transform:uppercase;font-size:15pt} h3{font-size:13pt} .p-sub{text-align:center;font-style:italic;font-size:11pt} table{border-collapse:collapse;width:100%} th,td{border:1px solid #555;padding:4px 6px} .watermark{color:#b91c1c;font-size:10pt;font-style:italic;text-align:center;margin-top:16pt}</style></head>
      <body>${renderPaper(t, true)}</body></html>`;
    saveBlob(new Blob(['﻿' + html], { type: 'application/msword' }), safe + '.doc'); U.toast('Đã tải về file Word (.doc)');
  }
  function printDoc(t) {
    const area = document.createElement('div'); area.id = 'printArea'; area.style.display = 'none';
    area.innerHTML = `<div class="paper">${renderPaper(t)}</div>`; document.body.appendChild(area);
    document.body.classList.add('printing');
    const done = () => { document.body.classList.remove('printing'); area.remove(); window.removeEventListener('afterprint', done); };
    window.addEventListener('afterprint', done); window.print(); setTimeout(done, 1000);
  }

  // ---------- Tải tài liệu lên ----------
  function openUpload() {
    const m = U.modal({ title: 'Tải tài liệu lên kho', okText: 'Tải lên', body: `
      ${U.field('Tên tài liệu', 'ten', { required: true, placeholder: 'vd: Mẫu giấy ủy quyền nhận tiền' })}
      <div class="form-row">${U.field('Loại tài liệu', 'loai', { required: true, options: [['', '— Chọn loại —'], ...LOAI_TAI_LIEU] })}
        <div class="field"><label>Tệp <span class="req">*</span></label><input class="input" type="file" name="file" accept=".pdf,.doc,.docx,.xls,.xlsx,.csv,.png,.jpg,.jpeg,.txt"><div class="err" data-err="file"></div><div class="small muted">Tối đa 3 MB (lưu trên máy chủ, thư mục media/tai-lieu)</div></div></div>
      <div class="field"><label>Nghiệp vụ áp dụng <span class="req">*</span></label><div class="flex wrap">${NHOM_NGHIEP_VU_TL.map(n => `<label class="chip"><input type="checkbox" value="${n}" data-nvcb> ${n}</label>`).join('')}</div><div class="err" data-err="nghiepVu"></div></div>
      ${U.field('Mục đích sử dụng', 'mucDich', { placeholder: 'Dùng khi nào, cho nghiệp vụ gì' })}
      ${U.field('Mô tả', 'moTa', { type: 'textarea', rows: 2 })}
      ${U.field('Từ khóa tìm kiếm (cách nhau bởi dấu phẩy)', 'tuKhoa', { placeholder: 'vd: ủy quyền, nhận tiền thay' })}`,
      onOk: async m => {
        const f = U.formData(m); const file = m.querySelector('[name=file]').files[0];
        const nv = [...m.querySelectorAll('[data-nvcb]:checked')].map(c => c.value);
        if (file && file.size > 3 * 1024 * 1024) { U.showErrors(m, { file: 'Tệp vượt quá 3 MB' }); return false; }
        const fileData = file ? await new Promise(res => { const r = new FileReader(); r.onload = () => res(r.result); r.readAsDataURL(file); }) : null;
        try {
          const t = await API.addTaiLieu({ ten: f.ten, loai: f.loai, nghiepVu: nv, mucDich: f.mucDich, moTa: f.moTa, tuKhoa: f.tuKhoa, fileName: file?.name, mime: file?.type, kichThuoc: file?.size, fileData });
          U.toast('Đã thêm "' + t.ten + '" vào kho'); refresh(); return true;
        } catch (e) { U.showErrors(m, e.errors); U.toast(e.message, 'err'); return false; }
      } });
    // tự điền tên tài liệu theo tên tệp
    m.querySelector('[name=file]').addEventListener('change', e => { const n = m.querySelector('[name=ten]'); if (!n.value && e.target.files[0]) n.value = e.target.files[0].name.replace(/\.[^.]+$/, ''); });
  }

  // ---------- Sự kiện ----------
  let timer; $q.addEventListener('input', () => { clearTimeout(timer); timer = setTimeout(renderResults, 150); });
  $q.addEventListener('keydown', e => { if (e.key === 'Escape') { $q.value = ''; renderResults(); } });
  document.querySelectorAll('[data-goiy]').forEach(b => b.onclick = () => { $q.value = b.dataset.goiy; renderResults(); });
  document.getElementById('sapXep').onchange = e => { st.sapXep = e.target.value; renderResults(); };
  document.querySelectorAll('[data-view]').forEach(b => b.onclick = () => { st.view = b.dataset.view; try { localStorage.setItem('khcn_tl_view', st.view); } catch (e) { } renderResults(); });
  document.getElementById('uploadBtn').onclick = openUpload;
  document.addEventListener('keydown', e => { if (e.key === '/' && document.activeElement.tagName !== 'INPUT' && document.activeElement.tagName !== 'TEXTAREA') { e.preventDefault(); $q.focus(); } });

  refresh();
  if (U.qs('id')) openPreview(U.qs('id'));
})();
