/* ===== CÔNG VIỆC & GHI CHÚ ===== */
(async function () {
  if (!Layout.init('cong-viec')) return;
  const page = document.getElementById('page');
  let tab = 'homnay';
  document.getElementById('pageActions').innerHTML = `<button class="btn btn-primary" id="addTask">${U.ico('plus')} Thêm công việc</button>`;

  page.innerHTML = `
    <div class="grid g-2-1">
      <div class="card">
        <div class="tabs" id="taskTabs"></div>
        <div id="taskList"></div>
      </div>
      <div class="card">
        <div class="card-head"><h3>Ghi chú cá nhân</h3></div>
        <div class="card-body">
          <textarea class="input" id="noteText" rows="2" placeholder="Ghi nhanh: gọi lại KH, chuẩn bị họp, yêu cầu riêng…"></textarea>
          <div class="flex between mt"><span class="small muted">📌 = ghim lên đầu</span><button class="btn btn-primary btn-sm" id="noteAdd">Lưu ghi chú</button></div>
          <div class="notes mt" id="notes" style="grid-template-columns:1fr"></div>
        </div>
      </div>
    </div>`;

  const groups = {
    homnay: { t: 'Hôm nay', f: c => c.trangThai !== 'Hoàn thành' && U.daysFromToday(c.deadline) === 0 },
    quahan: { t: 'Quá hạn', f: c => c.trangThai !== 'Hoàn thành' && U.daysFromToday(c.deadline) < 0 },
    saptoi: { t: 'Sắp tới', f: c => c.trangThai !== 'Hoàn thành' && U.daysFromToday(c.deadline) > 0 },
    hoanthanh: { t: 'Hoàn thành', f: c => c.trangThai === 'Hoàn thành' },
    tatca: { t: 'Tất cả', f: () => true }
  };

  async function renderTasks() {
    const all = await API.getTasks();
    document.getElementById('taskTabs').innerHTML = Object.entries(groups).map(([k, g]) => `<button class="tab ${k === tab ? 'active' : ''}" data-k="${k}">${g.t}<span class="n" ${k === 'quahan' && all.filter(g.f).length ? 'style="background:var(--red-soft);color:var(--red)"' : ''}>${all.filter(g.f).length}</span></button>`).join('');
    document.querySelectorAll('#taskTabs .tab').forEach(b => b.onclick = () => { tab = b.dataset.k; renderTasks(); });
    const w = { 'Cao': 0, 'Trung bình': 1, 'Thấp': 2 };
    const list = all.filter(groups[tab].f).sort((a, b) => tab === 'hoanthanh' ? String(b.ngayHoanThanh).localeCompare(String(a.ngayHoanThanh)) : a.deadline.localeCompare(b.deadline) || w[a.uuTien] - w[b.uuTien]);
    document.getElementById('taskList').innerHTML = list.length ? list.map(c => `
      <div class="list-item ${c.trangThai === 'Hoàn thành' ? 'done' : ''}">
        <input type="checkbox" class="check" data-done="${c.maCongViec}" ${c.trangThai === 'Hoàn thành' ? 'checked' : ''} title="Hoàn thành">
        <div class="li-main">
          <div class="li-title">${U.esc(c.tieuDe)} ${c.trangThai === 'Đang làm' ? U.pill('Đang làm') : ''}</div>
          <div class="li-sub">${c.tenKH ? `👤 <a href="/khach-hang-360/?id=${c.maKH}">${U.esc(c.tenKH)}</a> ` : ''}${c.maNV ? `· 💼 <a href="/nghiep-vu/?id=${c.maNV}">${c.maNV} ${c.loaiNV || ''}</a> ` : ''}${c.ghiChu ? '· ' + U.esc(c.ghiChu) : ''}</div>
        </div>
        <div class="right" style="min-width:110px">${U.pill(c.uuTien)}<div class="small" style="margin-top:4px">${U.deadlineHtml(c.deadline, c.trangThai === 'Hoàn thành')}</div></div>
        <div class="flex" style="gap:2px"><button class="btn btn-ghost btn-sm" data-edit="${c.maCongViec}" title="Sửa">${U.ico('edit')}</button><button class="btn btn-ghost btn-sm" data-del="${c.maCongViec}" title="Xóa">${U.ico('trash')}</button></div>
      </div>`).join('') : `<div class="empty">Không có công việc ${groups[tab].t.toLowerCase()}</div>`;

    document.querySelectorAll('[data-done]').forEach(cb => cb.onchange = async () => { await API.setTaskStatus(cb.dataset.done, cb.checked ? 'Hoàn thành' : 'Chưa làm'); U.toast(cb.checked ? 'Đã hoàn thành' : 'Đã mở lại'); refresh(); });
    document.querySelectorAll('[data-edit]').forEach(b => b.onclick = () => openTaskForm(all.find(x => x.maCongViec === b.dataset.edit), () => { U.toast('Đã cập nhật công việc'); refresh(); }));
    document.querySelectorAll('[data-del]').forEach(b => b.onclick = async () => { if (confirm('Xóa công việc này?')) { await API.deleteTask(b.dataset.del); U.toast('Đã xóa công việc'); refresh(); } });
  }

  async function renderNotes() {
    const notes = await API.getNotes();
    document.getElementById('notes').innerHTML = notes.map(n => `
      <div class="note ${n.ghim ? 'pinned' : ''}">
        <div class="note-actions"><button data-pin="${n.id}" title="${n.ghim ? 'Bỏ ghim' : 'Ghim'}">📌</button><button data-ndel="${n.id}" title="Xóa">✕</button></div>
        <p>${U.esc(n.noiDung)}</p>
        <div class="small muted">${U.fmtDateTime(n.ngayTao)}${n.tenKH ? ` · <a href="/khach-hang-360/?id=${n.maKH}">${U.esc(n.tenKH)}</a>` : ''}</div>
      </div>`).join('') || '<div class="muted small">Chưa có ghi chú</div>';
    document.querySelectorAll('[data-pin]').forEach(b => b.onclick = async () => { await API.togglePin(b.dataset.pin); renderNotes(); });
    document.querySelectorAll('[data-ndel]').forEach(b => b.onclick = async () => { await API.deleteNote(b.dataset.ndel); U.toast('Đã xóa ghi chú'); renderNotes(); });
  }

  function refresh() { Layout.refreshBadges('cong-viec'); renderTasks(); }
  document.getElementById('addTask').onclick = () => openTaskForm(null, () => { U.toast('Đã thêm công việc'); refresh(); });
  document.getElementById('noteAdd').onclick = async () => {
    const el = document.getElementById('noteText'); if (!el.value.trim()) return;
    await API.addNote(el.value.trim()); el.value = ''; U.toast('Đã lưu ghi chú'); renderNotes();
  };
  renderTasks(); renderNotes();
})();
