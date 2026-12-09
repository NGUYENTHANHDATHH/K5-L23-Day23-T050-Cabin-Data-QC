# Bàn giao Người 1 (Hồ sơ) → Người 5

## Cách gọi `src/qc_hoso.py`

```python
from qc_hoso import kiem_tra          # trong src/, cùng thư mục với kiem_cabin.py
for d in kiem_tra(L):                 # L = nap_lo(lo)
    flag(**d)                         # d có đúng 7 trường: phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet
```

Trong `main()` của `kiem_cabin.py`: thay `hoso_thieu_phieu_co_ban`, `todo1_hoso_phieu`, `todo2_hoso_chia_tap_ma_tran` bằng một lệnh gọi `kiem_tra`.
**Phải bỏ `hoso_thieu_phieu_co_ban`**: bản starter gắn `thieu_phieu` cho cả ảnh synthetic (54 cờ nhầm trên CAB-B01) và trùng cờ với module này.
Chạy riêng: `python src/qc_hoso.py lo/CAB-B01`. Module không sửa `kiem_cabin.py`, `cabin_chuan.py`, không dùng biến toàn cục.

## Quy tắc đã xử lý

| quy_tac | Điều kiện | doi_tuong / vi_tri | muc |
| --- | --- | --- | --- |
| `thieu_phieu` | clip `source=real` và `consent_id` trống | tên file / `consent_id` | cao |
| `phieu_khong_ton_tai` | consent_id không có trong `phieu_dong_y.csv` | tên file / `consent_id` | cao |
| `phieu_sai_nguoi` | `person_id` của phiếu ≠ person_id của clip | tên file / `consent_id` | cao |
| `phieu_khong_hop_le` | thiếu tick 1 trong 6 ô, `nguoi_tick` ≠ `nguoi_tham_gia`, hoặc `trang_thai` ≠ `hieu_luc` (đã rút) | tên file / `consent_id` | cao |
| `synth_trong_test` | clip synthetic nằm tập `test` | tên file / `split` | cao |
| `ro_ri_nguoi` | cùng person_id (clip thật) có clip ở cả train và test | person_id / `split` | cao |
| `o_thieu` | ô (phụ kiện × light) có ít hơn `muc_tieu_moi_o` clip thật | `ma_tran` / `<phu_kien>\|<light>` | tb |

Synthetic (`source` khác `real`) được miễn phiếu. Mỗi file chỉ nhận một cờ phiếu (kiểm theo thứ tự thiếu → không tồn tại → sai người → không hợp lệ).

## Kết quả

- Lô luyện CAB-L01: 17 cờ, khớp đáp án hồ sơ (10 phiếu không hợp lệ gồm 6 clip P012 đã rút + 4 clip C015 thiếu `lien_he`, 1 thiếu phiếu, 2 synth trong test, 1 rò rỉ, 3 ô thiếu).
- Lô chấm CAB-B01: 24 cờ → [issues_hoso.csv](issues_hoso.csv) (`H-001`…`H-024`): 2 `thieu_phieu`, 14 `phieu_khong_hop_le`, 1 `phieu_sai_nguoi`, 3 `synth_trong_test`, 1 `ro_ri_nguoi`, 3 `o_thieu`.
- Cờ danh tính (`danh_tinh*`) không thuộc module này, vẫn do checker cơ bản/tùy chọn của người 5.
