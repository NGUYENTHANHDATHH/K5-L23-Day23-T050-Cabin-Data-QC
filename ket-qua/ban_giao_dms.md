# Bàn giao Người 2 (DMS) → Người 5

## Cách gọi `src/qc_dms.py`

```python
from qc_dms import kiem_tra           # trong src/, cùng thư mục với kiem_cabin.py
for d in kiem_tra(L):                 # L = nap_lo(lo)
    flag(**d)                         # d có đúng 7 trường: phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet
```

Trong `main()` của `kiem_cabin.py`: giữ nguyên `dms_bang_su_kien` (bắt `end_nho_hon_start` và `su_kien_qua_ngan`), thay `todo3_dms_su_kien_vs_frame` và `todo4_dms_ear` bằng lời gọi `kiem_tra(L)` từ `qc_dms`.
Chạy riêng: `python src/qc_dms.py lo/CAB-B01`. Module không sửa `kiem_cabin.py`, `cabin_chuan.py`, không dùng biến toàn cục.

## Quy tắc đã xử lý

| quy_tac | Điều kiện | doi_tuong / vi_tri | muc |
| --- | --- | --- | --- |
| `gia_tri_khong_hop_le` | Nhãn `eye`, `mouth`, `head`, `gaze` ngoài `GIA_TRI` | `clip` / `start-end` | cao |
| `chong_lan` | Hai sự kiện cùng loại có khoảng `start-end` giao nhau | `clip` / `start-end` | cao |
| `su_kien_vs_frame` | `eyes_closed` chứa `eye=open`, hoặc `yawn`/`phone` có < 50% frame đúng nhãn (bỏ qua sự kiện quá ngắn) | `clip` / `start-end` | cao |
| `frame_thieu_su_kien` | Đoạn `eye=closed` ≥ 16, `mouth=yawn` ≥ 30, `gaze=phone` ≥ 30 thiếu sự kiện cùng loại phủ ≥ 50% | `clip` / `start-end` | cao |
| `ear_vs_nhan` | Đoạn ≥ 5 frame `eye=open` mà EAR (`mattrai` hoặc `matphai`) < 45% trung vị EAR lúc mở của chính clip | `clip` / `start-end` | cao |

## Kết quả

- Lô luyện `luyen/CAB-L01`: kết hợp `dms_bang_su_kien` + `qc_dms.kiem_tra` bắt đủ các lỗi DMS bắt buộc (`CAB-L01-001`, `003`, `006`, `009`, `010`), `0` cờ nhầm trên các clip đúng/bẫy đeo kính (`cab_9002`).
- Lô chấm `lo/CAB-B01`: `9` cờ từ `qc_dms.py` (`1 gia_tri_khong_hop_le`, `1 chong_lan`, `3 su_kien_vs_frame`, `2 frame_thieu_su_kien`, `2 ear_vs_nhan`) + `2` cờ từ `dms_bang_su_kien` (`end_nho_hon_start` ở `cab_1002`, `su_kien_qua_ngan` ở `cab_1005`) → tổng `11` issue đã mở ảnh xác nhận tại [issues_dms.csv](issues_dms.csv) (`D-001`–`D-011`) kèm ảnh tại `ket-qua/issue/`.
