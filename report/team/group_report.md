# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: Nguyễn Thành Đạt (Người 5) · Ngày: 2026-12-10 · Guideline: Day 21 DMS; Day 22 OMS/Pose; quy ước trong `README.md`.

## 1. Máy quét gì

Checker chạy bằng `python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv`.

| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---:|---:|---:|
| Hồ sơ (manifest, phiếu, chia tập, ma trận, rà tên/ghi chú) | 354 dòng manifest | 27 | 24 |
| DMS (frame, sự kiện, landmark) | 8 clip / 2.880 frame | 15 | 15 |
| OMS (Bài 1, mask, pose) | 40 ảnh / 264 annotation | 10 | 10 |
| **Tổng** |  | **52** | **49** |

Ba cờ mức `tb` là các ô ma trận thiếu mục tiêu. Báo cáo và danh sách issue tổng nằm ở `ket-qua/report_CAB-B01.csv` và `ket-qua/issue_list.csv`.

## 2. Người xem gì

- Nhóm đã xác nhận và ghi 49 issue vào `issue_list.csv`: 24 hồ sơ, 11 DMS, 4 Facial Landmark, 10 OMS/Pose. Bằng chứng bảng/khóa dòng được ghi cho hồ sơ; ảnh đại diện cho DMS/OMS nằm trong `ket-qua/issue/`.
- 10/10 cờ OMS mức cao có issue tương ứng và đã được người phụ trách OMS mở ảnh xác nhận. Các issue DMS/landmark có clip/frame và bằng chứng; hồ sơ đối chiếu theo file, mã phiếu, person hoặc ô ma trận.
- 49/52 cờ có issue đã ghi nhận, precision đối chiếu hồ sơ là **94,2%**. Ba cờ còn lại đều là `danh_tinh` từ checker cơ bản (`cab_2019.mp4`, `Nguyen_Van_An_ngap.mp4`, `cab_2252.mp4`), cần rà lại file/ghi chú trước khi chốt.
- Mẫu kiểm tay ngoài các cờ: chưa thực hiện; chưa có ước lượng lỗi lọt từ mẫu này.

## 3. Rủi ro đã biết

- Quy tắc danh tính nền dò chuỗi tên/GPS đơn giản nên có thể báo nhầm; ba cờ đang chờ rà soát.
- Script không thể xác nhận bằng mắt vị trí landmark/mask, box lỏng, nhãn đúng ngữ cảnh, hay thông tin đồng ý ngoài bảng. Cần mở ảnh/clip và rà metadata ngoài cờ.
- Ma trận thiếu mục tiêu chỉ là cảnh báo độ phủ dữ liệu, không tự kết luận một bản ghi là lỗi.

## 4. Quyết định lô: Hold

- **Quyết định:** Hold cho tới khi người phụ trách xử lý các lỗi phiếu đồng ý/ chia tập đã xác nhận và rà lại ba cờ danh tính.
- **Lý do:** danh sách có lỗi phiếu thật đã rút/thiếu/sai người (H-001–H-017), synthetic trong test (H-018–H-020), rò rỉ người giữa tập (H-021), ma trận thiếu mục tiêu (H-022–H-024), cùng lỗi nhãn DMS/landmark/OMS đã xác nhận (D-001–D-011, F-001–F-004, O-001–O-010).
- **Trước khi gửi khách:** xử lý các issue `loi_that` theo từng người phụ trách; xác nhận/đóng ba cờ `danh_tinh`; chạy lại checker và cập nhật report cùng issue list. Không dùng các cờ máy như kết luận sửa dữ liệu nếu chưa kiểm bằng chứng.
