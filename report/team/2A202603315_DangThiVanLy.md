# Báo cáo cá nhân · Day 23

- MSSV: **2A202603315**
- Họ và tên: **Đặng Thị Vân Ly**
- Tên nhóm: **T050**
- Vai trò: **Người 3 — Điểm mặt, TODO-5**

## Phần việc và bằng chứng

Em phụ trách kiểm tra cấu trúc Facial Landmark 50 trong dữ liệu DMS của lô cabin.

Các file đã thực hiện:

- `src/qc_face.py`
- `ket-qua/issues_face.csv`

Các quy tắc đã triển khai:

1. `trung_point_id`: phát hiện một `point_id` xuất hiện nhiều lần trong cùng clip/frame.
2. `thieu_skeleton`: phát hiện thiếu hoàn toàn một skeleton của khuôn mặt.
3. `occ_va_out`: phát hiện điểm đồng thời có `occluded=1` và `outside=1`.
4. `dao_trai_phai`: kiểm tra thứ tự trái/phải theo vị trí trên ảnh bằng trung bình tọa độ `x`.

Kết quả kiểm tra lô luyện:

- `cab_9002`, frame `160-190`: `dao_trai_phai`.
- `cab_9003`, frame `40-49`: `trung_point_id`.
- `cab_9003`, frame `300-310`: `occ_va_out`.

Kết quả kiểm tra lô CAB-B01:

- `cab_1002`, frame `30-60`: `dao_trai_phai`.
- `cab_1005`, frame `200-209`: `trung_point_id`.
- `cab_1006`, frame `20-80`: `thieu_skeleton`, thiếu `longmayphai`.
- `cab_1006`, frame `220-230`: `occ_va_out`, point `27`.

Em đã mở các frame đại diện bằng `src/xem.py` để xác nhận cờ trước khi ghi vào `issues_face.csv`.

## Điều rút ra

Điểm dễ sai nhất là trái/phải phải tính theo vị trí trên ảnh, không tính theo trái/phải của người trong ảnh. Ngoài ra, `outside=1` hoặc `occluded=1` riêng lẻ chưa đủ để kết luận lỗi; chỉ báo lỗi `occ_va_out` khi cả hai trạng thái cùng bằng `1`.

Em cũng học được cách gom các frame liên tiếp thành một khoảng, tránh tạo quá nhiều cờ trùng cho cùng một lỗi.

## Tình trạng bàn giao

Module và CSV issue riêng đã hoàn thành, sẵn sàng bàn giao cho Người 5 để tích hợp vào checker tổng. Report tổng hiện cần được chạy lại sau khi Người 5 tích hợp `qc_face.py`.

## Việc cần hoàn thành trước Day 24

- Điền MSSV và họ tên vào báo cáo này.
- Gửi `src/qc_face.py` và `ket-qua/issues_face.csv` cho Người 5.
- Kiểm tra report tổng sau khi tích hợp.
- Hoàn thành và nộp riêng Ô 5 theo hướng dẫn LMS.
