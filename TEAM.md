# Nhóm Day 23 · Cabin Data QC

- Tên nhóm: T050
- Level/lớp: L2B
- URL fork public: https://github.com/NGUYENTHANHDATHH/K5-L23-Day23-T050-Cabin-Data-QC

## Thành viên và phân công

| MSSV        | Họ và tên        | Vai trò                            | Người kiểm chéo |
| ----------- | ---------------- | ---------------------------------- | --------------- |
|2A202604061  | Đỗ Anh Hoàng     | Người 1 — Hồ sơ                    | Người 2         |
| 2A202603309 | Nguyễn Hải Nam   | Người 2 — DMS sự kiện/EAR          | Người 3         |
|             |                  | Người 3 — Điểm mặt                 | Người 4         |
| 2A202604034 | Đỗ Thị Kim Oanh  | Người 4 — OMS/Pose                 | Người 1         |
| 2A202603258 | Nguyễn Thành Đạt | Người 5 — Tích hợp và báo cáo nhóm | Người 2         |

## TODO theo người

### Người 1 — Hồ sơ (TODO-1, TODO-2)

- [ ] Tạo `src/qc_hoso.py`; chỉ sửa module này, không sửa `src/kiem_cabin.py`.
- [ ] Hoàn thiện kiểm phiếu đồng ý: thiếu, không tồn tại, sai người, đã rút hoặc không hợp lệ.
- [ ] Kiểm tra synthetic trong tập test, rò rỉ người giữa các tập và ô ma trận còn thiếu.
- [ ] Trả cờ theo đúng cấu trúc thống nhất ở phần “Quy ước bàn giao”.
- [ ] Tạo `ket-qua/issues_hoso.csv`, ghi các issue đã xác nhận cùng bảng, khóa dòng, cột và bằng chứng.
- [ ] Gửi người 5 hướng dẫn gọi module và danh sách các quy tắc đã xử lý.
- [ ] Viết 1 ca sai và 1 ca đúng cho phần hồ sơ để nhóm đưa vào `ket-qua/prompt_ai.md`.

### Người 2 — DMS sự kiện/EAR (TODO-3, TODO-4)

- [x] Tạo `src/qc_dms.py`; chỉ sửa module này, không sửa `src/kiem_cabin.py`.
- [x] Đối chiếu hai chiều giữa sự kiện trong `events.csv` và nhãn frame; kiểm giá trị không hợp lệ, sự kiện thiếu và chồng lấn.
- [x] Tính EAR theo từng clip và đối chiếu với nhãn mắt; không dùng một ngưỡng chung cho mọi clip.
- [x] Trả cờ theo đúng cấu trúc thống nhất ở phần “Quy ước bàn giao”.
- [x] Tạo `ket-qua/issues_dms.csv`, ghi clip/frame hoặc khoảng frame, bằng chứng, quyết định và việc cần làm.
- [x] Gửi người 5 hướng dẫn gọi module và danh sách các quy tắc đã xử lý.
- [x] Viết 1 ca sai và 1 ca đúng cho phần DMS để nhóm đưa vào `ket-qua/prompt_ai.md`.

### Người 3 — Điểm mặt (TODO-5)

- [ ] Tạo `src/qc_face.py`; chỉ sửa module này, không sửa `src/kiem_cabin.py`.
- [ ] Kiểm đủ điểm cho từng clip/frame, trùng point ID, trạng thái occluded/outside và thứ tự trái/phải theo ảnh.
- [ ] Trả cờ theo đúng cấu trúc thống nhất ở phần “Quy ước bàn giao”.
- [ ] Tạo `ket-qua/issues_face.csv`, ghi clip/frame, bằng chứng, quyết định và việc cần làm.
- [ ] Gửi người 5 hướng dẫn gọi module và danh sách các quy tắc đã xử lý.
- [ ] Viết 1 ca sai và 1 ca đúng cho phần điểm mặt để nhóm đưa vào `ket-qua/prompt_ai.md`.

### Người 4 — OMS/Pose (TODO-6, TODO-7)

- [x] Tạo `src/qc_oms_pose.py`; chỉ sửa module này, không sửa `src/kiem_cabin.py`.
- [x] Kiểm mặt nạ seatbelt: thiếu, che tay hoặc trùng; dùng ảnh để xác nhận các cờ.
- [x] Kiểm pose: thiếu pose, thiếu scope, trạng thái occluded/outside và trái/phải theo ảnh.
- [x] Không coi `can_review=true` ở box trẻ là lỗi tự động; dùng sơ đồ ghế của chính lô để kiểm vị trí.
- [x] Trả cờ theo đúng cấu trúc thống nhất ở phần “Quy ước bàn giao”.
- [x] Tạo `ket-qua/issues_oms_pose.csv`; xác nhận và ghi đầy đủ mọi cờ OMS mức `cao` do checker phát hiện.
- [x] Gửi người 5 hướng dẫn gọi module và danh sách các quy tắc đã xử lý.
- [x] Viết 1 ca sai và 1 ca đúng cho phần OMS/Pose để nhóm đưa vào `ket-qua/prompt_ai.md`.

### Người 5 — Ghép, chạy lô và báo cáo nhóm

- [ ] Thống nhất sớm với người 1–4 cấu trúc hàm và cấu trúc cờ; không sửa module thành viên đang làm.
- [ ] Tạo hoặc cập nhật `src/kiem_cabin.py` để gọi bốn module khi mỗi module đã bàn giao.
- [ ] Giữ lại checker cơ bản, tích hợp TODO-1 đến TODO-7 và bảo đảm lệnh chạy theo hướng dẫn repo.
- [ ] Ghép các tệp issue riêng thành `ket-qua/issue_list.csv`; kiểm đủ trường, bằng chứng và ít nhất 20 issue đã xác nhận.
- [ ] Ghép 8 ca sai/đúng từ các thành viên và ghi prompt/kết quả vào `ket-qua/prompt_ai.md`.
- [ ] Chạy `python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv` sau khi nhận đủ module.
- [ ] Điền Ô 4 trong `report/team/group_report.md`: checker đã chạy, cách kiểm tay, phần có thể lọt và quyết định lô kèm mã issue.
- [ ] Cập nhật bảng người phụ trách/bằng chứng trong `TEAM.md`; rà danh sách tệp cần nộp theo `SUBMISSION.md`.

## Quy ước bàn giao để làm song song

- Người 1–4 làm trong bốn module riêng (`qc_hoso.py`, `qc_dms.py`, `qc_face.py`, `qc_oms_pose.py`) và bốn CSV issue riêng; không cùng sửa `src/kiem_cabin.py` hoặc tệp của nhau.
- Trước khi bắt đầu, nhóm thống nhất mỗi module có một hàm `kiem_tra(L)` và trả về danh sách cờ dạng dict với cùng các trường: `phan`, `doi_tuong`, `vi_tri`, `quy_tac`, `muc`, `bai`, `chi_tiet`. Người 5 chuyển các dict đó qua hàm `flag()` hiện có khi tích hợp.
- Nếu cần helper chung, báo người 5 trước; không tự sửa `src/cabin_chuan.py` để tránh xung đột.
- Mỗi issue phải nêu bằng chứng và kết luận sau khi xem dữ liệu/ảnh tương ứng; các CSV đầu ra được tách riêng đến lúc người 5 ghép.
- Bốn người phụ trách module tự kiểm chéo theo cặp trong bảng trên. Mỗi thành viên vẫn tự làm báo cáo cá nhân và tự nộp Ô 5 theo `SUBMISSION.md`.

## Theo dõi bàn giao

| Phần việc                | Người phụ trách | Bằng chứng/bàn giao                                 | Trạng thái |
| ------------------------ | --------------- | --------------------------------------------------- | ---------- |
| Hồ sơ: TODO-1, TODO-2    | Người 1         | `src/qc_hoso.py`, `ket-qua/issues_hoso.csv`         | Chưa làm   |
| DMS: TODO-3, TODO-4      | Người 2         | `src/qc_dms.py`, `ket-qua/issues_dms.csv`           | Đã bàn giao |
| Điểm mặt: TODO-5         | Người 3         | `src/qc_face.py`, `ket-qua/issues_face.csv`         | Chưa làm   |
| OMS/Pose: TODO-6, TODO-7 | Người 4         | `src/qc_oms_pose.py`, `ket-qua/issues_oms_pose.csv` | Đã bàn giao |
| Tích hợp, report, Ô 4    | Người 5         | report CSV, issue list, prompt AI, group report     | Chưa làm   |
