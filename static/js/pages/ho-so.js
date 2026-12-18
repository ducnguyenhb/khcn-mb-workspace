/* ===== QUẢN LÝ HỒ SƠ / CHỨNG TỪ ===== */
(async function () {
  if (!Layout.init('ho-so')) return;
  const page = document.getElementById('page');
  let filterTT = U.qs('tt') || '';
  let chiDangXuLy = true;

  page.innerHTML = `
    <div class="grid g-3 mb" id="stats"></div>
    <div class="card">
      <div class="card-body" style="padding-bottom:0"><div class="toolbar">
        <input class="input search" id="q" placeholder="Tìm tên chứng từ, khách hàng, mã nghiệp vụ…">
        <select class="input" id="tt"><option value="">Tất cả trạng thái chứng từ</option><option>Chưa nhận</option><option>Cần bổ sung</option><option>Đã nhận</option></select>
        <label class="flex small"><input type="checkbox" id="open" checked> Chỉ nghiệp vụ đang xử lý</label>
        <span class="muted small" id="count" style="margin-left:auto"></span>
      </div></div>
      <div class="table-wrap"><table class="tbl">
        <thead><tr><th>Chứng từ</th><th>Nghiệp vụ</th><th>Khách hàng</th><th>Hạn xử lý NV</th><th>Ghi chú</th><th style="width:150px">Trạng thái</th></tr></thead>
        <tbody id="rows"></tbody>
      </table></div>
    </div>`;
  const q = document.getElementById('q'), tt = document.getElementById('tt'), open = document.getElementById('open');
  tt.value = filterTT;

  async function render() {
    const all = (await API.getHoSoList({})).filter(h => !chiDangXuLy || !['Hoàn tất', 'Từ chối'].includes(h.trangThaiNV));
    const c = s => all.filter(h => h.trangThai === s).length;
    document.getElementById('stats').innerHTML = [['Chưa nhận', 'bg-gray', 'file'], ['Cần bổ sung', 'bg-orange', 'alert'], ['Đã nhận', 'bg-green', 'check']].map(([s, cls, ic]) =>
      `<div class="card stat clickable" style="cursor:pointer" data-st="${s}"><div class="icon ${cls}">${U.ico(ic)}</div><div><div class="val">${c(s)}</div><div class="lbl">Chứng từ ${s.toLowerCase()}</div></div></div>`).join('');
    document.querySelectorAll('[data-st]').forEach(el => el.onclick = () => { tt.value = el.dataset.st; render(); });

    let list = await API.getHoSoList({ q: q.value, trangThai: tt.value });
    if (chiDangXuLy) list = list.filter(h => !['Hoàn tất', 'Từ chối'].includes(h.trangThaiNV));
    const order = { 'Cần bổ sung': 0, 'Chưa nhận': 1, 'Đã nhận': 2 };
    list.sort((a, b) => order[a.trangThai] - order[b.trangThai] || a.hanXuLy.localeCompare(b.hanXuLy));
    document.getElementById('count').textContent = `${list.length} chứng từ`;
    document.getElementById('rows').innerHTML = list.map(h => `
      <tr>
        <td><b>${U.esc(h.tenTaiLieu)}</b><div class="small muted">${h.maHS} · ${h.loai}</div></td>
        <td><a href="/nghiep-vu/?id=${h.maNV}">${h.maNV}</a><div class="small muted">${h.loaiNV} · ${h.trangThaiNV}</div></td>
        <td><a href="/khach-hang-360/?id=${h.maKH}">${U.esc(h.tenKH)}</a></td>
        <td>${U.deadlineHtml(h.hanXuLy, ['Hoàn tất', 'Từ chối'].includes(h.trangThaiNV))}</td>
        <td class="small">${U.esc(h.ghiChu || '')}${h.ngayNhan ? `<div class="muted">Nhận ${U.fmtDate(h.ngayNhan)}</div>` : ''}</td>
        <td><select class="input" style="padding:5px 8px" data-hs="${h.maHS}" ${['Hoàn tất', 'Từ chối'].includes(h.trangThaiNV) ? 'disabled' : ''}>${['Đã nhận', 'Chưa nhận', 'Cần bổ sung'].map(s => `<option ${s === h.trangThai ? 'selected' : ''}>${s}</option>`).join('')}</select></td>
      </tr>`).join('') || '<tr><td colspan="6" class="empty">Không có chứng từ phù hợp</td></tr>';
    document.querySelectorAll('[data-hs]').forEach(s => s.onchange = async () => {
      if (s.value === 'Cần bổ sung') {
        U.modal({ title: 'Yêu cầu bổ sung chứng từ', okText: 'Xác nhận',
          body: U.field('Lý do cần bổ sung', 'lyDo', { type: 'textarea', required: true, placeholder: 'vd: Bản sao không rõ, giấy tờ hết hiệu lực…' }),
          onOk: async m => {
            const lyDo = m.querySelector('[name=lyDo]').value.trim();
            if (!lyDo) { U.showErrors(m, { lyDo: 'Nhập lý do' }); return false; }
            await API.updateHoSo(s.dataset.hs, 'Cần bổ sung', lyDo); U.toast('Đã yêu cầu bổ sung chứng từ'); render(); return true;
          } });
        document.querySelectorAll('#dynModal [data-close], #dynOverlay').forEach(b => b.addEventListener('click', render));
        return;
      }
      await API.updateHoSo(s.dataset.hs, s.value, ''); U.toast('Đã cập nhật trạng thái chứng từ'); render();
    });
  }
  let t; q.addEventListener('input', () => { clearTimeout(t); t = setTimeout(render, 150); });
  tt.addEventListener('change', render);
  open.addEventListener('change', () => { chiDangXuLy = open.checked; render(); });
  render();
})();
