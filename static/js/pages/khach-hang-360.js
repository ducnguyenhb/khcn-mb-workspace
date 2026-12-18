/* ===== HỒ SƠ KHÁCH HÀNG 360° ===== */
(async function () {
  if (!Layout.init('khach-hang')) return;
  const page = document.getElementById('page');
  const maKH = U.qs('id');
  let activeTab = 'sanpham';

  async function render() {
    let c;
    try { c = await API.getCustomer(maKH); } catch (e) { page.innerHTML = `<div class="card empty">${e.message}. <a href="/khach-hang/">Quay lại danh sách</a></div>`; return; }
    const { kh, taiKhoan, tienGui, khoanVay, the, dichVu, giaoDich, nghiepVu, congViec, ghiChu, canhBao } = c;
    document.getElementById('pageTitle').innerHTML = `<a href="/khach-hang/" class="muted" style="font-weight:400">Khách hàng</a> / ${U.esc(kh.hoTen)}`;
    document.getElementById('pageSub').textContent = 'Hồ sơ khách hàng 360° – toàn bộ thông tin, sản phẩm, nghiệp vụ và công việc liên quan';
    document.getElementById('pageActions').innerHTML = `
      <button class="btn" id="editKH">${U.ico('edit')} Sửa thông tin</button>
      <button class="btn" id="addTask">${U.ico('plus')} Công việc</button>
      <button class="btn btn-primary" id="addNV">${U.ico('plus')} Tạo nghiệp vụ</button>`;

    const soDu = taiKhoan.filter(t => t.tienTe === 'VND').reduce((s, t) => s + t.soDu, 0);
    const tongTG = tienGui.reduce((s, t) => s + t.soTien, 0);
    const duNo = khoanVay.reduce((s, v) => s + v.duNo, 0);
    const nvMo = nghiepVu.filter(n => !['Hoàn tất', 'Từ chối'].includes(n.trangThai));
    const cvMo = congViec.filter(x => x.trangThai !== 'Hoàn thành');

    page.innerHTML = `
    <div class="grid g-1-2">
      <div class="card">
        <div class="card-body">
          <div class="flex" style="gap:14px;margin-bottom:14px"><div class="avatar lg">${U.initials(kh.hoTen)}</div>
            <div><h2 style="font-size:18px">${U.esc(kh.hoTen)}</h2><div class="small muted">${kh.maKH} · khách hàng từ ${U.fmtDate(kh.ngayTao)}</div><div style="margin-top:6px">${U.pill(kh.phanKhuc)}</div></div></div>
          <dl class="info-list">
            <dt>Ngày sinh</dt><dd>${U.fmtDate(kh.ngaySinh)} (${U.age(kh.ngaySinh)} tuổi)</dd>
            <dt>Giới tính</dt><dd>${kh.gioiTinh || '—'}</dd>
            <dt>CCCD</dt><dd>${kh.cccd}</dd>
            <dt>Điện thoại</dt><dd><a href="tel:${kh.soDienThoai}">${kh.soDienThoai}</a></dd>
            <dt>Email</dt><dd>${U.esc(kh.email || '—')}</dd>
            <dt>Nghề nghiệp</dt><dd>${U.esc(kh.ngheNghiep || '—')}</dd>
            <dt>Địa chỉ</dt><dd>${U.esc(kh.diaChi || '—')}</dd>
          </dl>
        </div>
        ${canhBao.length ? `<div style="border-top:1px solid var(--line)"><div class="card-body" style="padding-bottom:6px"><b>Cảnh báo (${canhBao.length})</b></div>
          ${canhBao.map(a => `<div class="list-item" style="padding:8px 18px"><div class="li-icon ${a.mucDo === 'Cao' ? 'bg-red' : a.mucDo === 'Trung bình' ? 'bg-orange' : 'bg-blue'}">${U.ico(a.icon)}</div><div class="li-main"><div class="li-title small">${U.esc(a.tieuDe)}</div><div class="li-sub">${U.esc(a.moTa)}</div></div></div>`).join('')}</div>` : ''}
      </div>

      <div>
        <div class="ai-box" id="aiBox">
          <div class="flex between"><div class="ai-head">${U.ico('spark').replace('<svg', '<svg width="18"')} Tóm tắt khách hàng bằng AI</div>
            <button class="btn btn-sm" id="aiBtn">${U.ico('spark')} Tạo tóm tắt</button></div>
          <div id="aiOut" class="small muted">Nhấn "Tạo tóm tắt" để hệ thống tổng hợp nhanh tình trạng khách hàng, các điểm cần chú ý và gợi ý chăm sóc.</div>
        </div>

        <div class="grid g-4 mt">
          <div class="card stat"><div><div class="lbl">Số dư thanh toán</div><div class="val" style="font-size:18px">${U.fmtShort(soDu)}</div></div></div>
          <div class="card stat"><div><div class="lbl">Tiền gửi tiết kiệm</div><div class="val" style="font-size:18px">${U.fmtShort(tongTG)}</div><div class="sub">${tienGui.length} sổ</div></div></div>
          <div class="card stat"><div><div class="lbl">Dư nợ vay</div><div class="val" style="font-size:18px">${duNo ? U.fmtShort(duNo) : '0'}</div><div class="sub">${khoanVay.length} khoản</div></div></div>
          <div class="card stat"><div><div class="lbl">Thẻ / dịch vụ</div><div class="val" style="font-size:18px">${the.length} / ${dichVu.filter(d => d.trangThai === 'Đang sử dụng').length}</div></div></div>
        </div>

        <div class="card mt">
          <div class="tabs">
            <button class="tab" data-tab="sanpham">Sản phẩm</button>
            <button class="tab" data-tab="nghiepvu">Nghiệp vụ <span class="n">${nvMo.length}/${nghiepVu.length}</span></button>
            <button class="tab" data-tab="congviec">Công việc & ghi chú <span class="n">${cvMo.length}</span></button>
            <button class="tab" data-tab="giaodich">Giao dịch gần đây</button>
          </div>

          <div class="tab-panel" data-panel="sanpham">
            ${section('Tài khoản thanh toán', ['Số tài khoản', 'Loại', 'Số dư', 'Ngày mở', 'Trạng thái'], taiKhoan.map(t => [t.soTK, t.loai, `<b>${U.fmtMoney(t.soDu, t.tienTe)}</b>`, U.fmtDate(t.ngayMo), U.pill(t.trangThai)]))}
            ${section('Tiền gửi tiết kiệm', ['Mã sổ', 'Số tiền', 'Kỳ hạn / lãi suất', 'Ngày gửi', 'Đáo hạn', 'Hình thức đáo hạn'], tienGui.map(t => [t.maSo, `<b>${U.fmtMoney(t.soTien)}</b>`, `${t.kyHan} tháng · ${t.laiSuat}%/năm`, U.fmtDate(t.ngayGui), U.deadlineHtml(t.ngayDaoHan), `<span class="small">${t.hinhThucDaoHan}</span>`]))}
            ${section('Khoản vay', ['Mã KV', 'Loại', 'Số tiền vay', 'Dư nợ', 'Kỳ trả tới', 'Trạng thái'], khoanVay.map(v => [v.maKV, v.loai, U.fmtShort(v.soTienVay), `<b>${U.fmtShort(v.duNo)}</b>`, `${U.deadlineHtml(v.ngayTraKyToi)}<div class="small muted">${U.fmtMoney(v.soTienKyToi)}</div>`, U.pill(v.trangThai)]))}
            ${section('Thẻ', ['Số thẻ', 'Loại', 'Hạng', 'Hạn mức', 'Hết hạn', 'Trạng thái'], the.map(t => [t.soThe, t.loai, t.hang, t.hanMuc ? U.fmtShort(t.hanMuc) : '—', U.fmtDate(t.ngayHetHan), U.pill(t.trangThai)]))}
            ${section('Sản phẩm / dịch vụ', ['Dịch vụ', 'Ngày đăng ký', 'Trạng thái'], dichVu.map(d => [d.tenDV, U.fmtDate(d.ngayDangKy), U.pill(d.trangThai)]))}
          </div>

          <div class="tab-panel" data-panel="nghiepvu">
            <div class="table-wrap"><table class="tbl"><thead><tr><th>Mã</th><th>Loại nghiệp vụ</th><th>Tiếp nhận</th><th>Trạng thái</th><th>Chứng từ</th><th>Hạn xử lý</th></tr></thead><tbody>
              ${nghiepVu.map(n => `<tr class="clickable" onclick="location.href='/nghiep-vu/?id=${n.maNV}'"><td>${n.maNV}</td><td><b>${n.loaiNV}</b><div class="small muted">${U.esc(n.noiDung)}</div></td><td>${U.fmtDate(n.ngayTiepNhan)}</td><td>${U.pill(n.trangThai)}</td><td>${n.hoSo.daNhan}/${n.hoSo.tong}</td><td>${U.deadlineHtml(n.hanXuLy, ['Hoàn tất', 'Từ chối'].includes(n.trangThai))}</td></tr>`).join('') || '<tr><td colspan="6" class="empty">Chưa có nghiệp vụ</td></tr>'}
            </tbody></table></div>
          </div>

          <div class="tab-panel" data-panel="congviec">
            ${congViec.length ? congViec.map(x => `<div class="list-item ${x.trangThai === 'Hoàn thành' ? 'done' : ''}"><input type="checkbox" class="check" data-task="${x.maCongViec}" ${x.trangThai === 'Hoàn thành' ? 'checked' : ''}>
              <div class="li-main"><div class="li-title">${U.esc(x.tieuDe)}</div><div class="li-sub">${U.esc(x.ghiChu || '')}</div></div><div class="right">${U.pill(x.uuTien)}<div class="small" style="margin-top:4px">${U.deadlineHtml(x.deadline, x.trangThai === 'Hoàn thành')}</div></div></div>`).join('') : '<div class="empty">Chưa có công việc</div>'}
            <div class="card-body" style="border-top:1px solid var(--line)">
              <b>Ghi chú về khách hàng</b>
              <div class="flex mt"><input class="input" id="noteInp" placeholder="Thêm ghi chú (sở thích liên hệ, nhu cầu, lịch hẹn…)"><button class="btn btn-primary" id="noteAdd">Lưu</button></div>
              ${ghiChu.map(n => `<div class="note mt" style="min-height:0"><p>${U.esc(n.noiDung)}</p><div class="small muted">${U.fmtDateTime(n.ngayTao)}</div></div>`).join('')}
            </div>
          </div>

          <div class="tab-panel" data-panel="giaodich">
            <div class="table-wrap"><table class="tbl"><thead><tr><th>Thời gian</th><th>Tài khoản</th><th>Nội dung</th><th class="num">Số tiền</th></tr></thead><tbody>
              ${giaoDich.slice(0, 15).map(g => `<tr><td>${U.fmtDateTime(g.ngay)}</td><td>${g.soTK}</td><td>${U.esc(g.noiDung)}${Math.abs(g.soTien) >= 500e6 ? ' <span class="pill bg-orange">Biến động lớn</span>' : ''}</td><td class="num bold ${g.soTien < 0 ? 'text-red' : 'text-green'}">${g.soTien > 0 ? '+' : ''}${U.fmtMoney(g.soTien)}</td></tr>`).join('')}
            </tbody></table></div>
          </div>
        </div>
      </div>
    </div>`;

    U.initTabs(page);
    page.querySelector(`.tab[data-tab="${activeTab}"]`).click();
    page.querySelectorAll('.tab').forEach(t => t.addEventListener('click', () => activeTab = t.dataset.tab));

    document.getElementById('editKH').onclick = () => openCustomerForm(kh, () => { U.toast('Đã cập nhật thông tin'); render(); });
    document.getElementById('addNV').onclick = () => openNghiepVuForm(nv => { U.toast('Đã tạo nghiệp vụ ' + nv.maNV); activeTab = 'nghiepvu'; render(); }, { maKH });
    document.getElementById('addTask').onclick = () => openTaskForm(null, () => { U.toast('Đã thêm công việc'); activeTab = 'congviec'; Layout.refreshBadges('khach-hang'); render(); }, { maKH });
    document.getElementById('aiBtn').onclick = runAI;
    document.getElementById('noteAdd').onclick = async () => {
      const v = document.getElementById('noteInp').value.trim(); if (!v) return;
      await API.addNote(v, maKH); U.toast('Đã lưu ghi chú'); activeTab = 'congviec'; render();
    };
    page.querySelectorAll('[data-task]').forEach(cb => cb.addEventListener('change', async () => {
      await API.setTaskStatus(cb.dataset.task, cb.checked ? 'Hoàn thành' : 'Chưa làm'); Layout.refreshBadges('khach-hang'); render();
    }));
  }

  function section(title, heads, rows) {
    return `<div class="card-body" style="padding-bottom:4px"><b>${title}</b> <span class="muted small">(${rows.length})</span></div>
      ${rows.length ? `<div class="table-wrap"><table class="tbl"><thead><tr>${heads.map(h => `<th>${h}</th>`).join('')}</tr></thead><tbody>${rows.map(r => `<tr>${r.map(c => `<td>${c}</td>`).join('')}</tr>`).join('')}</tbody></table></div>` : '<div class="card-body muted small" style="padding-top:0">Chưa sử dụng</div>'}`;
  }

  async function runAI() {
    const out = document.getElementById('aiOut');
    out.innerHTML = '<span class="muted">Đang phân tích dữ liệu khách hàng…</span>';
    await new Promise(r => setTimeout(r, 450));
    const s = await AI.customerSummary(maKH);
    out.classList.remove('muted');
    out.innerHTML = `
      <p style="margin:0 0 8px">${s.tongQuan}</p>
      <div class="flex" style="margin-bottom:6px"><b>Mức độ cần quan tâm:</b> ${U.pill(s.mucDoQuanTam)}</div>
      ${s.canChuY.length ? `<b>Điểm cần chú ý</b><ul>${s.canChuY.map(x => `<li>${x}</li>`).join('')}</ul>` : ''}
      ${s.goiY.length ? `<b>Gợi ý chăm sóc / bán chéo</b><ul>${s.goiY.map(x => `<li>${x}</li>`).join('')}</ul>` : ''}
      <div class="disclaimer">Kết quả do AI tổng hợp từ dữ liệu hệ thống (${s.phuongPhap}) – chỉ mang tính tham khảo, chuyên viên kiểm tra trước khi ra quyết định.</div>`;
  }

  render();
})();
