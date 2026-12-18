/* ===== QUẢN LÝ KHÁCH HÀNG ===== */
(async function () {
  if (!Layout.init('khach-hang')) return;
  const page = document.getElementById('page');
  document.getElementById('pageActions').innerHTML = `<button class="btn btn-primary" id="addBtn">${U.ico('plus')} Thêm khách hàng</button>`;

  page.innerHTML = `
    <div class="card">
      <div class="card-body" style="padding-bottom:0">
        <div class="toolbar">
          <input class="input search" id="q" placeholder="Tìm theo tên, mã KH, SĐT, CCCD…">
          <select class="input" id="phanKhuc"><option value="">Tất cả phân khúc</option><option>Ưu tiên</option><option>Thông thường</option></select>
          <select class="input" id="loc"><option value="">Tất cả khách hàng</option><option value="canhbao">Có cảnh báo</option><option value="dangxuly">Có nghiệp vụ đang xử lý</option></select>
          <span class="muted small" id="count" style="margin-left:auto"></span>
        </div>
      </div>
      <div class="table-wrap"><table class="tbl">
        <thead><tr><th>Khách hàng</th><th>Liên hệ</th><th>Phân khúc</th><th class="num">Sản phẩm</th><th class="num">Tổng tiền gửi</th><th class="num">Dư nợ</th><th>Nghiệp vụ</th><th>Cảnh báo</th><th></th></tr></thead>
        <tbody id="rows"></tbody>
      </table></div>
    </div>`;

  const f = { q: document.getElementById('q'), phanKhuc: document.getElementById('phanKhuc'), loc: document.getElementById('loc') };
  const initLoc = U.qs('loc'); if (initLoc) f.loc.value = initLoc;

  async function render() {
    const list = await API.getCustomers({ q: f.q.value, phanKhuc: f.phanKhuc.value, loc: f.loc.value });
    document.getElementById('count').textContent = `${list.length} khách hàng`;
    document.getElementById('rows').innerHTML = list.length ? list.map(k => `
      <tr class="clickable" data-id="${k.maKH}">
        <td><div class="flex"><div class="avatar">${U.initials(k.hoTen)}</div><div><div class="bold">${U.esc(k.hoTen)}</div><div class="small muted">${k.maKH} · ${U.age(k.ngaySinh)} tuổi</div></div></div></td>
        <td><div>${k.soDienThoai}</div><div class="small muted">${U.esc(k.email || '')}</div></td>
        <td>${U.pill(k.phanKhuc)}</td>
        <td class="num">${k.soSanPham}</td>
        <td class="num">${k.tongTienGui ? U.fmtShort(k.tongTienGui) : '—'}</td>
        <td class="num">${k.duNo ? U.fmtShort(k.duNo) : '—'}</td>
        <td>${k.nvDangXuLy ? `<span class="tag">${k.nvDangXuLy} đang xử lý</span>` : '<span class="muted">—</span>'}</td>
        <td>${k.soCanhBao ? `<span class="pill bg-red">${k.soCanhBao}</span>` : '<span class="muted">—</span>'}</td>
        <td class="right"><a class="btn btn-sm" href="/khach-hang-360/?id=${k.maKH}">Xem 360°</a></td>
      </tr>`).join('') : `<tr><td colspan="9" class="empty">Không tìm thấy khách hàng phù hợp</td></tr>`;
    document.querySelectorAll('#rows tr[data-id]').forEach(tr => tr.addEventListener('click', e => { if (!e.target.closest('a')) location.href = '/khach-hang-360/?id=' + tr.dataset.id; }));
  }

  let t; f.q.addEventListener('input', () => { clearTimeout(t); t = setTimeout(render, 150); });
  f.phanKhuc.addEventListener('change', render); f.loc.addEventListener('change', render);
  document.getElementById('addBtn').onclick = () => openCustomerForm(null, kh => { U.toast('Đã thêm khách hàng ' + kh.hoTen); render(); });
  render();
})();

