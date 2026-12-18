/* ===== CẢNH BÁO ===== */
(async function () {
  if (!Layout.init('canh-bao')) return;
  const page = document.getElementById('page');
  let fMuc = '', fLoai = '', showDone = false;

  page.innerHTML = `
    <div class="grid g-4 mb" id="stats"></div>
    <div class="grid g-side">
      <div class="card"><div class="card-head"><h3>Loại cảnh báo</h3></div><div id="types"></div>
        <div class="card-body small muted" style="border-top:1px solid var(--line)">
          <b>Quy tắc sinh cảnh báo</b><br>• Sổ tiết kiệm đáo hạn ≤ 7 ngày<br>• Nghiệp vụ quá hạn / đến hạn ≤ 1 ngày<br>• Hồ sơ chờ bổ sung (≥ 3 ngày: mức cao)<br>• Công việc quá hạn<br>• Giao dịch ≥ 500 triệu trong 3 ngày<br>• Kỳ trả nợ vay ≤ 5 ngày / quá hạn<br>• Sinh nhật KH trong 3 ngày<br>• Tiến độ KPI thấp hơn kỳ vọng
        </div></div>
      <div class="card">
        <div class="card-head"><div class="flex wrap" id="lvl"></div><label class="flex small"><input type="checkbox" id="done"> Hiện cảnh báo đã xử lý</label></div>
        <div id="list"></div>
      </div>
    </div>`;

  async function render() {
    const all = await API.getAlerts();
    const open = all.filter(a => !a.daXuLy);
    document.getElementById('stats').innerHTML = `
      <div class="card stat"><div class="icon bg-red">${U.ico('alert')}</div><div><div class="val">${open.filter(a => a.mucDo === 'Cao').length}</div><div class="lbl">Mức độ cao</div></div></div>
      <div class="card stat"><div class="icon bg-orange">${U.ico('bell')}</div><div><div class="val">${open.filter(a => a.mucDo === 'Trung bình').length}</div><div class="lbl">Mức trung bình</div></div></div>
      <div class="card stat"><div class="icon bg-blue">${U.ico('gift')}</div><div><div class="val">${open.filter(a => a.mucDo === 'Thấp').length}</div><div class="lbl">Mức thấp / cơ hội chăm sóc</div></div></div>
      <div class="card stat"><div class="icon bg-green">${U.ico('check')}</div><div><div class="val">${all.length - open.length}</div><div class="lbl">Đã xử lý</div></div></div>`;
    const base = showDone ? all : open;
    const loaiList = [...new Set(all.map(a => a.loai))];
    document.getElementById('types').innerHTML = [['', 'Tất cả', base.length], ...loaiList.map(l => [l, l, base.filter(a => a.loai === l).length])].map(([v, t, n]) =>
      `<a href="#" class="list-item" data-loai="${v}" style="padding:9px 18px;color:inherit;text-decoration:none;${fLoai === v ? 'background:var(--primary-soft);font-weight:600' : ''}"><span class="li-main">${t}</span><span class="tag">${n}</span></a>`).join('');
    document.getElementById('lvl').innerHTML = ['', 'Cao', 'Trung bình', 'Thấp'].map(m => `<button class="btn btn-sm ${fMuc === m ? 'btn-primary' : ''}" data-muc="${m}">${m || 'Tất cả mức độ'}</button>`).join('');
    const list = base.filter(a => (!fMuc || a.mucDo === fMuc) && (!fLoai || a.loai === fLoai));
    document.getElementById('list').innerHTML = list.map(a => `
      <div class="list-item" style="${a.daXuLy ? 'opacity:.55' : ''}">
        <div class="li-icon ${a.mucDo === 'Cao' ? 'bg-red' : a.mucDo === 'Trung bình' ? 'bg-orange' : 'bg-blue'}">${U.ico(a.icon)}</div>
        <div class="li-main"><div class="li-title">${U.esc(a.tieuDe)}</div><div class="li-sub">${U.esc(a.moTa)}</div>
          <div class="flex small" style="margin-top:4px">${U.pill(a.mucDo)}<span class="tag">${a.loai}</span></div></div>
        <div class="flex" style="flex-direction:column;align-items:flex-end;gap:6px">
          <a class="btn btn-sm" href="${a.link}">Xem</a>
          <button class="btn btn-sm ${a.daXuLy ? '' : 'btn-ghost'}" data-res="${a.id}" data-undo="${a.daXuLy ? 1 : ''}">${a.daXuLy ? '↺ Mở lại' : '✓ Đã xử lý'}</button>
        </div>
      </div>`).join('') || '<div class="empty">Không có cảnh báo phù hợp 🎉</div>';

    document.querySelectorAll('[data-loai]').forEach(e => e.onclick = ev => { ev.preventDefault(); fLoai = e.dataset.loai; render(); });
    document.querySelectorAll('[data-muc]').forEach(e => e.onclick = () => { fMuc = e.dataset.muc; render(); });
    document.querySelectorAll('[data-res]').forEach(b => b.onclick = async () => { await API.resolveAlert(b.dataset.res, !!b.dataset.undo); U.toast(b.dataset.undo ? 'Đã mở lại cảnh báo' : 'Đã đánh dấu xử lý'); Layout.refreshBadges('canh-bao'); render(); });
  }
  document.getElementById('done').onchange = e => { showDone = e.target.checked; render(); };
  render();
})();
