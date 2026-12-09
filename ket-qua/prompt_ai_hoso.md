# Ca sai / ca đúng — phần Hồ sơ (Người 1) cho `prompt_ai.md`

**Prompt (mẫu 4 phần, chỉ dán tên cột, không dữ liệu thật):**
1. Dữ liệu vào: `hoso/manifest.csv` (file, person_id, source, consent_id), `hoso/phieu_dong_y.csv` (consent_id, person_id, 6 ô tick muc_dich…don_vi, nguoi_tick, trang_thai).
2. Quy tắc: chỉ clip `source=real` cần phiếu; consent_id phải có trong phiếu và cùng person_id; hợp lệ = đủ 6 ô = 1, `nguoi_tick=nguoi_tham_gia`, `trang_thai≠da_rut`.
3. Kết quả ra: list dict phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet.
4. Ràng buộc: chỉ thư viện chuẩn, mỗi quy tắc < 15 dòng, không đọc ảnh/video.

**Ca SAI (phải ra cờ)** — `cab_2214.mp4`, P026, consent C026: phiếu thiếu tick `rut_lai`.
Kết quả: cờ `phieu_khong_hop_le` (consent_id). Cũng bắt đúng: `cab_2042.mp4` (C021 đã rút), `cab_2094.mp4` (C001 thuộc P001, clip của P002 → `phieu_sai_nguoi`), `cab_2033.mp4` (consent_id trống → `thieu_phieu`). Test: `tests/test_qc_hoso.py::test_sai_cho_tung_loi` có 6 dòng sai cố ý → đúng 6 cờ.

**Ca ĐÚNG (không được ra cờ)** — `syn_0010.png`, source=synth, consent_id trống: synthetic không có người thật nên không cần phiếu. Cũng đúng: `cab_2019.mp4` ghi chú "GPS tắt khi thu" (không phải rò thông tin phiếu). Test: 0 cờ (`test_dung_khong_co`).

**Chỗ phải sửa code AI viết:** bản AI đầu tiên (a) báo `thieu_phieu` cho cả synthetic, (b) dừng ở cờ đầu tiên nên không phân biệt "không tồn tại" và "sai người", (c) chỉ kiểm `trang_thai` mà bỏ qua 6 ô tick và `nguoi_tick`. Đã sửa: lọc `source=real`, kiểm tuần tự theo `continue`, gộp 3 điều kiện thành `phieu_khong_hop_le`.
