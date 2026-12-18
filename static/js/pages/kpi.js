/* ===== THEO DÕI KPI ===== */
(async function () {
  if (!Layout.init('kpi')) return;
  const page = document.getElementById('page');
  const k = await API.getKPI();
  document.getElementById('pageTitle').textContent = `Theo dõi KPI tháng ${k.thang}`;
  const color = { 'Tốt': 'var(--green)', 'Đạt': 'var(--green)', 'Vượt': 'var(--cyan)', 'Theo dõi': 'var(--orange)', 'Cảnh báo': 'var(--red)' }[k.mucDo];
  const msg = {
    'Cảnh báo': `Tiến độ KPI đang thấp. Bạn còn <b>${k.conThieu} điểm</b> để đạt mục tiêu và còn <b>${k.ngayConLai} ngày</b> trong kỳ đánh giá.`,
    'Theo dõi': `Kết quả đang thấp hơn mức kỳ vọng (${k.diemKyVong} điểm tính đến hôm nay). Còn <b>${k.conThieu} điểm</b> trong <b>${k.ngayConLai} ngày</b> – cần trung bình <b>${k.canMoiNgay.toFixed(1)} điểm/ngày</b>.`,
    'Tốt': `Tiến độ đang đáp ứng hoặc cao hơn kỳ vọng. Còn ${k.conThieu} điểm để đạt mục tiêu.`,
    'Đạt': 'Đã hoàn thành mục tiêu KPI tháng!', 'Vượt': `Đã vượt mục tiêu ${k.datDuoc - k.mucTieu} điểm!`
  }[k.mucDo];

  page.innerHTML = `
    <div class="grid g-4">
      <div class="card stat"><div class="icon bg-blue">${U.ico('chart')}</div><div><div class="lbl">Mục tiêu KPI</div><div class="val">${k.mucTieu}</div><div class="sub">điểm / tháng</div></div></div>
      <div class="card stat"><div class="icon bg-green">${U.ico('check')}</div><div><div class="lbl">KPI đã đạt</div><div class="val">${k.datDuoc}</div><div class="sub">KPI<sub>đạt</sub> = Σ điểm<sub>i</sub> (${k.hoatDong.length} hoạt động)</div></div></div>
      <div class="card stat"><div class="icon bg-orange">${U.ico('alert')}</div><div><div class="lbl">KPI còn thiếu</div><div class="val">${k.conThieu}</div><div class="sub">= max(0, ${k.mucTieu} − ${k.datDuoc})</div></div></div>
      <div class="card stat"><div class="icon bg-purple">${U.ico('trend')}</div><div><div class="lbl">Tỷ lệ hoàn thành</div><div class="val">${U.fmtPct(k.tyLe, 2)}</div><div class="sub">= ${k.datDuoc} / ${k.mucTieu} × 100%</div></div></div>
    </div>

    <div class="card mt" style="border-left:4px solid ${color}">
      <div class="card-body flex wrap" style="gap:16px">
        <div>${U.pill(k.mucDo)}</div>
        <div style="flex:1;min-width:260px">${msg}</div>
        <div class="small muted">Ngày ${k.ngayHienTai}/${k.soNgay} · tiến độ thời gian ${U.fmtPct(k.tienDoKyVong)}</div>
      </div>
      <div class="card-body" style="padding-top:0">
        <div class="progress" style="height:14px"><span style="width:${Math.min(100, k.tyLe * 100)}%;background:${color}"></span><div class="marker" style="left:${k.tienDoKyVong * 100}%" title="Tiến độ kỳ vọng"></div></div>
        <div class="flex between small muted" style="margin-top:4px"><span>0</span><span>▲ kỳ vọng hôm nay: ${k.diemKyVong} điểm</span><span>${k.mucTieu}</span></div>
      </div>
    </div>

    <div class="grid g-2-1 mt">
      <div class="card">
        <div class="card-head"><h3>Điểm KPI lũy kế theo ngày</h3>
          <div class="legend"><span><i style="background:var(--primary)"></i>Thực tế</span><span><i style="background:#9ca3af"></i>Tiến độ kỳ vọng</span><span><i style="background:var(--red)"></i>Mục tiêu</span></div></div>
        <div class="card-body chart">${lineChart(k)}</div>
      </div>
      <div class="card">
        <div class="card-head"><h3>Phân tích theo nhóm hoạt động</h3></div>
        <div class="card-body">${k.nhom.map(g => {
          const p = g.datDuoc / g.mucTieu; const c = p >= 1 ? 'var(--green)' : p >= k.tienDoKyVong ? 'var(--primary)' : 'var(--orange)';
          return `<div style="margin-bottom:14px"><div class="flex between"><span class="bold">${g.nhom}</span><span><b>${g.datDuoc}</b>/${g.mucTieu} điểm</span></div>
            <div class="progress" style="margin-top:5px"><span style="width:${Math.min(100, p * 100)}%;background:${c}"></span><div class="marker" style="left:${k.tienDoKyVong * 100}%;opacity:.35"></div></div>
            <div class="small ${p >= 1 ? 'text-green' : 'muted'}">${p >= 1 ? 'Đã đạt chỉ tiêu nhóm' + (g.datDuoc > g.mucTieu ? ` (vượt ${g.datDuoc - g.mucTieu})` : '') : `Còn thiếu ${g.mucTieu - g.datDuoc} điểm`}</div></div>`;
        }).join('')}
        <a class="btn btn-sm" href="/ai-ho-tro/#kpi">${U.ico('spark')} Xem dự báo & gợi ý của AI</a></div>
      </div>
    </div>

    <div class="grid g-1-2 mt">
      <div class="card">
        <div class="card-head"><h3>Bảng quy đổi điểm KPI</h3><span class="small muted">mô phỏng</span></div>
        <div class="table-wrap"><table class="tbl"><thead><tr><th>Hoạt động</th><th>Điều kiện</th><th class="num">Điểm</th></tr></thead><tbody>
          ${k.quyDoi.map(r => `<tr><td>${r.hoatDong}<div class="small muted">${r.nhom}</div></td><td class="small">${r.dieuKien}</td><td class="num bold text-green">${r.diem}</td></tr>`).join('')}
        </tbody></table></div>
        <div class="card-body small muted">Điểm được ghi nhận tự động khi nghiệp vụ chuyển sang trạng thái <b>Hoàn tất</b>. Giá trị chỉ dùng để minh họa nguyên lý, không phải quy định KPI thực tế của ngân hàng.</div>
      </div>
      <div class="card">
        <div class="card-head"><h3>Nhật ký hoạt động ghi nhận điểm</h3><span class="small muted">${k.hoatDong.length} hoạt động</span></div>
        <div class="table-wrap" style="max-height:440px;overflow:auto"><table class="tbl"><thead><tr><th>Thời gian</th><th>Nhóm</th><th>Mô tả</th><th class="num">Điểm</th></tr></thead><tbody>
          ${k.hoatDong.map(h => `<tr><td class="small">${U.fmtDateTime(h.ngay)}</td><td><span class="tag">${h.nhom}</span></td><td>${U.esc(h.moTa)}${h.maNV ? ` <a class="small" href="/nghiep-vu/?id=${h.maNV}">${h.maNV}</a>` : ''}</td><td class="num bold text-green">+${h.diem}</td></tr>`).join('')}
        </tbody></table></div>
      </div>
    </div>

    <div class="card mt">
      <div class="card-head"><h3>Kết quả KPI các tháng trước</h3></div>
      <div class="table-wrap"><table class="tbl"><thead><tr><th>Tháng</th><th class="num">Mục tiêu</th><th class="num">Đạt được</th><th class="num">Tỷ lệ</th><th>Kết quả</th></tr></thead><tbody>
        ${k.lichSu.map(l => `<tr><td>${l.thang}</td><td class="num">${l.mucTieu}</td><td class="num">${l.datDuoc}</td><td class="num">${U.fmtPct(l.datDuoc / l.mucTieu)}</td><td>${l.datDuoc > l.mucTieu ? U.pill('Vượt') : l.datDuoc === l.mucTieu ? U.pill('Đạt') : U.pill('Chưa đạt', 'bg-orange')}</td></tr>`).join('')}
      </tbody></table></div>
    </div>`;

  // Biểu đồ đường SVG: lũy kế thực tế vs đường kỳ vọng vs mục tiêu
  function lineChart(k) {
    const W = 640, H = 260, L = 40, R = 12, T = 12, B = 28;
    const maxY = Math.max(k.mucTieu, k.datDuoc) * 1.08;
    const x = d => L + (d - 1) / (k.soNgay - 1) * (W - L - R);
    const y = v => T + (1 - v / maxY) * (H - T - B);
    const grid = [0, 50, 100, 150, 200, 250].filter(v => v <= maxY).map(v => `<line x1="${L}" x2="${W - R}" y1="${y(v)}" y2="${y(v)}" stroke="#eef1f6"/><text x="${L - 6}" y="${y(v) + 4}" text-anchor="end">${v}</text>`).join('');
    const xt = [1, 5, 10, 15, 20, 25, k.soNgay].map(d => `<text x="${x(d)}" y="${H - 8}" text-anchor="middle">${d}</text>`).join('');
    const pts = k.theoNgay.map(p => `${x(p.ngay)},${y(p.luyKe)}`).join(' ');
    const area = `${x(1)},${y(0)} ${pts} ${x(k.theoNgay.length)},${y(0)}`;
    const last = k.theoNgay[k.theoNgay.length - 1];
    return `<svg viewBox="0 0 ${W} ${H}" width="100%" role="img" aria-label="Biểu đồ KPI lũy kế">
      ${grid}${xt}
      <line x1="${x(1)}" y1="${y(k.mucTieu / k.soNgay)}" x2="${x(k.soNgay)}" y2="${y(k.mucTieu)}" stroke="#9ca3af" stroke-dasharray="5 4" stroke-width="2"/>
      <line x1="${L}" x2="${W - R}" y1="${y(k.mucTieu)}" y2="${y(k.mucTieu)}" stroke="var(--red)" stroke-width="1.5"/>
      <text x="${W - R}" y="${y(k.mucTieu) - 5}" text-anchor="end" style="fill:var(--red)">Mục tiêu ${k.mucTieu}</text>
      <polygon points="${area}" fill="rgba(29,78,216,.08)"/>
      <polyline points="${pts}" fill="none" stroke="var(--primary)" stroke-width="2.5" stroke-linejoin="round"/>
      <circle cx="${x(last.ngay)}" cy="${y(last.luyKe)}" r="4.5" fill="var(--primary)"/>
      <text x="${x(last.ngay) + 8}" y="${y(last.luyKe) + 4}" style="fill:var(--primary);font-weight:600">${last.luyKe}</text>
    </svg>`;
  }
})();
