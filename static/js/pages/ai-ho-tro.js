/* ===== AI HỖ TRỢ ===== */
(async function () {
  if (!Layout.init('ai')) return;
  const page = document.getElementById('page');
  const khs = await API.getMyCustomersLite();

  page.innerHTML = `
    <div class="card mb"><div class="card-body small muted">
      ${U.ico('spark').replace('<svg', '<svg width="16" style="vertical-align:-3px;color:var(--purple)"')}
      Các chức năng AI đóng vai trò <b>hỗ trợ</b>, không thay thế quy trình nghiệp vụ và quyết định của chuyên viên. Toàn bộ xử lý chạy ở Backend Python (Django + scikit-learn) trên dữ liệu giả lập; kết quả chỉ mang tính tham khảo.
    </div></div>

    <div class="grid g-2">
      <div class="card">
        <div class="card-head"><h3>① Tóm tắt thông tin khách hàng</h3></div>
        <div class="card-body">
          <div class="flex"><select class="input" id="kh">${khs.map(k => `<option value="${k.maKH}">${U.esc(k.hoTen)} (${k.maKH})</option>`).join('')}</select>
            <button class="btn btn-primary" id="sumBtn">${U.ico('spark')} Tóm tắt</button></div>
          <div id="sumOut" class="mt"></div>
        </div>
      </div>

      <div class="card" id="kpi">
        <div class="card-head"><h3>② Dự báo khả năng hoàn thành KPI</h3></div>
        <div class="card-body" id="fcOut"></div>
      </div>
    </div>

    <div class="grid g-2 mt">
      <div class="card">
        <div class="card-head"><h3>③ Gợi ý việc cần ưu tiên hôm nay</h3><button class="btn btn-sm" id="prRefresh">${U.ico('refresh')} Làm mới</button></div>
        <div id="prOut"></div>
      </div>

      <div class="card">
        <div class="card-head"><h3>④ Tra cứu tài liệu & quy trình nghiệp vụ</h3></div>
        <div class="card-body">
          <div class="flex"><input class="input" id="docQ" placeholder="vd: hồ sơ chuyển tiền du học, tất toán trước hạn…"><button class="btn btn-primary" id="docBtn">${U.ico('search')} Tìm</button></div>
          <div class="flex wrap mt small">${['chuyển tiền du học', 'vay mua nhà', 'tất toán tiết kiệm', 'mở thẻ tín dụng', 'sao kê visa'].map(s => `<button class="btn btn-sm btn-ghost" data-sug="${s}" style="background:var(--gray-soft)">${s}</button>`).join('')}</div>
          <div id="docOut" class="mt"></div>
        </div>
      </div>
    </div>`;

  // ① Tóm tắt khách hàng
  async function summary() {
    const out = document.getElementById('sumOut');
    out.innerHTML = '<div class="muted small">Đang tổng hợp dữ liệu…</div>';
    await new Promise(r => setTimeout(r, 400));
    const s = await AI.customerSummary(document.getElementById('kh').value);
    out.innerHTML = `<div class="ai-box">
      <div class="flex between"><div class="ai-head">${U.ico('spark').replace('<svg', '<svg width="16"')} Tóm tắt</div>${U.pill('Quan tâm: ' + s.mucDoQuanTam, U.STATUS_CLS[s.mucDoQuanTam])}</div>
      <p style="margin:0 0 8px">${s.tongQuan}</p>
      ${s.canChuY.length ? `<b>Điểm cần chú ý</b><ul>${s.canChuY.map(x => `<li>${x}</li>`).join('')}</ul>` : ''}
      ${s.goiY.length ? `<b>Gợi ý</b><ul>${s.goiY.map(x => `<li>${x}</li>`).join('')}</ul>` : ''}
      <div class="flex between"><span class="disclaimer">${s.phuongPhap} · ${U.fmtDateTime(s.thoiGian)}</span><a class="small" href="/khach-hang-360/?id=${s.maKH}">Mở hồ sơ 360° →</a></div></div>`;
  }

  // ② Dự báo KPI
  async function forecast() {
    const f = await AI.kpiForecast();
    const cls = { 'Có khả năng đạt': 'bg-green', 'Cần theo dõi': 'bg-orange', 'Nguy cơ không đạt': 'bg-red' }[f.phanLoai];
    document.getElementById('fcOut').innerHTML = `
      <div class="flex" style="gap:18px;flex-wrap:wrap">
        ${U.ring(Math.min(1, f.tyLeDuKien), f.tyLeDuKien >= 1 ? 'var(--green)' : f.tyLeDuKien >= .9 ? 'var(--orange)' : 'var(--red)', 130, f.duKien, 'điểm dự kiến')}
        <div style="flex:1;min-width:200px">
          <div style="margin-bottom:8px">Khả năng hoàn thành: ${U.pill(f.phanLoai, cls)}</div>
          <dl class="info-list" style="grid-template-columns:150px 1fr">
            <dt>Điểm hiện tại</dt><dd>${f.datDuoc}/${f.mucTieu}</dd>
            <dt>Điểm còn thiếu</dt><dd>${f.conThieu}</dd>
            <dt>Tốc độ TB tháng</dt><dd>${f.tocDoTB.toFixed(1)} điểm/ngày</dd>
            <dt>Tốc độ 7 ngày gần</dt><dd>${f.tocDo7.toFixed(1)} điểm/ngày</dd>
            <dt>Cần đạt</dt><dd>${f.canMoiNgay.toFixed(1)} điểm/ngày × ${f.ngayConLai} ngày</dd>
            <dt>Tỷ lệ HT 6 tháng trước</dt><dd>${U.fmtPct(f.lichSuTB)}</dd>
          </dl>
        </div>
      </div>
      ${f.goiY.length ? `<div class="ai-box mt"><div class="ai-head">${U.ico('spark').replace('<svg', '<svg width="16"')} Gợi ý để bù ${f.conThieu} điểm còn thiếu</div><ul>
        ${f.goiY.map(g => `<li><b>${g.nhom}:</b> thêm ${g.soLuong} ${g.donVi} (+${g.diem} điểm)</li>`).join('')}</ul></div>` : ''}
      <div class="disclaimer">Phương pháp: ${f.phuongPhap}${f.duKienHoiQuy !== null ? ` · ngoại suy ${f.duKienNgoaiSuy} điểm, hồi quy ${f.duKienHoiQuy} điểm` : ''}.</div>`;
  }

  // ③ Ưu tiên
  async function priorities() {
    const items = await AI.priorities();
    document.getElementById('prOut').innerHTML = items.map((it, i) => `
      <a class="list-item" href="${it.link}" style="color:inherit;text-decoration:none">
        <div class="li-icon ${i < 3 ? 'bg-red' : i < 6 ? 'bg-orange' : 'bg-blue'}" style="font-weight:700">${i + 1}</div>
        <div class="li-main"><div class="li-title">${U.esc(it.tieuDe)}</div><div class="li-sub">${U.esc(it.sub)}</div>
          <div class="small" style="margin-top:3px">${it.lyDo.map(l => `<span class="tag">${l}</span>`).join(' ')}</div></div>
        <div class="small muted" title="Điểm ưu tiên">${it.diem}</div>
      </a>`).join('');
  }

  // ④ Tài liệu
  async function docs(q) {
    const r = await AI.searchDocs(q);
    document.getElementById('docOut').innerHTML = `
      ${r.traLoi ? `<div class="ai-box mb"><div class="ai-head">${U.ico('spark').replace('<svg', '<svg width="16"')} Trả lời nhanh</div>${U.esc(r.traLoi)}</div>` : q ? '<div class="muted small mb">Không tìm thấy tài liệu phù hợp.</div>' : ''}
      ${r.phuongPhap ? `<div class="disclaimer mb">Xếp hạng bằng ${r.phuongPhap}</div>` : ''}${r.ketQua.slice(0, 8).map(d => `<details class="card" style="margin-bottom:8px"><summary class="card-body" style="cursor:pointer;padding:10px 14px">${U.ico('book').replace('<svg', '<svg width="14" style="vertical-align:-2px"')} <b>${U.esc(d.ten)}</b> <span class="tag">${d.nhom}</span></summary><div class="card-body small" style="padding-top:0">${U.esc(d.tomTat)} <a href="/tai-lieu/?id=${encodeURIComponent(d.id)}">Mở tài liệu →</a></div></details>`).join('')}`;
  }

  document.getElementById('sumBtn').onclick = summary;
  document.getElementById('prRefresh').onclick = priorities;
  document.getElementById('docBtn').onclick = () => docs(document.getElementById('docQ').value);
  document.getElementById('docQ').addEventListener('keydown', e => { if (e.key === 'Enter') docs(e.target.value); });
  document.querySelectorAll('[data-sug]').forEach(b => b.onclick = () => { document.getElementById('docQ').value = b.dataset.sug; docs(b.dataset.sug); });
  document.getElementById('kh').addEventListener('change', summary);
  summary(); forecast(); priorities(); docs('');
})();
