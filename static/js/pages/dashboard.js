/* ===== DASHBOARD ===== */
(async function () {
  const user = Layout.init('dashboard'); if (!user) return;
  const page = document.getElementById('page');
  const h = new Date().getHours();
  document.getElementById('pageTitle').textContent = `${h < 11 ? 'Chào buổi sáng' : h < 14 ? 'Chào buổi trưa' : h < 18 ? 'Chào buổi chiều' : 'Chào buổi tối'}, ${user.hoTen.split(' ').pop()}!`;
  document.getElementById('pageActions').innerHTML = `<a class="btn" href="/cong-viec/">${U.ico('plus')} Thêm công việc</a><a class="btn btn-primary" href="/nghiep-vu/?new=1">${U.ico('plus')} Tạo nghiệp vụ</a>`;

  async function render() {
    const d = await API.getDashboard();
    const k = d.kpi;
    const viecCon = d.viecHomNay.filter(v => v.trangThai !== 'Hoàn thành');
    const quaHan = viecCon.filter(v => U.daysFromToday(v.deadline) < 0).length;
    const nvQuaHan = d.nvDang.filter(n => U.daysFromToday(n.hanXuLy) < 0).length;
    const cbCao = d.alerts.filter(a => a.mucDo === 'Cao').length;
    const kpiColor = { 'Tốt': 'var(--green)', 'Đạt': 'var(--green)', 'Vượt': 'var(--cyan)', 'Theo dõi': 'var(--orange)', 'Cảnh báo': 'var(--red)' }[k.mucDo];

    page.innerHTML = `
    <div class="grid g-4">
      <div class="card stat"><div class="icon bg-blue">${U.ico('check')}</div><div><div class="val">${viecCon.length}</div><div class="lbl">Việc cần làm hôm nay</div><div class="sub">${quaHan ? `<span class="text-red">${quaHan} việc quá hạn</span>` : 'Không có việc quá hạn'}</div></div></div>
      <div class="card stat"><div class="icon bg-purple">${U.ico('briefcase')}</div><div><div class="val">${d.nvDang.length}</div><div class="lbl">Nghiệp vụ đang xử lý</div><div class="sub">${nvQuaHan ? `<span class="text-red">${nvQuaHan} hồ sơ quá hạn</span>` : 'Đúng tiến độ'}</div></div></div>
      <div class="card stat"><div class="icon bg-red">${U.ico('bell')}</div><div><div class="val">${d.alerts.length}</div><div class="lbl">Cảnh báo chưa xử lý</div><div class="sub">${cbCao} mức độ cao</div></div></div>
      <div class="card stat"><div class="icon bg-green">${U.ico('chart')}</div><div><div class="val">${U.fmtPct(k.tyLe)}</div><div class="lbl">Hoàn thành KPI tháng ${k.thang}</div><div class="sub">${k.datDuoc}/${k.mucTieu} điểm · ${U.pill(k.mucDo)}</div></div></div>
    </div>

    <div class="grid g-2-1 mt">
      <div class="card">
        <div class="card-head"><h3>Việc cần làm hôm nay</h3><a href="/cong-viec/" class="small">Xem tất cả →</a></div>
        <div id="todayList">${d.viecHomNay.length ? d.viecHomNay.map(v => `
          <div class="list-item ${v.trangThai === 'Hoàn thành' ? 'done' : ''}">
            <input type="checkbox" class="check" data-task="${v.maCongViec}" ${v.trangThai === 'Hoàn thành' ? 'checked' : ''} title="Đánh dấu hoàn thành">
            <div class="li-main"><div class="li-title">${U.esc(v.tieuDe)}</div>
              <div class="li-sub">${v.tenKH ? `<a href="/khach-hang-360/?id=${v.maKH}">${U.esc(v.tenKH)}</a> · ` : ''}${v.ghiChu ? U.esc(v.ghiChu) : ''}</div></div>
            <div class="right">${U.pill(v.uuTien)}<div class="small ${U.daysFromToday(v.deadline) < 0 && v.trangThai !== 'Hoàn thành' ? 'text-red bold' : 'muted'}" style="margin-top:4px">${v.trangThai === 'Hoàn thành' ? 'Đã xong' : U.relDays(v.deadline)}</div></div>
          </div>`).join('') : '<div class="empty">🎉 Không có việc nào cần làm hôm nay</div>'}
        </div>
      </div>

      <div class="card">
        <div class="card-head"><h3>Tiến độ KPI tháng ${k.thang}</h3><a href="/kpi/" class="small">Chi tiết →</a></div>
        <div class="card-body" style="text-align:center">
          <div style="display:flex;justify-content:center">${U.ring(k.tyLe, kpiColor, 160, U.fmtPct(k.tyLe), `${k.datDuoc}/${k.mucTieu} điểm`)}</div>
          <div class="grid g-3" style="margin-top:14px;gap:8px">
            <div><div class="bold" style="font-size:18px">${k.conThieu}</div><div class="small muted">Điểm còn thiếu</div></div>
            <div><div class="bold" style="font-size:18px">${k.ngayConLai}</div><div class="small muted">Ngày còn lại</div></div>
            <div><div class="bold" style="font-size:18px">${k.canMoiNgay.toFixed(1)}</div><div class="small muted">Điểm cần/ngày</div></div>
          </div>
          <div style="margin-top:14px;text-align:left" class="small ${k.mucDo === 'Cảnh báo' ? 'text-red' : k.mucDo === 'Theo dõi' ? 'text-orange' : 'text-green'}">
            ${U.pill(k.mucDo)} &nbsp;${k.mucDo === 'Cảnh báo' || k.mucDo === 'Theo dõi' ? `Tiến độ đang chậm hơn kỳ vọng (${k.diemKyVong} điểm tính đến hôm nay). Bạn còn ${k.conThieu} điểm để đạt mục tiêu và còn ${k.ngayConLai} ngày.` : 'Tiến độ đang đáp ứng kỳ vọng. Tiếp tục duy trì!'}
          </div>
        </div>
      </div>
    </div>

    <div class="grid g-2-1 mt">
      <div class="card">
        <div class="card-head"><h3>Hồ sơ đang xử lý</h3>
          <div class="flex wrap small">${d.nvTheoTrangThai.map(t => `${U.pill(t.trangThai + ': ' + t.so)}`).join('')}</div></div>
        <div class="table-wrap"><table class="tbl">
          <thead><tr><th>Nghiệp vụ</th><th>Khách hàng</th><th>Trạng thái</th><th>Chứng từ</th><th>Hạn xử lý</th></tr></thead>
          <tbody>${d.nvDang.slice(0, 7).map(n => `
            <tr class="clickable" onclick="location.href='/nghiep-vu/?id=${n.maNV}'">
              <td><div class="bold">${U.esc(n.loaiNV)}</div><div class="small muted">${n.maNV}</div></td>
              <td>${U.esc(n.tenKH)}</td>
              <td>${U.pill(n.trangThai)}</td>
              <td style="min-width:110px"><div class="small">${n.hoSo.daNhan}/${n.hoSo.tong}</div><div class="progress"><span style="width:${n.hoSo.daNhan / n.hoSo.tong * 100}%;background:${n.hoSo.du ? 'var(--green)' : 'var(--orange)'}"></span></div></td>
              <td>${U.deadlineHtml(n.hanXuLy)}</td>
            </tr>`).join('')}</tbody>
        </table></div>
      </div>

      <div class="card">
        <div class="card-head"><h3>Cảnh báo cần chú ý</h3><a href="/canh-bao/" class="small">Tất cả (${d.alerts.length}) →</a></div>
        ${d.alerts.slice(0, 6).map(a => `
          <a class="list-item" href="${a.link}" style="color:inherit;text-decoration:none">
            <div class="li-icon ${a.mucDo === 'Cao' ? 'bg-red' : a.mucDo === 'Trung bình' ? 'bg-orange' : 'bg-blue'}">${U.ico(a.icon)}</div>
            <div class="li-main"><div class="li-title">${U.esc(a.tieuDe)}</div><div class="li-sub">${U.esc(a.loai)}</div></div>
          </a>`).join('') || '<div class="empty">Không có cảnh báo</div>'}
      </div>
    </div>`;

    page.querySelectorAll('[data-task]').forEach(cb => cb.addEventListener('change', async () => {
      await API.setTaskStatus(cb.dataset.task, cb.checked ? 'Hoàn thành' : 'Chưa làm');
      U.toast(cb.checked ? 'Đã hoàn thành công việc' : 'Đã mở lại công việc');
      Layout.refreshBadges('dashboard'); render();
    }));
  }
  render();
})();
