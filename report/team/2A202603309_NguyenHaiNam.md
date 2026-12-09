# Báo cáo cá nhân · Day 23

- **MSSV:** 2A202603309
- **Họ và tên:** Nguyễn Hải Nam
- **Tên nhóm:** T050

## Phần việc và bằng chứng

- **Vai trò:** Người 2 — QC DMS (`TODO-3`, `TODO-4`).
- **Module & kiểm thử đã viết:**
  - [src/qc_dms.py](../../src/qc_dms.py): cài đặt đầy đủ `gia_tri_khong_hop_le`, `chong_lan`, `su_kien_vs_frame`, `frame_thieu_su_kien` (`TODO-3`) và `ear_vs_nhan` dùng trung vị EAR lúc mở theo từng clip cho riêng từng mắt (`TODO-4`).
  - [tests/test_qc_dms.py](../../tests/test_qc_dms.py): kiểm thử đơn vị cho sai cố ý, clip hợp lệ, trường hợp người đeo kính không bị cờ nhầm và đối chiếu trên lô luyện `luyen/CAB-L01` (`0` cờ nhầm).
- **Xác nhận issue trên `lo/CAB-B01`:**
  - Hoàn thiện `11` issue DMS (`D-001`–`D-011`) trong [ket-qua/issues_dms.csv](../../ket-qua/issues_dms.csv), kèm 5 ảnh kiểm tra bằng `src/xem.py` tại `ket-qua/issue/` (`xem_cab_1001_f250.png`, `xem_cab_1003_f160.png`, `xem_cab_1003_f250.png`, `xem_cab_1004_f100.png`, `xem_cab_1007_f190.png`).
  - Bàn giao hướng dẫn tích hợp tại [ket-qua/ban_giao_dms.md](../../ket-qua/ban_giao_dms.md) và ca sai/đúng AI tại [ket-qua/prompt_ai_dms.md](../../ket-qua/prompt_ai_dms.md).

## Điều rút ra

- **Một cờ cần kiểm tay kỹ (`D-004` · `cab_1003` frame `154-171` · `ear_vs_nhan`):** Khi chạy thuật toán EAR theo từng clip trên `cab_1003` (người đeo kính, trung vị EAR mở `0.215`, ngưỡng 45% = `0.097`), script gắn cờ đoạn `154-171` vì `earL` tụt xuống `0.03–0.06` trong khi `eye=open`. Khi mở ảnh `ket-qua/issue/xem_cab_1003_f160.png` kiểm tra trực tiếp, mắt phải vẫn mở bình thường (`earR=0.22`) còn bên tròng kính trái bị điểm lóa trắng làm landmark `mattrai` (14–21) bị kéo sát lại. Vì vậy kết luận xử lý là **giữ nguyên nhãn `eye=open`**, chỉ yêu cầu sửa tọa độ landmark Bài 3 ở đoạn `154-171` — minh họa rõ nguyên tắc "mỗi cờ là một câu hỏi, phải mở ảnh mới chốt".
