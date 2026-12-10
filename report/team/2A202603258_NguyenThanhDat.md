# Báo cáo cá nhân · Day 23

- **MSSV:** 2A202603258
- **Họ và tên:** Nguyễn Thành Đạt
- **Tên nhóm:** T050
- **Vai trò:** Người 5 — tích hợp checker và báo cáo nhóm

## Phần việc và bằng chứng

- Tích hợp `qc_hoso`, `qc_dms`, `qc_face`, `qc_oms_pose` vào `src/kiem_cabin.py` qua hợp đồng `kiem_tra(L)`; chuyển từng dict qua `flag(**result)`.
- Giữ checker cơ bản cho danh tính, sự kiện DMS và OMS Bài 1. Bỏ `hoso_thieu_phieu_co_ban` khỏi luồng chạy vì checker này gắn cờ nhầm synthetic.
- Chạy checker trên `lo/CAB-B01`: 52 cờ, gồm 27 hồ sơ, 15 DMS/Facial Landmark và 10 OMS/Pose; kết quả ở `ket-qua/report_CAB-B01.csv`.
- Ghép 49 issue của bốn phần vào `ket-qua/issue_list.csv`, giữ bằng chứng, quyết định, mã quy tắc và người xử lý từ CSV bàn giao. Toàn bộ 10 cờ OMS mức cao có issue tương ứng.
- Tổng hợp prompt cùng 5 ca sai/5 ca đúng tại `ket-qua/prompt_ai.md`; điền Ô 4 tại `report/team/group_report.md`.

## Kết quả và việc cần theo dõi

Có 49 cờ khớp issue đã xác nhận và ghi trong danh sách; ba cờ `danh_tinh` (cab_2019.mp4, Nguyen_Van_An_ngap.mp4, cab_2252.mp4) cần người phụ trách rà lại metadata. Nhóm chọn Hold tới khi xử lý lỗi phiếu, chia tập và xác nhận các cờ danh tính. Chưa có mẫu kiểm tay ngoài cờ nên chưa ước lượng lỗi lọt.

Đã sinh report theo lệnh trong `SUBMISSION.md`. Không chỉnh sửa các module thành viên. Các bài kiểm thử đơn vị không được chạy trong lần tích hợp này.
