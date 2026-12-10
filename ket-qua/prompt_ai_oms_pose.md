# Ca sai / ca đúng — phần OMS/Pose (Người 4) cho `prompt_ai.md`

**Prompt (mẫu 4 phần, chỉ dán tên cột, không ảnh):**
1. Dữ liệu vào: `oms/instances_default.json` (COCO 1.0: annotations có `id, image_id, category_id, bbox, segmentation, attributes`; category `person` có attributes `seat, age, belt`; `seatbelt` có `part` = diagonal|lap và `seat`), `oms/pose_points.csv` (image_id, person_ann_id, point 1–17, x, y, occluded, outside, scope). Ảnh 1280×800.
2. Quy tắc (chép từ guideline Day 22 + docstring TODO-6/7):
   - person `belt=fastened` mà ghế không có mặt nạ `part=diagonal` → `thieu_mat_na`;
   - cổ tay 10/11 Visible nằm trong pixel mặt nạ dây chéo → `mat_na_phu_tay` (chỉ tô pixel nhìn thấy);
   - hai mặt nạ trùng > 30% diện tích mặt nạ nhỏ hơn → `mat_na_trung`;
   - person không có pose → `thieu_pose`; điểm vừa occluded vừa outside → `pose_occ_out`;
   - < 6 điểm Visible (còn mốc đầu 1–5) mà scope ≠ `UNCERTAIN_SCOPE` → `pose_thieu_scope`;
   - L = trái ảnh = số lẻ: `x(7) < x(6)` và `x(13) < x(12)`, sai → `pose_dao_lr`. KHÔNG kiểm cổ tay (khoanh tay hợp lệ).
3. Kết quả ra: list dict `phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet`; `vi_tri = "ann=<id>[;<id>]"`.
4. Ràng buộc: chỉ `numpy` + `PIL.ImageDraw.polygon` để raster mặt nạ, không đọc ảnh jpg; mỗi quy tắc < 15 dòng.

**Ca SAI (phải ra cờ)** — ảnh 21, `ann=146;145`: mặt nạ dây chéo S1 tô liền qua bàn tay phải của tài xế (cổ tay 10 Visible nằm trong mặt nạ).
- Kết quả: cờ `mat_na_phu_tay`. Cũng bắt: ảnh 17 `ann=117` (`thieu_mat_na`), 19 `ann=131;132` (`mat_na_trung`, vẽ lặp lap S1), 23 `ann=160` (`pose_dao_lr`), 28 `ann=194` (`pose_thieu_scope`). Test `tests/test_qc_oms_pose.py::SaiCoY`: 5 bộ sai cố ý → đủ cờ đúng mã.

**Ca ĐÚNG (không được ra cờ)** — lô luyện ảnh 11 `ann=63` (`CAB-L01-024`): người khoanh tay, cổ tay 10 ở bên trái ảnh, cổ tay 11 ở bên phải — hợp lệ vì cổ tay đi theo vai cùng tay.
- Kết quả: 0 cờ `pose_dao_lr` (chỉ kiểm vai và hông). Cũng 0 cờ: cổ tay Occluded trên dây, scope đã ghi `UNCERTAIN_SCOPE`, box trẻ `can_review=true`. Test `DungHopLe`: 5 bộ đúng → 0 cờ.

**Chỗ phải sửa code AI viết:** bản đầu (a) kiểm L/R cho cả 8 cặp điểm → sẽ cờ nhầm ca khoanh tay; (b) `thieu_mat_na` chỉ so `seat` nên cờ nhầm 2 ca trên lô luyện: ảnh 3 `ann=19` (mặt nạ chéo có nhưng seat người gán sai — thực ra là `seat_theo_dau`) và ảnh 13 `ann=73` (ngực bị che, không thấy dây — thực ra là `belt_doan`). Đã sửa: chỉ kiểm vai/hông; `thieu_mat_na` yêu cầu vai Visible và không có mặt nạ chéo nào nằm trong box người. Lô luyện từ 2 cờ nhầm → 0.
