/* =========================================================
   CÁC FORM DÙNG CHUNG GIỮA NHIỀU MÀN HÌNH
   ========================================================= */

// ---------- Thêm / sửa khách hàng ----------
function openCustomerForm(kh, onSaved) {
  kh = kh || {};
  U.modal({
    title: kh.maKH ? 'Cập nhật thông tin khách hàng' : 'Thêm khách hàng mới',
    okText: kh.maKH ? 'Lưu thay đổi' : 'Thêm khách hàng',
    body: `
      <div class="form-row">${U.field('Họ và tên', 'hoTen', { value: kh.hoTen, required: true, placeholder: 'Nguyễn Văn A' })}${U.field('Giới tính', 'gioiTinh', { value: kh.gioiTinh, options: ['Nam', 'Nữ'] })}</div>
      <div class="form-row">${U.field('Ngày sinh', 'ngaySinh', { type: 'date', value: kh.ngaySinh, required: true })}${U.field('Số CCCD', 'cccd', { value: kh.cccd, required: true, placeholder: '12 chữ số' })}</div>
      <div class="form-row">${U.field('Số điện thoại', 'soDienThoai', { value: kh.soDienThoai, required: true, placeholder: '09xxxxxxxx' })}${U.field('Email', 'email', { type: 'email', value: kh.email })}</div>
      ${U.field('Địa chỉ', 'diaChi', { value: kh.diaChi })}
      <div class="form-row">${U.field('Nghề nghiệp', 'ngheNghiep', { value: kh.ngheNghiep })}${U.field('Phân khúc', 'phanKhuc', { value: kh.phanKhuc || 'Thông thường', options: ['Thông thường', 'Ưu tiên'] })}</div>`,
    onOk: async m => {
      try { const r = await API.saveCustomer(U.formData(m), kh.maKH); onSaved && onSaved(r); return true; }
      catch (e) { U.showErrors(m, e.errors); U.toast(e.message, 'err'); return false; }
    }
  });
}

// ---------- Thêm / sửa công việc ----------
async function openTaskForm(task, onSaved, preset = {}) {
  task = task || {};
  const [khs, nvs] = await Promise.all([API.getMyCustomersLite(), API.getMyOpenNV()]);
  const v = { ...preset, ...task };
  const m = U.modal({
    title: task.maCongViec ? 'Cập nhật công việc' : 'Thêm công việc',
    okText: task.maCongViec ? 'Lưu' : 'Thêm công việc',
    body: `
      ${U.field('Nội dung công việc', 'tieuDe', { value: v.tieuDe, required: true, placeholder: 'vd: Gọi khách hàng bổ sung hồ sơ' })}
      <div class="form-row">
        ${U.field('Khách hàng liên quan', 'maKH', { value: v.maKH || '', options: [['', '— Không gắn khách hàng —'], ...khs.map(k => [k.maKH, `${k.hoTen} (${k.maKH})`])] })}
        ${U.field('Nghiệp vụ liên quan', 'maNV', { value: v.maNV || '', options: [['', '— Không gắn nghiệp vụ —'], ...nvs.map(n => [n.maNV, `${n.maNV} · ${n.loaiNV} · ${n.tenKH}`])] })}
      </div>
      <div class="form-row">
        ${U.field('Deadline', 'deadline', { type: 'date', value: v.deadline || U.isoDate(new Date()), required: true })}
        ${U.field('Mức độ ưu tiên', 'uuTien', { value: v.uuTien || 'Trung bình', options: ['Cao', 'Trung bình', 'Thấp'] })}
      </div>
      ${task.maCongViec ? U.field('Trạng thái', 'trangThai', { value: v.trangThai, options: ['Chưa làm', 'Đang làm', 'Hoàn thành'] }) : ''}
      ${U.field('Ghi chú', 'ghiChu', { type: 'textarea', value: v.ghiChu, rows: 2 })}`,
    onOk: async m => {
      try { const r = await API.saveTask(U.formData(m), task.maCongViec); onSaved && onSaved(r); return true; }
      catch (e) { U.showErrors(m, e.errors); U.toast(e.message, 'err'); return false; }
    }
  });
  // Chọn nghiệp vụ -> tự gắn khách hàng tương ứng
  m.querySelector('[name=maNV]').addEventListener('change', e => { const nv = nvs.find(n => n.maNV === e.target.value); if (nv) m.querySelector('[name=maKH]').value = nv.maKH; });
}

// ---------- Tạo nghiệp vụ mới ----------
async function openNghiepVuForm(onSaved, preset = {}) {
  const [khs, dm] = await Promise.all([API.getMyCustomersLite(), API.getDanhMuc()]);
  const han = new Date(); han.setDate(han.getDate() + 3);
  const m = U.modal({
    title: 'Tạo nghiệp vụ mới', okText: 'Tạo nghiệp vụ',
    body: `
      <div class="form-row">
        ${U.field('Khách hàng', 'maKH', { value: preset.maKH || '', required: true, options: [['', '— Chọn khách hàng —'], ...khs.map(k => [k.maKH, `${k.hoTen} (${k.maKH})`])] })}
        ${U.field('Loại nghiệp vụ', 'loaiNV', { value: preset.loaiNV || '', required: true, options: [['', '— Chọn loại —'], ...Object.keys(dm.LOAI_NV)] })}
      </div>
      <div class="form-row">
        ${U.field('Thời hạn xử lý', 'hanXuLy', { type: 'date', value: U.isoDate(han), required: true })}
        ${U.field('Mức độ ưu tiên', 'uuTien', { value: 'Trung bình', options: ['Cao', 'Trung bình', 'Thấp'] })}
      </div>
      ${U.field('Giá trị (VND / số tiền ngoại tệ, nếu có)', 'giaTri', { type: 'number', placeholder: 'vd: 500000000' })}
      ${U.field('Nội dung / yêu cầu của khách hàng', 'noiDung', { type: 'textarea', rows: 2 })}
      <div id="hsPreview" class="small muted"></div>`,
    onOk: async m => {
      try { const r = await API.createNghiepVu(U.formData(m)); onSaved && onSaved(r); return true; }
      catch (e) { U.showErrors(m, e.errors); U.toast(e.message, 'err'); return false; }
    }
  });
  const sel = m.querySelector('[name=loaiNV]');
  const preview = () => {
    const c = dm.LOAI_NV[sel.value];
    m.querySelector('#hsPreview').innerHTML = c ? `<b>Hồ sơ cần thu thập:</b> ${c.hoSo.join(' · ')}${c.canPheDuyet ? '<br>Nghiệp vụ này cần qua bước <b>Chờ phê duyệt</b>.' : ''}` : '';
  };
  sel.addEventListener('change', preview); preview();
}
