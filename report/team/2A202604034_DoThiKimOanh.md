# Báo cáo cá nhân · Day 23

- MSSV: **2A202604034**
- Họ và tên: **Đỗ Thị Kim Oanh**
- Tên nhóm: **T050**
- Vai trò: **Người 4 — OMS/Pose (TODO-6, TODO-7)**

## Phần việc và bằng chứng

- **Module:** [src/qc_oms_pose.py](../../src/qc_oms_pose.py), một hàm `kiem_tra(L)` trả cờ đúng 7 trường theo quy ước nhóm.
  - TODO-6 (Bài 2, mặt nạ dây an toàn): `thieu_mat_na`, `mat_na_phu_tay`, `mat_na_trung`. Mặt nạ nối với person qua `seat` cùng ảnh; polygon được raster bằng `PIL.ImageDraw` + `numpy` để kiểm cổ tay nằm trong pixel dây và tỉ lệ trùng > 30% mặt nạ nhỏ hơn.
  - TODO-7 (Bài 4, pose 17 điểm): `thieu_pose`, `pose_occ_out`, `pose_thieu_scope`, `pose_dao_lr`. Visible = có `x`, `occluded=0`, `outside=0`. Trái/phải chỉ kiểm vai (6/7) và hông (12/13), không kiểm cổ tay vì khoanh tay là hợp lệ.
- **Kiểm thử:** [tests/test_qc_oms_pose.py](../../tests/test_qc_oms_pose.py) gồm 5 bộ sai cố ý (ra đủ cờ đúng mã), 5 bộ đúng/hợp lệ (0 cờ), kiểm trên lô luyện và lô chấm.
- **Lô luyện CAB-L01:** module bắt 4/4 lỗi TODO-6/7 (`CAB-L01-021`, `022`, `023`, `025`), 0 cờ nhầm, không cờ ca khoanh tay `CAB-L01-024`. Kết hợp `oms_bai1_co_ban`: 7/7 lỗi OMS bắt buộc.
- **Lô chấm CAB-B01:** 7 cờ từ module + 3 cờ Bài 1 cơ bản = 10 cờ OMS mức cao. Em mở ảnh cả 10 bằng `src/xem.py` và ghi vào [ket-qua/issues_oms_pose.csv](../../ket-qua/issues_oms_pose.csv) (`O-001`…`O-010`, đều là lỗi thật), ảnh tại `ket-qua/issue/xem_oms_*.png`.
- **Bàn giao:** [ket-qua/ban_giao_oms_pose.md](../../ket-qua/ban_giao_oms_pose.md) (cách gọi module, bảng quy tắc) và [ket-qua/prompt_ai_oms_pose.md](../../ket-qua/prompt_ai_oms_pose.md) (prompt 4 phần, ca sai/ca đúng, chỗ sửa code AI).

## Điều rút ra

**Cờ cần kiểm tay: `thieu_mat_na` trên lô luyện.** Bản đầu chỉ so `seat` của person với `seat` của mặt nạ `diagonal` nên gắn 2 cờ nhầm. Mở ảnh mới thấy:

- Ảnh 3 `ann=19`: mặt nạ dây chéo #20 vẫn nằm trên người, nhưng người bị gán seat=S4 trong khi hông ở S5. Lỗi thật là **seat**, không phải thiếu mặt nạ.
- Ảnh 13 `ann=73`: cả vai và hông đều bị che (Occluded), không thể thấy dây. Lỗi thật là `belt=fastened` **không có căn cứ** (phải là `unknown`), cũng không phải thiếu mặt nạ.

Em sửa quy tắc: chỉ cờ `thieu_mat_na` khi ít nhất một vai Visible và không có mặt nạ chéo nào nằm trong box người. Kết quả lô luyện từ 2 cờ nhầm còn 0, không mất lỗi nào. Bài học: cùng một hiện tượng "không có mặt nạ" có thể do ba nguyên nhân khác nhau, nên cờ chỉ là câu hỏi và phải mở ảnh để chọn đúng mã lỗi và đúng việc cần sửa.

**Phần có thể bỏ lọt:** script không thấy mặt nạ vẽ lệch khỏi dây thật, dây bị tô thiếu một đoạn, hay pose đặt sai vị trí nhưng đúng thứ tự L/R. Các lỗi này cần người xem mẫu ảnh không bị cờ.
