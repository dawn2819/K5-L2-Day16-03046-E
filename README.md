# Day 16 · Đề E · Chuyển nhãn từ nguồn ngoài

Chuyển nhãn sang quy tắc của bộ dữ liệu đích và kiểm tra cả hình học khung bao lẫn ý nghĩa nhãn. Đây là bài làm theo nhóm.

## Thông tin nhóm

- **Group ID:** `03046`
- **Tên nhóm:** `heheheheh`
- **Nhóm trưởng (Lead):** `2A202603046 - Vũ Văn Đằng`
- **Thành viên 2 (Công việc 1):** `2A202603096 - Đinh Hồng Hải` (`DHHai313`)
- **Thành viên 3:** `[Điền MSSV - Họ và tên]`
- **Kho lưu trữ (GitHub):** [dawn2819/K5-L2-Day16-03046-E](https://github.com/dawn2819/K5-L2-Day16-03046-E)

> **Tài liệu phối hợp nhóm (đọc trước khi commit):**
> - Phân công chi tiết 3 người & mốc bàn giao: [TASKS.md](TASKS.md)
> - Hướng dẫn Git (tạo nhánh, commit, push, PR) cho từng thành viên: [CONTRIBUTING.md](CONTRIBUTING.md)
> - Quy ước chuyển đổi nguồn $\rightarrow$ đích v1: [configs/target_guideline.md](configs/target_guideline.md)

---

## Cấu trúc thư mục repo

```text
K5-L2-Day16-03046-E/
├── README.md                    # Đề bài, thông tin nhóm & báo cáo nộp bài
├── TASKS.md                     # Bảng phân công chi tiết cho 3 thành viên
├── CONTRIBUTING.md              # Hướng dẫn Git branch/commit/push cho thành viên
├── submission.json              # Cấu hình protocol nộp bài (Day 16)
├── data_manifest.csv            # Kê khai nguồn ảnh, bản quyền, chia tập dev/pool
├── evidence/
│   ├── mapping.csv              # Bảng quy tắc ánh xạ lớp nguồn -> lớp đích
│   └── annotations.csv          # Kết quả đối chứng baseline / proposed / expected
├── configs/
│   └── target_guideline.md      # Quy chuẩn nhãn đích & quy tắc xử lý ca biên
├── data/
│   └── selected/                # Ảnh đã kiểm quyền (share_allowed=yes)
├── outputs/
│   └── overlays/                # Ảnh chồng box minh họa trước/sau khi chuyển
├── src/
│   ├── validate_submission.py   # Kiểm tra hợp lệ CSV/JSON trước khi commit/nộp
│   ├── fetch_openimages_sample.py # Tải mẫu & metadata Open Images (TV1)
│   └── convert_labels.py        # Pipeline baseline, proposed, ablation & vẽ box (TV2)
├── tests/
│   └── test_validation.py       # Unit tests kiểm tra định dạng & logic
├── requirements.txt             # Thư viện Python cố định phiên bản
└── .gitignore                   # Bỏ qua file thô dung lượng lớn & cache
```

---

## Nộp bài theo 4 bước

1. Sao chép cả thư mục mẫu của đề E. Giữ nguyên tên tệp và tiêu đề cột CSV.
2. Mở `submission.json`. Điền mã nhóm vào `group_id` và cấu hình thử nghiệm vào mục `protocol`. Giữ nguyên `schema` và `track`. Đổi `status` thành `completed` nếu đã hoàn thành, hoặc `partial` nếu nộp phần đã làm. Với bài chạy lỗi, ghi bước lỗi, log và hướng sửa trong báo cáo.
3. Điền `data_manifest.csv` và các bảng trong `evidence/` rồi lưu CSV dạng UTF-8. Hoàn thành phần **Khung báo cáo nộp bài** bên dưới.
4. Chuẩn bị một link repo hoặc notebook mà người chấm có quyền xem. Đặt README, JSON và CSV cùng bài nộp. Nếu dùng notebook, đính kèm hoặc liên kết tới các tệp minh chứng từ notebook. Xem thông báo của Lab Coach về kênh nộp, thời hạn và ai cần gửi link.

## Cách làm và ghi kết quả

- Chọn ít nhất **2 lớp đích**. Trong `evidence/mapping.csv`, ghi lớp nguồn, lớp đích, quy tắc và phiên bản. `action` là `converted` (đã chuyển), `blocked` (bị chặn) hoặc `review` (cần xem xét).
- Trong `evidence/annotations.csv`, mỗi `annotation_id` có một dòng `method=baseline` (chỉ đổi tên lớp) và một dòng `method=proposed` (cách của nhóm). Với ca biên, thêm dòng `method=expected` cùng ID và điền `case_tag`. Giữ nguyên `sample_id`, lớp nguồn, chiều rộng và chiều cao giữa các dòng của cùng một nhãn. Cột `status` dùng ba giá trị như `action`.
- Nhập `x1,y1,x2,y2` theo pixel (trái, trên, phải, dưới) cho mọi box có tọa độ. Nếu `status=converted` và `ignore=false`, điền đủ cả bốn tọa độ. Với vùng bỏ qua, đặt `ignore=true` và giữ tọa độ khi có. Khi không có box áp dụng, để trống cả bốn ô và ghi lý do. Giữ trạng thái cần xem xét cho nhãn chưa rõ.
- Ghi dung sai pixel nếu dùng. Báo các trạng thái chuyển nhãn, lỗi box, tỷ lệ ca biên khớp kết quả kỳ vọng và ví dụ sai. Kèm ảnh chồng box được phép chia sẻ.

## Các cột dễ nhầm

| Trường | Cách điền |
| --- | --- |
| `group_id` | Trong `submission.json` là mã **nhóm học viên** (`03046`). Trong `data_manifest.csv` là mã **cảnh, chuyến, phiên thu hoặc người tham gia** dùng để gom mẫu liên quan. Dùng `unknown` khi chưa xác định. |
| `sample_id`, `source_item_id` | `sample_id` là mã nhóm đặt để nối manifest với các bảng minh chứng. `source_item_id` là mã mẫu tại nguồn. |
| `role` | `train` = huấn luyện, `dev` = phát triển, `pool` = kho ứng viên hoặc nguồn đang phân tích, `test` = kiểm tra độc lập, `excluded` = loại khỏi thử nghiệm. Tách các nhóm mẫu liên quan khi chúng thuộc những tập cần độc lập. |
| Quyền sử dụng | Ghi nguồn, URL, giấy phép hoặc điều khoản dùng, mục đích dùng, ngày và người kiểm quyền. `rights_status` dùng `allowed`, `review` hoặc `blocked`. `share_allowed` dùng `yes`, `no` hoặc `review`. Đưa mẫu chưa rõ quyền dùng vào `excluded`. Chỉ chia sẻ tư liệu gốc khi có quyền chia sẻ. |
| `seed` | `seed` là số nguyên để có thể lặp lại lựa chọn ngẫu nhiên. Dùng `null` cho cách chạy tất định. Các cờ trong CSV dùng `true` hoặc `false`. |

---

## Khung báo cáo nộp bài

Điền nội dung thật dưới từng mục sau trước khi đổi `status` trong `submission.json` thành `completed`.

### Vấn đề và nghiên cứu

[TV3 điền: Nêu phạm vi chuyển nhãn (Open Images V7 Validation -> chuẩn đích `person`/`car` dạng `xyxy_pixel`), giả thuyết rõ ràng, trích dẫn ít nhất 1 tài liệu kỹ thuật đáng tin cậy đã đọc (ví dụ Open Images Kuznetsova et al., COCO Lin et al., PASCAL VOC Everingham et al.) và giải thích lý do chọn quy tắc.]

### Dữ liệu và quyền sử dụng

1. **Nguồn dữ liệu và lý do lựa chọn**
   - Nhóm sử dụng tập con lấy từ **Open Images Dataset V7 (Validation Split)** vì bộ dữ liệu công khai minh bạch thông tin giấy phép theo từng ảnh, cung cấp tọa độ khung bao chuẩn hóa `[0, 1]` cùng đầy đủ cờ ngữ nghĩa đặc trưng của ca biên thực tế (`IsOccluded`, `IsTruncated`, `IsGroupOf`, `IsDepiction`, `IsInside`) và siêu dữ liệu góc xoay (`Rotation`).
   - **Giấy phép:** Nhãn khung bao (`validation-annotations-bbox.csv`) và siêu dữ liệu ảnh (`validation-images-with-rotation.csv`) phát hành theo **CC BY 4.0**; toàn bộ 22 ảnh gốc được chọn trong `data/selected/` đều xác minh có giấy phép **CC BY 2.0** (`https://creativecommons.org/licenses/by/2.0/`), cho phép lưu trữ và chia sẻ lại trong kho bài nộp (`rights_status=allowed`, `share_allowed=yes`, `approved_use=lab`).

2. **Quy trình chọn mẫu và tách tập chống rò rỉ (`dev` vs `pool`)**
   - Tập mẫu được lấy tái lập bằng lệnh:
     `python src/fetch_openimages_sample.py --dev-images 7 --pool-images 15 --checked-by 2A202603096-DinhHongHai` (cố định `seed=16`), lọc trên 12 lớp nguồn thuộc nhóm người và phương tiện (`Person`, `Man`, `Woman`, `Boy`, `Girl`, `Car`, `Taxi`, `Van`, `Truck`, `Bus`, `Bicycle`, `Motorcycle`), ưu tiên các ảnh có nhiều cờ ngữ nghĩa biên và nhiều lớp khác nhau.
   - Để chống rò rỉ bối cảnh/người chụp giữa tập phát triển và tập đánh giá, cột `Author` trong siêu dữ liệu Open Images được lọc bỏ giá trị `unknown`, loại trùng theo từng tác giả rồi băm SHA-256 (8 ký tự đầu) thành `group_id` (`author-<8hex>`) trong [data_manifest.csv](data_manifest.csv). Toàn bộ **22 ảnh thuộc 22 `group_id` hoàn toàn phân biệt** (0 tác giả trùng nhau giữa `dev` và `pool`).

3. **Thống kê số ảnh và số nhãn ở từng tập**

   | Tập (`role`) | Số ảnh | Số `group_id` duy nhất | Tổng số nhãn (box) | `IsGroupOf=1` | `IsDepiction=1` | `IsInside=1` | `IsTruncated=1` |
   | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
   | `dev` (`img-01`..`img-07`) | 7 | 7 | 71 | 9 | 9 | 2 | 31 |
   | `pool` (`img-08`..`img-22`) | 15 | 15 | 104 | 15 | 33 | 9 | 40 |
   | **Tổng cộng** | **22** | **22** | **175** | **24** | **42** | **11** | **71** |

   - **Phân bố theo lớp nguồn (`dev` / `pool`):** `Man` (27 / 24), `Woman` (17 / 21), `Person` (12 / 25), `Girl` (9 / 15), `Boy` (5 / 0), `Car` (0 / 10), `Bus` (1 / 4), `Taxi` (0 / 3), `Bicycle` (0 / 1), `Motorcycle` (0 / 1).
   - Danh sách 175 nhãn thô gọn (đã gán mã định danh tất định `ann-001`..`ann-175`, không chứa file CSV gốc dung lượng lớn) được lưu tại [data/selected_annotations.csv](data/selected_annotations.csv) để phục vụ bước chạy pipeline của TV2.

4. **Quy trình kiểm quyền, toàn vẹn tệp và chốt quy tắc / ca biên độc lập**
   - Từng ảnh trong `data/selected/` được kiểm tra trực tiếp `License`, `OriginalLandingURL`, tính mã băm `SHA-256` (`checksum`), ghi ngày kiểm quyền (`2026-11-30`) và người kiểm quyền (`2A202603096-DinhHongHai`) trong [data_manifest.csv](data_manifest.csv). Kiểm tra EXIF và siêu dữ liệu xoay cho thấy 20/22 ảnh có `rotation=0`; 2 ảnh khuyết giá trị `Rotation` trong metadata (`img-07` ở `dev`, `img-10` ở `pool`) đã được kiểm tra trực quan xác nhận đúng hướng thẳng đứng (`exif_transpose;rotation=missing_verified_upright`).
   - Bảng quy tắc ánh xạ phiên bản `v1` được khóa tại [evidence/mapping.csv](evidence/mapping.csv): 7 lớp nguồn ánh xạ sang 2 lớp đích (`Person`, `Man`, `Woman`, `Boy`, `Girl` $\rightarrow$ `person`; `Car`, `Taxi` $\rightarrow$ `car`), 1 lớp gần nghĩa giữ kiểm duyệt (`Van` $\rightarrow$ `review`), và 4 lớp ngoài phạm vi bị chặn (`Truck`, `Bus`, `Bicycle`, `Motorcycle` $\rightarrow$ `blocked`).
   - Dựa hoàn toàn vào [configs/target_guideline.md](configs/target_guideline.md) và [evidence/mapping.csv](evidence/mapping.csv), **22 ca biên trên 10 ảnh thuộc `pool`** đã được chốt độc lập `method=expected` trước khi chạy `proposed` (gồm **4** ca `converted` chạm biên/lớp con, **6** ca `review` với `ignore=true` giữ tọa độ vùng đám đông `IsGroupOf=1`, và **12** ca `blocked` cho lớp ngoài phạm vi, `IsDepiction=1`, `IsInside=1` và ca chồng đa cờ), lưu tại [data/expected_edge_cases.csv](data/expected_edge_cases.csv) và đưa sẵn phần `expected` vào [evidence/annotations.csv](evidence/annotations.csv).

5. **Giới hạn của tập dữ liệu**
   - Quy mô mẫu ở mức nhỏ (22 ảnh, 175 nhãn) để đảm bảo rà soát bản quyền và chốt đáp án ca biên thủ công kỹ lưỡng, không đại diện cho toàn bộ phân bố Open Images V7.
   - Do chọn mẫu tự động theo `seed=16` và ưu tiên mật độ cờ ngữ nghĩa, tập `dev` hiện không có nhãn `Car`, `Taxi` hay `Van` (các lớp `Car`/`Taxi` tập trung ở `pool`, còn `Van`/`Truck` không xuất hiện trong 22 ảnh này); vì vậy TV2 cần tuân thủ đúng bảng quy tắc khóa ở [evidence/mapping.csv](evidence/mapping.csv) và bổ sung unit test cho các lớp phương tiện này.
   - Trong 104 nhãn thực của `pool`, không có hộp nào vượt ngoài `[0, 1]` hoặc nhỏ hơn `4 px` (kích thước tối thiểu thực tế là `19 × 37 px`), nhưng có tới 45/104 hộp chạm đúng biên ảnh (`0`, `W` hoặc `H`); các ca hộp suy biến `< 4 px` hay lố biên cần được kiểm chứng bổ sung bằng unit test tổng hợp.

### Cài đặt và chạy lại

- **Môi trường kiểm thử thực tế:** `Python 3.14.0`, `pandas 3.1.1`, `pillow 12.3.0`, `matplotlib 3.11.2`, `httpx 0.28.1`, `pytest 9.2.0` (khai báo tối thiểu trong `requirements.txt`, chạy hoàn toàn trên CPU, không dùng mô hình nặng và chạy tất định `seed: null`).
- **Cài đặt thư viện:**
  ```bash
  pip install -r requirements.txt
  ```
- **Chạy lại từng bước (Demo tái tạo kết quả 1 lệnh):**
  1. *(TV1 đã thực hiện khi chuẩn bị kho mẫu)* Tải metadata Open Images V7 Validation & lọc mẫu CC BY tách `dev`/`pool` theo tác giả:
     ```bash
     python -m src.fetch_openimages_sample --dev-images 7 --pool-images 15
     ```
  2. Chạy pipeline chuyển nhãn (`baseline`, `proposed` trên `pool`), chạy phân tích thành phần (`ablation` trên `dev`) và vẽ tối đa 5 ảnh chồng box (`share_allowed=yes`) vào `outputs/overlays/`:
     ```bash
     python -m src.convert_labels --tolerance-px 0 --min-box-px 4 --max-overlays 5
     ```
  3. Kiểm tra hợp lệ toàn bộ bảng CSV/JSON, UTF-8 và quy tắc chống rò rỉ `dev`/`pool`:
     ```bash
     python -m src.validate_submission
     python -m pytest -v
     ```
- **Cấu hình mặc định đã khóa trên `dev`:** `tolerance_px = 0`, `min_box_px = 4`, `min_area_keep_ratio = 0.5`, tách cờ `IsGroupOf=1` $\rightarrow$ `review (ignore=true)` và `IsDepiction=1` / `IsInside=1` $\rightarrow$ `blocked (ignore=true)`.

### Đối chứng và kết quả

[TV3 + TV2 điền: Nêu điều kiện so sánh giữa `baseline` và `proposed` trên cùng tập `pool`, bảng phân bố trạng thái (`converted`/`review`/`blocked`), số lỗi hình học bắt được, tỷ lệ ca biên khớp `expected` (ghi rõ tử số và mẫu số), đường dẫn tới `evidence/annotations.csv`, `evidence/mapping.csv` và ảnh chồng box trong `outputs/overlays/`.]

### Phân tích lỗi và bước tiếp theo

[TV3 điền: Mô tả ít nhất 1 ca sai hoặc giới hạn thực tế của `proposed` (không sửa ngược vào `pool`), giải thích nguyên nhân và đề xuất cách khắc phục cho phiên bản quy tắc tiếp theo.]

### Thử thách bổ sung

[TV2 + TV3 điền: Bảng phân tích ảnh hưởng từng phần (Ablation Study: `baseline` vs `only_semantic` vs `only_geometry` vs `proposed`) và phân tích độ nhạy `tolerance_px` trên tập `dev`, kèm link tới tệp kết quả phụ.]

### Demo và đóng góp

- **2A202603046 - Vũ Văn Đằng (Lead — Công việc 2):** Thiết lập khung repo nhóm `03046`, xây dựng `src/convert_labels.py` (`baseline`, `proposed`, `ablation`, `render_overlays`), `src/validate_submission.py`, 12 unit tests (`pytest`), chạy khóa pipeline 1 lần trên `pool` (`evidence/annotations.csv`), ablation trên `dev` (`evidence/ablation_summary.csv`), xuất 5 ảnh đối chiếu (`outputs/overlays/`) và viết mục *Cài đặt và chạy lại*. *(Demo: chạy lệnh `python -m src.convert_labels` + `pytest`; giải thích ca sai `ann-160` do thứ tự ưu tiên cờ `IsGroupOf` trước quy tắc chặn lớp `Bicycle`, và khác biệt quy ước cột `ignore`/tọa độ ở các ca `blocked`).*
- **2A202603096 - Đinh Hồng Hải (Thành viên 2 — Công việc 1):** Thực hiện tải và kiểm quyền 22 ảnh Open Images V7 Validation (CC BY 2.0, chia 7 `dev` / 15 `pool` độc lập theo 22 `group_id` tác giả), hoàn thiện `data_manifest.csv`, khóa bảng quy tắc ánh xạ `evidence/mapping.csv` (v1), trích xuất `data/selected_annotations.csv`, chốt độc lập 22 ca biên `method=expected` trên `pool` (`data/expected_edge_cases.csv` & `evidence/annotations.csv`) và viết mục *Dữ liệu và quyền sử dụng*.
- **[MSSV - Thành viên 3]:** [Điền phần việc cụ thể đã thực hiện, bước đã demo, lời giải thích ca sai.]
