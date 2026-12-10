# Prompt AI và ca kiểm chứng — nhóm T050

Các prompt dưới đây chỉ mô tả tên bảng, cột và quy tắc; không gửi ảnh hoặc video vào AI. Checker tổng chạy trên `lo/CAB-B01` ngày 2026-12-10 tạo 52 cờ. Các ca sai trong `issue_list.csv` là các issue nhóm đã xác nhận; các ca đúng là tình huống hợp lệ được ghi trong bàn giao/test của module.

## Prompt 1 — Hồ sơ (TODO-1, TODO-2)

1. **Dữ liệu vào:** `hoso/manifest.csv` (file, person_id, source, consent_id, light), `hoso/phieu_dong_y.csv` (consent_id, person_id, sáu ô tick, nguoi_tick, trang_thai), `hoso/chia_tap.csv`, `hoso/nguoi_tham_gia.csv`, `hoso/muc_tieu.json`.
2. **Quy tắc:** chỉ clip `source=real` cần phiếu; phiếu phải tồn tại, đúng người, đủ sáu tick, người tham gia tự tick và còn hiệu lực. Synthetic không nằm test; person không được ở train và test; ma trận đếm clip thật theo phụ kiện × điều kiện sáng.
3. **Đầu ra:** danh sách dict gồm `phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet`.
4. **Ràng buộc:** không đọc ảnh/video; giữ nguyên dữ liệu nguồn; mỗi clip chỉ nhận cờ phiếu đầu tiên theo thứ tự thiếu → không tồn tại → sai người → không hợp lệ.

## Prompt 2 — DMS và EAR (TODO-3, TODO-4)

1. **Dữ liệu vào:** `dms/frames.csv` (clip, frame, eye, mouth, head, gaze), `dms/events.csv` (row, clip, event, start, end), `dms/face_points.csv`; video 30 fps, start/end tính cả hai đầu.
2. **Quy tắc:** nhãn phải thuộc `GIA_TRI`; bắt sự kiện cùng loại chồng nhau; `eyes_closed` không chứa `eye=open`; yawn/phone phải khớp ít nhất 50% frame; đoạn closed/yawn/phone đủ ngưỡng phải có sự kiện phủ ít nhất 50%. Tính EAR riêng từng mắt, chuẩn là trung vị lúc `eye=open` của clip; cờ đoạn ít nhất 5 frame thấp hơn 45% chuẩn.
3. **Đầu ra:** danh sách dict 7 trường như trên.
4. **Ràng buộc:** chỉ dùng dữ liệu bảng và helper trong `cabin_chuan.py`; không đọc video/ảnh để tự kết luận.

## Prompt 3 — Facial Landmark 50 (TODO-5)

1. **Dữ liệu vào:** `dms/face_points.csv` (clip, frame, skeleton, point_id, x, y, occluded, outside) và `cabin_chuan.SKELETON`.
2. **Quy tắc:** trong từng clip/frame bắt point ID lặp, thiếu skeleton, `occluded=1` cùng `outside=1`, và thứ tự trái/phải theo ảnh: trung bình x của `mattrai` 14–21 và `longmaytrai` 0–4 phải nhỏ hơn phía phải 22–29 và 5–9. Gộp frame liên tiếp.
3. **Đầu ra:** danh sách dict 7 trường như trên, phần `dms`, bài `Bài 3`.
4. **Ràng buộc:** không sửa `kiem_cabin.py` hoặc `cabin_chuan.py`; không đọc ảnh/video; thiếu tọa độ thì bỏ qua so sánh trái/phải.

## Prompt 4 — OMS mặt nạ và pose (TODO-6, TODO-7)

1. **Dữ liệu vào:** COCO `oms/instances_default.json` (person, seatbelt, segmentation, attributes) và `oms/pose_points.csv` (person_ann_id, point, x, y, occluded, outside, scope).
2. **Quy tắc:** kiểm dây chéo còn thiếu khi `belt=fastened` và vai nhìn thấy; cổ tay Visible nằm trong pixel mặt nạ; mặt nạ trùng trên 30% diện tích mask nhỏ; pose thiếu; điểm vừa occluded vừa outside; dưới 6 điểm Visible có mốc đầu mà scope không phải `UNCERTAIN_SCOPE`; trái/phải chỉ kiểm vai 6/7 và hông 12/13. Không kiểm cổ tay trái/phải.
3. **Đầu ra:** danh sách dict 7 trường như trên; vị trí annotation có dạng `ann=<id>[;<id>]`.
4. **Ràng buộc:** raster polygon bằng PIL/numpy; không đọc ảnh JPG; không coi `can_review=true` của trẻ là lỗi.

## Ca SAI — phải tạo cờ

| # | Dữ liệu/điều kiện | Kết quả mong đợi | Đối chiếu |
|---|---|---|---|
| 1 | `cab_2033.mp4`, clip thật, `consent_id` trống | `thieu_phieu` | H-001 |
| 2 | `cab_1004`, sự kiện `eyes_closed` 70–109 chứa frame 92–109 gán `eye=open`; EAR cũng thấp ở đoạn 92–109 | `su_kien_vs_frame`, `ear_vs_nhan` | D-006, D-007 |
| 3 | `cab_1005`, frame 200–209 có `point_id=20` lặp | `trung_point_id` | F-002 |
| 4 | Ảnh 21, `ann=146;145`, cổ tay Visible nằm trong mask dây chéo | `mat_na_phu_tay` | O-006 |
| 5 | `syn_0001.png` là synthetic nhưng được chia vào `test` | `synth_trong_test` | H-018 |

## Ca ĐÚNG — không được tạo cờ tương ứng

| # | Dữ liệu/điều kiện | Kết quả mong đợi | Đối chiếu |
|---|---|---|---|
| 1 | Synthetic `syn_0010.png` không có phiếu đồng ý | Không có `thieu_phieu` | `test_dung_khong_co` trong kiểm tra hồ sơ |
| 2 | Clip người đeo kính `cab_9002`, EAR mở thấp nhưng ổn định theo clip | Không có `ear_vs_nhan` | Bàn giao DMS; kiểm tra clip hợp lệ |
| 3 | Một frame mặt có đủ skeleton, point ID duy nhất, trạng thái loại trừ nhau và trung bình x trái < phải | Không có cờ TODO-5 | Quy tắc hợp lệ của `qc_face.py` |
| 4 | Ảnh pose khoanh tay, cổ tay 10/11 bắt chéo nhưng vai/hông đúng thứ tự | Không có `pose_dao_lr` | `DungHopLe.test_2_khoanh_tay` |
| 5 | Phiếu của clip thật đủ 6 tick, đúng người tự tick và `hieu_luc` | Không có cờ phiếu | `test_dung_khong_co` trong kiểm tra hồ sơ |

## Kết quả và chỉnh sửa

Các module bàn giao có kiểm tra ca sai/đúng riêng theo tài liệu nhóm; checker tổng đã chạy trên CAB-B01 và sinh 52 cờ trong `report_CAB-B01.csv`. 49 issue đã xác nhận được ghép vào `issue_list.csv`; 3 cờ `danh_tinh` của checker nền (cab_2019.mp4, Nguyen_Van_An_ngap.mp4, cab_2252.mp4) cần người phụ trách xem lại tên file/ghi chú trước khi kết luận. Các chỉnh sửa tích hợp chính: bỏ checker thiếu phiếu cơ bản vì báo nhầm synthetic; gọi module hồ sơ, DMS, điểm mặt và OMS/Pose qua hợp đồng `kiem_tra(L)`; giữ các checker nền DMS/OMS và ghi cờ về cùng cấu trúc report.
