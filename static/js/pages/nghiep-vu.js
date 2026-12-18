/* ===== QUẢN LÝ NGHIỆP VỤ & TRẠNG THÁI ===== */
(async function () {
  if (!Layout.init('nghiep-vu')) return;
  const page = document.getElementById('page');
  const dm = await API.getDanhMuc();
  let view = 'kanban';
  document.getElementById('pageActions').innerHTML = `
    <div class="flex" style="gap:0"><button class="btn btn-sm" data-view="kanban">Kanban</button><button class="btn btn-sm" data-view="table">Danh sách</button></div>
    <button class="btn btn-primary" id="addNV">${U.ico('plus')} Tạo nghiệp vụ</button>`;

  page.innerHTML = `
    <div class="toolbar">
      <input class="input search" id="q" placeholder="Tìm mã nghiệp vụ, khách hàng, nội dung…">
      <select class="input" id="loai"><option value="">Tất cả loại nghiệp vụ</option>${Object.keys(dm.LOAI_NV).map(l => `<option>${l}</option>`).join('')}</select>
      <select class="input" id="tt"><option value="">Tất cả trạng thái</option>${dm.TRANG_THAI_NV.map(l => `<option>${l}</option>`).join('')}</select>
      <span class="muted small" id="count" style="margin-left:auto"></span>
    </div>
    <div id="board"></div>`;
  const f = { q: document.getElementById('q'), loai: document.getElementById('loai'), tt: document.getElementById('tt') };

  async function render() {
    const list = await API.getNghiepVuList({ q: f.q.value, loai: f.loai.value, trangThai: f.tt.value });
    document.getElementById('count').textContent = `${list.length} nghiệp vụ`;
    document.querySelectorAll('[data-view]').forEach(b => b.classList.toggle('btn-primary', b.dataset.view === view));
    const board = document.getElementById('board');
    const borderColor = n => U.daysFromToday(n.hanXuLy) < 0 && !['Hoàn tất', 'Từ chối'].includes(n.trangThai) ? 'var(--red)' : n.uuTien === 'Cao' ? 'var(--orange)' : 'transparent';

    if (view === 'kanban') {
      const cols = ['Tiếp nhận', 'Đang xử lý', 'Chờ bổ sung', 'Chờ phê duyệt', 'Hoàn tất'];
      board.innerHTML = `<div class="kanban">${cols.map(c => {
        const items = list.filter(n => n.trangThai === c);
        return `<div class="k-col"><div class="k-col-head"><span>${U.pill(c)}</span><span class="muted">${items.length}</span></div>
          ${items.map(n => `<div class="k-card" data-id="${n.maNV}" style="border-left-color:${borderColor(n)}">
            <div class="k-type">${n.maNV} · ${n.loaiNV}</div>
            <div class="k-name">${U.esc(n.tenKH)}</div>
            <div class="small muted" style="margin-bottom:8px">${U.esc(n.noiDung)}</div>
            <div class="progress" style="margin-bottom:8px" title="Chứng từ ${n.hoSo.daNhan}/${n.hoSo.tong}"><span style="width:${n.hoSo.daNhan / n.hoSo.tong * 100}%;background:${n.hoSo.du ? 'var(--green)' : 'var(--orange)'}"></span></div>
            <div class="k-foot"><span>📎 ${n.hoSo.daNhan}/${n.hoSo.tong}</span><span class="${['Hoàn tất'].includes(c) ? 'muted' : U.daysFromToday(n.hanXuLy) < 0 ? 'text-red bold' : U.daysFromToday(n.hanXuLy) <= 1 ? 'text-orange' : 'muted'}">${c === 'Hoàn tất' ? U.fmtDate(n.ngayCapNhat) : U.relDays(n.hanXuLy)}</span></div>
          </div>`).join('') || '<div class="small muted" style="padding:6px">Trống</div>'}</div>`;
      }).join('')}</div>
      ${list.some(n => n.trangThai === 'Từ chối') && !f.tt.value ? `<p class="small muted">${list.filter(n => n.trangThai === 'Từ chối').length} nghiệp vụ bị từ chối – xem ở chế độ Danh sách.</p>` : ''}`;
    } else {
      board.innerHTML = `<div class="card"><div class="table-wrap"><table class="tbl">
        <thead><tr><th>Mã</th><th>Loại nghiệp vụ</th><th>Khách hàng</th><th>Ưu tiên</th><th>Tiếp nhận</th><th>Trạng thái</th><th>Chứng từ</th><th>Hạn xử lý</th></tr></thead>
        <tbody>${list.map(n => `<tr class="clickable" data-id="${n.maNV}"><td>${n.maNV}</td><td><b>${n.loaiNV}</b><div class="small muted">${U.esc(n.noiDung)}</div></td><td>${U.esc(n.tenKH)}</td><td>${U.pill(n.uuTien)}</td><td>${U.fmtDate(n.ngayTiepNhan)}</td><td>${U.pill(n.trangThai)}</td><td>${n.hoSo.daNhan}/${n.hoSo.tong}</td><td>${U.deadlineHtml(n.hanXuLy, ['Hoàn tất', 'Từ chối'].includes(n.trangThai))}</td></tr>`).join('') || '<tr><td colspan="8" class="empty">Không có nghiệp vụ</td></tr>'}</tbody>
      </table></div></div>`;
    }
    board.querySelectorAll('[data-id]').forEach(el => el.addEventListener('click', () => openDetail(el.dataset.id)));
  }

  // ---------- Chi tiết nghiệp vụ (drawer) ----------
  async function openDetail(maNV) {
    const nv = await API.getNghiepVu(maNV);
    history.replaceState(null, '', '?id=' + maNV);
    const flow = nv.cauHinh.canPheDuyet ? ['Tiếp nhận', 'Đang xử lý', 'Chờ bổ sung', 'Chờ phê duyệt', 'Hoàn tất'] : ['Tiếp nhận', 'Đang xử lý', 'Chờ bổ sung', 'Hoàn tất'];
    const curIdx = flow.indexOf(nv.trangThai);
    const finished = ['Hoàn tất', 'Từ chối'].includes(nv.trangThai);
    const mau = await API.mauChoChungTu();
    const html = `
      <div class="flex between" style="margin-bottom:6px"><div><div class="small muted">${nv.maNV} · tiếp nhận ${U.fmtDateTime(nv.ngayTiepNhan)}</div><h3 style="font-size:18px">${nv.loaiNV}</h3></div>${U.pill(nv.trangThai)}</div>
      ${nv.trangThai === 'Từ chối' ? '' : `<div class="stepper">${flow.map((s, i) => `<div class="step ${i < curIdx || nv.trangThai === 'Hoàn tất' ? 'done' : i === curIdx ? 'current' : ''}">${s}</div>`).join('')}</div>`}
      <dl class="info-list" style="margin-bottom:16px">
        <dt>Khách hàng</dt><dd><a href="/khach-hang-360/?id=${nv.kh.maKH}">${U.esc(nv.kh.hoTen)}</a> · ${nv.kh.soDienThoai}</dd>
        <dt>Nội dung</dt><dd>${U.esc(nv.noiDung || '—')}</dd>
        ${nv.giaTri ? `<dt>Giá trị</dt><dd>${nv.loaiNV === 'Chuyển tiền quốc tế' ? nv.giaTri.toLocaleString('en-US') + ' (ngoại tệ)' : U.fmtMoney(nv.giaTri)}</dd>` : ''}
        <dt>Ưu tiên</dt><dd>${U.pill(nv.uuTien)}</dd>
        <dt>Hạn xử lý</dt><dd>${U.deadlineHtml(nv.hanXuLy, finished)}</dd>
      </dl>

      ${finished ? '' : `<div class="card" style="margin-bottom:16px"><div class="card-body">
        <b>Chuyển trạng thái</b>
        <textarea class="input mt" id="stNote" rows="2" placeholder="Ghi chú / lý do (bắt buộc khi chuyển Chờ bổ sung hoặc Từ chối)"></textarea>
        <div class="flex wrap mt">${nv.chuyenTiep.map(t => `<button class="btn btn-sm ${t === 'Từ chối' ? 'btn-danger' : t === 'Hoàn tất' ? 'btn-primary' : ''}" data-to="${t}">→ ${t}</button>`).join('')}</div>
        ${!nv.hoSo.du ? `<div class="small text-orange mt">⚠ Hồ sơ chưa đầy đủ (${nv.hoSo.daNhan}/${nv.hoSo.tong}) – chưa thể chuyển sang Chờ phê duyệt / Hoàn tất.</div>` : ''}
      </div></div>`}

      <div class="flex between"><b>Hồ sơ / chứng từ (${nv.hoSo.daNhan}/${nv.hoSo.tong})</b></div>
      <div class="progress" style="margin:8px 0 10px"><span style="width:${nv.hoSo.daNhan / nv.hoSo.tong * 100}%;background:${nv.hoSo.du ? 'var(--green)' : 'var(--orange)'}"></span></div>
      <div class="card" style="margin-bottom:16px">${nv.hoSoList.map(h => `
        <div class="list-item" style="padding:10px 14px"><div class="li-main"><div class="li-title">${U.esc(h.tenTaiLieu)}</div><div class="li-sub">${h.loai}${h.ngayNhan ? ' · nhận ' + U.fmtDate(h.ngayNhan) : ''}${h.ghiChu ? ' · ' + U.esc(h.ghiChu) : ''}</div>${(mau[h.tenTaiLieu] || []).map(x => `<a class="small" href="/tai-lieu/?id=${encodeURIComponent(x.id)}" title="${U.esc(x.ten)}">📄 ${x.loai === 'Biểu mẫu' ? 'Biểu mẫu' : 'Xem mẫu'}: ${U.esc(x.ten)}</a>`).join('<br>')}</div>
          <select class="input" style="width:130px;padding:5px 8px" data-hs="${h.maHS}" ${finished ? 'disabled' : ''}>${['Đã nhận', 'Chưa nhận', 'Cần bổ sung'].map(s => `<option ${s === h.trangThai ? 'selected' : ''}>${s}</option>`).join('')}</select></div>`).join('')}</div>

      <div class="flex between" style="margin-bottom:8px"><b>Công việc liên quan</b><button class="btn btn-sm" id="nvTask">${U.ico('plus')} Thêm</button></div>
      ${nv.congViec.length ? nv.congViec.map(c => `<div class="small" style="margin-bottom:6px">${c.trangThai === 'Hoàn thành' ? '✅' : '⬜'} ${U.esc(c.tieuDe)} <span class="muted">· hạn ${U.fmtDate(c.deadline)}</span></div>`).join('') : '<div class="small muted">Chưa có</div>'}

      <div style="margin:18px 0 10px"><b>Lịch sử xử lý</b></div>
      <div class="timeline">${nv.lichSu.slice().reverse().map(l => `<div class="tl-item">
        <div>${l.loai === 'hoso' ? '📎 ' + U.esc(l.ghiChu) : (l.tuTrangThai ? `${U.pill(l.tuTrangThai)} → ` : '') + (l.denTrangThai ? U.pill(l.denTrangThai) : '')}</div>
        <div class="small">${U.fmtDateTime(l.thoiGian)} · ${l.nguoiThucHien}${l.ghiChu && l.loai !== 'hoso' ? ' · ' + U.esc(l.ghiChu) : ''}</div></div>`).join('')}</div>`;
    const dr = U.drawer('Chi tiết nghiệp vụ', html);

    dr.querySelectorAll('[data-to]').forEach(b => b.onclick = async () => {
      try {
        const r = await API.changeStatus(maNV, b.dataset.to, dr.querySelector('#stNote').value.trim());
        U.toast(`Đã chuyển sang "${b.dataset.to}"` + (r.kpi ? ` · +${r.kpi.diem} điểm KPI (${r.kpi.nhom})` : ''));
        Layout.refreshBadges('nghiep-vu'); render(); openDetail(maNV);
      } catch (e) { U.toast(e.message, 'err'); }
    });
    dr.querySelectorAll('[data-hs]').forEach(s => s.onchange = async () => {
      await API.updateHoSo(s.dataset.hs, s.value); U.toast('Đã cập nhật chứng từ'); render(); openDetail(maNV);
    });
    dr.querySelector('#nvTask').onclick = () => openTaskForm(null, () => { U.toast('Đã thêm công việc'); Layout.refreshBadges('nghiep-vu'); openDetail(maNV); }, { maNV, maKH: nv.maKH });
  }

  let t; f.q.addEventListener('input', () => { clearTimeout(t); t = setTimeout(render, 150); });
  f.loai.addEventListener('change', render); f.tt.addEventListener('change', render);
  document.querySelectorAll('[data-view]').forEach(b => b.onclick = () => { view = b.dataset.view; render(); });
  document.getElementById('addNV').onclick = () => openNghiepVuForm(nv => { U.toast('Đã tạo nghiệp vụ ' + nv.maNV); render(); openDetail(nv.maNV); });

  await render();
  if (U.qs('id')) openDetail(U.qs('id'));
  if (U.qs('new')) document.getElementById('addNV').click();
})();
