# Báo cáo cá nhân · Day 23

- **MSSV:** 2A202604061
- **Họ và tên:** Đỗ Anh Hoàng
- **Tên nhóm:** T050
- **Vai trò:** Người 1 — Hồ sơ (TODO-1, TODO-2)

## Phần việc và bằng chứng

- Hoàn thiện module `src/qc_hoso.py` với hàm `kiem_tra(L)`, trả cờ theo cấu trúc thống nhất của nhóm.
- TODO-1 kiểm phiếu cho clip thật: phiếu thiếu/không tồn tại/sai người/không hợp lệ; phiếu không hợp lệ gồm thiếu 6 ô tick, sai người tick hoặc trạng thái không còn hiệu lực. Clip synthetic không cần phiếu.
- TODO-2 kiểm synthetic trong tập test, rò rỉ `person_id` giữa train/test và độ phủ ma trận phụ kiện × điều kiện sáng.
- Ghi 24 issue hồ sơ đã xác nhận trong `ket-qua/issues_hoso.csv`, từ H-001 đến H-024, kèm bảng, khóa dòng, cột và bằng chứng.
- Bàn giao cách gọi module và các quy tắc trong `ket-qua/ban_giao_hoso.md`; ca sai/đúng được đưa vào `ket-qua/prompt_ai_hoso.md` và prompt tổng.

## Kết quả và điều rút ra

Theo kết quả bàn giao module, CAB-L01 có 17 cờ khớp đáp án hồ sơ; CAB-B01 có 24 cờ: 2 `thieu_phieu`, 14 `phieu_khong_hop_le`, 1 `phieu_sai_nguoi`, 3 `synth_trong_test`, 1 `ro_ri_nguoi`, 3 `o_thieu`.

Một ca đúng cần giữ là ảnh synthetic không có `consent_id`: không được báo `thieu_phieu`, vì phiếu chỉ áp dụng cho clip thật. Một giới hạn là kiểm tra hồ sơ không tự xác nhận được giấy đồng ý ngoài các bảng đã nạp; những trường hợp thiếu hoặc sai phải được người phụ trách xử lý trước khi phát hành lô.
