# Ca sai / ca đúng — phần DMS (Người 2) cho `prompt_ai.md`

**Prompt (mẫu 4 phần, chỉ dán tên cột, không ảnh/video thật):**
1. Dữ liệu vào: `dms/frames.csv` (clip, frame, eye, mouth, head, gaze), `dms/events.csv` (row, clip, event, start, end), `dms/face_points.csv` (clip, frame, point_id, x, y, occluded, outside; 30 fps; start/end tính cả hai đầu).
2. Quy tắc:
   - `TODO-3`: sự kiện `eyes_closed` không được chứa frame `eye=open`; sự kiện `yawn`/`phone` phải có ≥ 50% số frame tương ứng `mouth=yawn`/`gaze=phone`; đoạn `eye=closed` ≥ 16 frame, `mouth=yawn` ≥ 30, `gaze=phone` ≥ 30 phải có sự kiện cùng loại phủ ≥ 50%; bắt giá trị ngoài `GIA_TRI` và hai sự kiện cùng loại chồng nhau (bỏ qua sự kiện quá ngắn `< SO_FRAME_TOI_THIEU` khi đối chiếu `su_kien_vs_frame`).
   - `TODO-4`: tính EAR từng mắt (`ear_mat` cho `mattrai` 14–21 và `matphai` 22–29), lấy trung vị EAR lúc `eye=open` của chính clip đó làm chuẩn; cờ đoạn ≥ 5 frame `eye=open` mà EAR < 45% trung vị mở (xét riêng từng mắt).
3. Kết quả ra: list dict `phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet`.
4. Ràng buộc: chỉ dùng thư viện chuẩn (`math`, `statistics`, `collections`) + hàm tiện ích trong `cabin_chuan.py`; không đọc ảnh/video.

**Ca SAI (phải ra cờ)** — `cab_1004` (`92-109`): `frames.csv` gán `eye=open` trong khi sự kiện `eyes_closed` kéo dài `70-109` và EAR đo được ở hai mắt ~ `0.04–0.08` (< 45% trung vị mở của chính clip là `0.135`).
- Kết quả: ra đủ cờ `su_kien_vs_frame` (`70-109`) và `ear_vs_nhan` (`92-109`). Test `tests/test_qc_dms.py::test_todo3_bad_value_overlap_mismatch_and_missing_event` và `test_todo4_ear_per_clip_median_flags_closed_and_ignores_glasses` bắt đủ lỗi cố ý.

**Ca ĐÚNG (không được ra cờ)** — Clip người đeo kính có trung vị EAR lúc mở ~ `0.20–0.216` (`cab_9002` trên lô luyện, không có frame nào tụt dưới 45% trung vị mở `0.097`).
- Kết quả: `0` cờ `ear_vs_nhan` (tránh lỗi cờ nhầm cả clip như ngưỡng cố định `0.20`). Test `tests/test_qc_dms.py::test_todo3_valid_clip_produces_zero_flags` ra `0` cờ.

**Chỗ phải sửa code AI viết:** bản nháp đầu tiên (a) chạy `su_kien_vs_frame` trên cả sự kiện nhắm mắt 6 frame (`cab_9004` `48-53` trên lô luyện) khiến phát sinh 1 cờ nhầm trùng với `su_kien_qua_ngan`, và (b) nếu bỏ qua sự kiện bị gõ ngược `end < start` khi kiểm tra `frame_thieu_su_kien` thì sẽ tạo cờ thừa ở `cab_9003` (`100-239`). Đã sửa: bỏ qua sự kiện ngắn hơn `SO_FRAME_TOI_THIEU` ở bước đối chiếu `su_kien_vs_frame` và chuẩn hóa `(min(s,e), max(s,e))` khi kiểm độ phủ sự kiện.
