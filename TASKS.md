# Phân công công việc nhóm (Group 03046 · `heheheheh` · Đề E)

> **Nguyên tắc phối hợp:** Chia **3 nhánh song song** trên Git để tránh xung đột file. Khóa bộ quy tắc trên tập `dev` trước khi chạy đánh giá trên tập `pool`; **tuyệt đối không** nhìn đáp án `expected` của `pool` rồi sửa ngược lại code cho đẹp số liệu.

## Danh sách thành viên

| Vai trò | MSSV - Họ và tên | GitHub Username | Nhánh làm việc chính |
| :--- | :--- | :--- | :--- |
| **Lead** | `2A202603046 - Vũ Văn Đằng` | `dawn2819` | `feat/tv2-pipeline-code` *(hoặc đổi vai trò với TV3 tùy thống nhất)* |
| **Thành viên 2 (Công việc 1)** | `2A202603096 - Đinh Hồng Hải` | `DHHai313` | `feat/tv1-data-manifest` |
| **Thành viên 3** | `[Điền MSSV - Họ tên]` | `[username]` | `feat/tv3-eval-report` |

*(Ghi chú: Cả nhóm thống nhất xem ai nhận vai trò 1/2/3 ở dưới rồi điền tên vào bảng trên và `README.md` trước khi bắt đầu).*

---

## Bước 0: Cả nhóm họp chốt chung (10–15 phút)
1. Chốt danh sách 2 thành viên còn lại và điền vào `README.md` + `TASKS.md`.
2. Đọc kỹ [configs/target_guideline.md](configs/target_guideline.md) để thống nhất quy tắc lớp đích (`person`, `car`) và cách xử lý ca biên (`IsGroupOf`, `IsDepiction`, `IsInside`, box chạm/lố biên).
3. Mời đủ thành viên làm Collaborator trên GitHub: **Settings → Collaborators → Add people**.

---

## Chi tiết công việc từng thành viên

### 1. Phụ trách Dữ liệu, Bản quyền & Chốt đáp án ca biên (`feat/tv1-data-manifest`)
- **Phạm vi sở hữu tệp:**
  - `data_manifest.csv`
  - `evidence/mapping.csv`
  - `data/selected/` (chỉ commit các ảnh đã kiểm `share_allowed=yes`)
  - File chốt `expected` cho ca biên (ví dụ `data/expected_edge_cases.csv` hoặc điền phần `expected` vào `evidence/annotations.csv`)
  - Mục **Dữ liệu và quyền sử dụng** trong `README.md`
- **Checklist hoàn thành:**
  - [x] Chạy `python src/fetch_openimages_sample.py` (hoặc script chọn mẫu) để lấy ~20–25 ảnh từ Open Images V7 Validation.
  - [x] Tách `role=dev` (khoảng 6–8 ảnh) và `role=pool` (khoảng 12–17 ảnh) sao cho **không có cùng `group_id` (`Author`) xuất hiện ở cả hai tập**.
  - [x] Kiểm tra kỹ giấy phép từng ảnh (`CC BY 2.0`), điền đủ `data_manifest.csv` (lưu ý `group_id` trong manifest là mã tác giả/cảnh, không phải `03046`).
  - [x] Điền đầy đủ `evidence/mapping.csv` (ít nhất 2 lớp đích: `person`, `car` + các lớp `review`/`blocked`).
  - [x] Chốt trước đáp án `method=expected` và `case_tag` cho tối thiểu 10–15 ca biên trên `pool` (độc lập trước khi chạy `proposed`).
  - [x] Viết mục **Dữ liệu và quyền sử dụng** trong `README.md`.

---

### 2. Phụ trách Pipeline Code, Vẽ ảnh Overlay & Ablation (`feat/tv2-pipeline-code`)
- **Phạm vi sở hữu tệp:**
  - `src/convert_labels.py`
  - `tests/` (bổ sung unit tests cho `baseline`, `proposed`, kiểm tra biên)
  - `outputs/overlays/` (ảnh chồng box so sánh trước/sau)
  - Phần `baseline` và `proposed` trong `evidence/annotations.csv`
  - Mục **Cài đặt và chạy lại** trong `README.md`
- **Checklist hoàn thành:**
  - [x] Hoàn thiện `run_baseline` trong `src/convert_labels.py` (chỉ đổi tên lớp ngây thơ).
  - [x] Phát triển và tinh chỉnh `run_proposed` **chỉ trên tập `dev`** (quy đổi normalized `[0,1]` $\rightarrow$ `xyxy_pixel`, kiểm tra `Rotation`, cắt/chặn box ngoài khung `[0, W] x [0, H]`, tách `IsGroupOf`/`IsDepiction`/`IsInside` thành `review`/`blocked` + `ignore=true`).
  - [x] Khóa code và chạy **1 lần** trên tập `pool` để xuất `evidence/annotations.csv` (ghép cùng `expected` của TV1).
  - [x] Chạy **Thử thách bổ sung (Ablation Study):** so sánh `baseline`, `only_semantic`, `only_geometry`, `proposed` và thử `tolerance_px` (`0px` vs `2px`) trên `dev`, xuất `evidence/ablation_summary.csv`.
  - [x] Sinh 3–5 ảnh chồng box trong `outputs/overlays/` (chỉ dùng ảnh `share_allowed=yes`).
  - [x] Chạy `python src/validate_submission.py` và `pytest` đảm bảo pass 100%, viết mục **Cài đặt và chạy lại**.

---

### 3. Phụ trách Nghiên cứu, Đối chứng, Phân tích lỗi & Đóng gói (`feat/tv3-eval-report`)
- **Phạm vi sở hữu tệp:**
  - `submission.json` (cập nhật `status="completed"` và các trường `protocol` cuối cùng)
  - Mục **Vấn đề và nghiên cứu**, **Đối chứng và kết quả**, **Phân tích lỗi và bước tiếp theo**, **Thử thách bổ sung**, **Demo và đóng góp** trong `README.md`
- **Checklist hoàn thành:**
  - [ ] Đọc và trích dẫn ít nhất 1 tài liệu kỹ thuật đáng tin cậy (ví dụ: Open Images V4/V7 *Kuznetsova et al., 2020*, COCO *Lin et al., 2014*, hoặc PASCAL VOC *Everingham et al., 2015*) để giải thích giả thuyết & quy chuẩn nhãn.
  - [ ] Tính toàn bộ chỉ số đối chứng có **tử số và mẫu số** (số ca `converted`/`review`/`blocked`, lỗi hình học bắt được, tỷ lệ ca biên khớp `expected` của `baseline` vs `proposed`).
  - [ ] Chọn và phân tích sâu ít nhất **1 ca đúng** và **1 ca sai / giới hạn** của `proposed` (kèm ảnh minh họa trong `outputs/overlays/`).
  - [ ] Hoàn thiện bảng **Thử thách bổ sung** từ kết quả ablation của TV2.
  - [ ] Rà soát chéo toàn bộ tệp nộp theo rubric chấm điểm, đổi `status` $\rightarrow$ `"completed"` trong `submission.json`, chốt bản nộp trên nhánh `main`.

---

## Lộ trình ghép nhánh (tránh xung đột file)
1. **Lượt 1:** TV1 tạo & push `data_manifest.csv`, `evidence/mapping.csv`, `data/selected/` và file mẫu `dev`/`pool` $\rightarrow$ merge vào `main`.
2. **Lượt 2:** TV2 pull `main`, hoàn thiện code trên nhánh `feat/tv2-pipeline-code`, chạy sinh `evidence/annotations.csv`, `evidence/ablation_summary.csv`, `outputs/overlays/` $\rightarrow$ merge vào `main`.
3. **Lượt 3:** TV3 pull `main`, chạy lại xác minh, điền báo cáo đầy đủ vào `README.md` và `submission.json` $\rightarrow$ merge vào `main` và chốt link nộp bài.
