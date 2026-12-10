# Bàn giao Người 4 (OMS/Pose) → Người 5

## Cách gọi `src/qc_oms_pose.py`

```python
from qc_oms_pose import kiem_tra      # trong src/, cùng thư mục với kiem_cabin.py
for d in kiem_tra(L):                 # L = nap_lo(lo)
    flag(**d)                         # d có đúng 7 trường: phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet
```

Trong `main()` của `kiem_cabin.py`: **giữ nguyên `oms_bai1_co_ban`** (bắt `trung_ghe`, `tre_ghe_lai`, `thieu_thuoc_tinh`), thay `todo6_bai2_mat_na` và `todo7_bai4_pose` bằng lời gọi `kiem_tra(L)` từ `qc_oms_pose`.
Chạy riêng: `python src/qc_oms_pose.py lo/CAB-B01`. Cần `numpy` và `Pillow` (đã có trong `requirements.txt`). Module không sửa `kiem_cabin.py`, `cabin_chuan.py`, không dùng biến toàn cục.

## Quy tắc đã xử lý

| quy_tac | Điều kiện | doi_tuong / vi_tri | muc |
| --- | --- | --- | --- |
| `thieu_mat_na` | person `belt=fastened`, ít nhất một vai (6/7) Visible, ghế không có mặt nạ `part=diagonal` và không có mặt nạ chéo nào nằm trong box người | image_id / `ann=<person>` | cao |
| `mat_na_phu_tay` | cổ tay 10/11 **Visible** nằm trong pixel mặt nạ dây chéo cùng ghế | image_id / `ann=<mask>;<person>` | cao |
| `mat_na_trung` | hai mặt nạ seatbelt cùng ảnh trùng > 30% diện tích mặt nạ nhỏ hơn (raster bằng PIL + numpy) | image_id / `ann=<a>;<b>` | cao |
| `thieu_pose` | person không có dòng nào trong `pose_points.csv` | image_id / `ann=<person>` | cao |
| `pose_occ_out` | điểm vừa `occluded=1` vừa `outside=1` | image_id / `ann=<person>` | cao |
| `pose_thieu_scope` | < 6 điểm Visible, còn mốc đầu 1–5, scope khác `UNCERTAIN_SCOPE` | image_id / `ann=<person>` | cao |
| `pose_dao_lr` | `x(7) >= x(6)` hoặc `x(13) >= x(12)` (L = số lẻ = trái ảnh). **Không** kiểm cổ tay | image_id / `ann=<person>` | cao |

Không cờ `can_review=true` của box trẻ (hàng chờ, không phải lỗi).
Hai ca cố ý bỏ qua ở `thieu_mat_na` (rút ra từ lô luyện): vai bị che hết (đó là `belt_khong_can_cu`, quy tắc tùy chọn) và mặt nạ chéo có nhưng gán seat khác (đó là lỗi seat).

## Kết quả

- Lô luyện CAB-L01: module bắt 4/4 lỗi OMS TODO-6/7 (`CAB-L01-021`, `022`, `023`, `025`), 0 cờ nhầm, không cờ ca khoanh tay hợp lệ `CAB-L01-024`. Kèm `oms_bai1_co_ban`: 7/7 lỗi OMS bắt buộc.
- Lô chấm CAB-B01: 7 cờ từ module + 3 cờ từ `oms_bai1_co_ban` = 10 cờ OMS mức cao, **đã mở ảnh xác nhận cả 10** → [issues_oms_pose.csv](issues_oms_pose.csv) (`O-001`…`O-010`), ảnh tại `ket-qua/issue/xem_oms_*.png`.
- Test: `tests/test_qc_oms_pose.py` (5 ca sai, 5 ca đúng, lô luyện, lô chấm).
