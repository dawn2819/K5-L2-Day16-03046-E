# Day 16 · Đề E · Chuyển nhãn từ nguồn ngoài

Chuyển nhãn sang quy tắc của bộ dữ liệu đích và kiểm tra cả hình học khung bao lẫn ý nghĩa nhãn. Đây là bài làm theo nhóm.

## Thông tin nhóm

- **Group ID:** `03046`
- **Tên nhóm:** `heheheheh`
- **Nhóm trưởng (Lead — Công việc 2):** `2A202603046 - Vũ Văn Đằng` (`dawn2819`)
- **Thành viên 2 (Công việc 1):** `2A202603096 - Đinh Hồng Hải` (`DHHai313`)
- **Thành viên 3 (Công việc 3):** `2A202603093 - Bùi Thảo Linh` (`buitlinhcv-alt`)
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
│   ├── mapping.csv                  # Bảng quy tắc ánh xạ lớp nguồn -> lớp đích
│   ├── annotations.csv              # Kết quả đối chứng baseline / proposed / expected
│   └── ablation_summary.csv         # Kết quả thử thách bổ sung (ablation trên dev)
├── configs/
│   └── target_guideline.md          # Quy chuẩn nhãn đích & quy tắc xử lý ca biên
├── data/
│   ├── selected/                    # 22 ảnh CC BY 2.0 đã kiểm quyền (share_allowed=yes)
│   ├── selected_annotations.csv     # 175 nhãn thô (dev + pool) gắn ID tất định
│   └── expected_edge_cases.csv      # 22 ca biên expected chốt độc lập trên pool
├── outputs/
│   └── overlays/                    # 5 ảnh chồng box so sánh baseline vs proposed
├── src/
│   ├── validate_submission.py       # Kiểm tra hợp lệ CSV/JSON trước khi commit/nộp
│   ├── fetch_openimages_sample.py   # Tải mẫu & metadata Open Images (TV1)
│   └── convert_labels.py            # Pipeline baseline, proposed, ablation & vẽ box (TV2)
├── tests/
│   ├── test_validation.py           # Unit tests kiểm tra định dạng & chống rò rỉ
│   └── test_convert_labels.py       # Unit tests chuyển nhãn, xoay, biên & overlay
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

1. **Phạm vi chuyển đổi nhãn:** Bài toán chuyển đổi tập con nhãn phát hiện đối tượng từ **Open Images V7 (Validation Split)** — sử dụng tọa độ chuẩn hóa `[0.0, 1.0]` (`XMin, XMax, YMin, YMax`) kèm siêu dữ liệu góc xoay `Rotation` và các cờ trạng thái (`IsOccluded`, `IsTruncated`, `IsGroupOf`, `IsDepiction`, `IsInside`) — sang quy chuẩn đích `target_guideline_v1` ([configs/target_guideline.md](configs/target_guideline.md)) gồm **2 lớp đích** (`person`, `car`) với tọa độ pixel nguyên `xyxy_pixel` (`0 <= x1 < x2 <= W`, `0 <= y1 < y2 <= H`, kích thước mỗi cạnh $\ge 4\text{ px}$).
2. **Cơ sở tài liệu kỹ thuật & lý do chọn quy tắc:**
   - **Open Images V4/V7 — Kuznetsova et al. (2020),** *"The Open Images Dataset V4: Unified Image Classification, Object Detection, and Visual Relationship Detection at Scale"*, *International Journal of Computer Vision (IJCV)*, 128(7), 1956–1981 (`DOI: 10.1007/s11263-020-01316-z`): mô tả rõ các cờ ngữ nghĩa đi kèm hộp khung bao ở tập validation/test. Cụ thể, `IsGroupOf=1` đánh dấu một hộp bao chung cho cụm nhiều đối tượng cùng lớp chồng lấn/tiếp xúc khó tách (>5 thực thể); `IsDepiction=1` đánh dấu đối tượng là hình vẽ, tranh ảnh, tượng hoặc áp phích chứ không phải thực thể vật lý; `IsInside=1` đánh dấu góc chụp từ bên trong đối tượng (như nội thất xe). Nếu chỉ đổi tên lớp ngây thơ (`baseline`), các hình vẽ trên poster, tượng trưng bày hay cụm đám đông đều bị gán thành mẫu huấn luyện đơn lẻ hợp lệ.
   - **MS COCO — Lin et al. (2014),** *"Microsoft COCO: Common Objects in Context"*, *ECCV 2014*, pp. 740–755 (`DOI: 10.1007/978-3-319-10602-1_48`): chuẩn `iscrowd=1` (tương ứng `IsGroupOf=1`) quy định tách vùng đám đông khỏi hộp thực thể đơn lẻ để làm vùng bỏ qua (*ignore region*), giúp detector không học sai hộp gộp và không bị phạt khi dự đoán tách từng cá thể bên trong cụm. Do đó nhóm chọn quy tắc chuyển `IsGroupOf=1` $\rightarrow$ `status=review, ignore=true` và giữ nguyên tọa độ pixel.
   - **PASCAL VOC — Everingham et al. (2015),** *"The Pascal Visual Object Classes Challenge: A Retrospective"*, *IJCV*, 111(1), 98–136 (`DOI: 10.1007/s11263-014-0733-5`): nhấn mạnh quy ước định nghĩa ranh giới lớp nhất quán và tách/loại các đối tượng ngoại lệ hoặc khác phạm vi phân loại. Trên cơ sở đó, [evidence/mapping.csv](evidence/mapping.csv) gộp các lớp con cùng bản chất vật lý (`Person`/`Man`/`Woman`/`Boy`/`Girl` $\rightarrow$ `person`; `Car`/`Taxi` $\rightarrow$ `car`), giữ `Van` ở mức `review` (giao thoa xe con và xe tải), và chặn (`blocked`) các phương tiện ngoài lớp đích (`Truck`, `Bus`, `Bicycle`, `Motorcycle`).
3. **Giả thuyết:** Kết hợp **bộ lọc ngữ nghĩa đa tầng** (gộp lớp con hợp lệ, tách `IsGroupOf=1` thành `review + ignore=true`, chặn `IsDepiction=1`/`IsInside=1` và lớp ngoài phạm vi) với **bộ kiểm tra hình học khung bao** (xoay theo `Rotation`, quy đổi `xyxy_pixel`, cắt/kiểm tra biên `[0, W] x [0, H]` với `tolerance_px=0` và lọc hộp suy biến `< 4 px`) sẽ loại bỏ triệt để nhãn nhiễu khỏi tập `converted` và nâng cao vượt trội tỷ lệ khớp đáp án ca biên `expected` so với `baseline` chỉ đổi tên lớp ngây thơ.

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

1. **Điều kiện đối chứng:** Đánh giá công bằng trên cùng **15 ảnh (`104` nhãn gốc)** của tập `pool` ([data_manifest.csv](data_manifest.csv), [data/selected_annotations.csv](data/selected_annotations.csv)) sau khi đã khóa pipeline ở cấu hình mặc định trên `dev` (`tolerance_px = 0`, `min_box_px = 4`, `min_area_keep_ratio = 0.5`). Toàn bộ **22 ca biên** thuộc 10 ảnh của `pool` đã được chốt độc lập `method=expected` tại [data/expected_edge_cases.csv](data/expected_edge_cases.csv) trước khi chạy `proposed` 1 lần để ghi vào [evidence/annotations.csv](evidence/annotations.csv).

2. **Bảng phân bố trạng thái và chất lượng nhãn trên tập `pool` (`N = 104`):**

   | Chỉ số đối chứng (`pool`, `N = 104`) | `baseline` (chỉ đổi tên lớp) | `proposed` (ngữ nghĩa + hình học) |
   | :--- | ---: | ---: |
   | Số ca `converted` | **104/104** (100.0%) | **54/104** (51.9%) |
   | — Phân bố lớp đích trong `converted` | `person`: 85/104, `car`: 13/104, ngoài phạm vi giữ nguyên: 6/104 (`4 Bus`, `1 Motorcycle`, `1 Bicycle`) | `person`: **46/104**, `car`: **8/104**, ngoài phạm vi: **0/104** |
   | Số ca `review` | **0/104** (0.0%) | **10/104** (9.6%) *(10/10 đặt `ignore=true`, `target_class=""`)* |
   | Số ca `blocked` | **0/104** (0.0%) | **40/104** (38.5%) *(`35` ca cờ `IsDepiction`/`IsInside` đặt `ignore=true`; `5` ca `Bus`/`Motorcycle` đặt `ignore=false`)* |
   | Tổng số nhãn tách vùng bỏ qua (`ignore=true`) | **0/104** (0.0%) | **45/104** (43.3%) |
   | Nhãn vi phạm cờ/phạm vi lọt vào `converted` | **50/104** (48.1%) *(`45` nhãn mang cờ `IsGroupOf`/`IsDepiction`/`IsInside` + `5` nhãn `Bus`/`Motorcycle`)* | **0/104** (0.0%) theo cờ nguồn *(còn 2 ca nguồn thiếu cờ trên `img-18`)* |

3. **Chỉ số kiểm tra hình học khung bao:**
   - **Trên dữ liệu `pool` thực tế (`N = 104`):** `0/104` box vượt biên ngoài `[0, W] x [0, H]`, `0/104` box suy biến (`x2 <= x1` hoặc `y2 <= y1`), và `0/104` box nhỏ hơn ngưỡng `< 4 px` (kích thước nhỏ nhất thực tế trên `pool` là `19 × 37 px` tại `ann-077` và `ann-082`) ở cả `baseline` và `proposed`. Tuy nhiên có tới **45/104 (43.3%)** box chạm chính xác đường biên ảnh (`x1=0`, `y1=0`, `x2=W` hoặc `y2=H`); `proposed` kiểm chứng hợp lệ trong `[0, W] x [0, H]` và bảo toàn đúng tọa độ nguyên cho toàn bộ các ca này.
   - **Trên bộ kiểm thử tổng hợp ([tests/test_convert_labels.py](tests/test_convert_labels.py)):** `baseline` cho lọt box vượt biên `(-50, 100, 1050, 400)` với `status=converted`, trong khi `proposed` bắt và xử lý chính xác **5/5** nhóm lỗi hình học: vượt biên `> tolerance_px` (đẩy sang `review`), suy biến `0 px` (`blocked`), nhỏ hơn `min_box_px=4` (`blocked`), cắt biên mất `>= 50%` diện tích (`blocked`), và xoay tọa độ ngược chiều kim đồng hồ theo `Rotation` (`90°`/`180°`).

4. **Tỷ lệ ca biên khớp `expected` trên `pool` (`N = 22`):**

   | Mức đối chiếu trên `22` ca biên chốt trước | `baseline` | `proposed` | Ghi chú |
   | :--- | ---: | ---: | :--- |
   | Khớp quyết định (`status` + `target_class`) | **4/22** (18.2%) | **21/22** (95.5%) | `proposed` khớp 4/4 `converted`, 6/6 `review`, 11/12 `blocked`; chỉ sai `ann-160` |
   | Khớp `status` + `target_class` + `ignore` | **4/22** (18.2%) | **13/22** (59.1%) | Lệch `ignore` trên 8 ca `blocked` do `IsDepiction`/`IsInside` |
   | Khớp chặt toàn bộ schema (`status`, `target_class`, `ignore`, `x1..y2`) | **4/22** (18.2%) | **10/22** (45.5%) | Theo `_row_matches_expected`: 11 ca `blocked` khác nhau ở quy ước giữ tọa độ vẽ overlay vs để trống `(,,,)` |

5. **Minh họa ca đúng tiêu biểu từ `outputs/overlays/`:**
   - **Ca đúng 1 — [outputs/overlays/img-11_compare.png](outputs/overlays/img-11_compare.png) (`img-11`, `1024×1024`, 8 nhãn `ann-093`..`ann-100`):**
     - `baseline` (nửa trái) giữ toàn bộ 8 khung màu xanh lá `converted`, đưa cả 2 hộp xe hơi in trên áp phích triển lãm (`ann-094` `Car` mang `IsDepiction=1, IsInside=1` và `ann-095` `Car` mang `IsDepiction=1`) cùng người trên áp phích (`ann-098` `Person`, `IsDepiction=1, IsInside=1`) vào nhãn sạch, đồng thời coi cụm 3 người bên phải (`ann-100`, `IsGroupOf=1, IsTruncated=1`) như một người đơn lẻ.
     - `proposed` (nửa phải) chuyển chính xác **4/4** người/xe thật (`ann-093` $\rightarrow$ `car`, `ann-096` chạm biên trái `x1=0`, kích thước `52×278 px >= 4 px` $\rightarrow$ `person`, `ann-097` và `ann-099` $\rightarrow$ `person`), chặn đúng **3/3** hình trên poster (`ann-094`, `ann-095`, `ann-098` — khung đỏ `blocked`), và tách đúng cụm người `ann-100` (`[806, 157, 1024, 497]`) thành khung cam `review (ignore)`. Trong 4 ca `expected` của ảnh này (`ann-094`, `ann-095`, `ann-096`, `ann-100`), `proposed` đúng bản chất **4/4** ca (`ann-096` và `ann-100` khớp tuyệt đối toàn bộ trường).
   - **Ca đúng 2 — [outputs/overlays/img-19_compare.png](outputs/overlays/img-19_compare.png) (`img-19`, `1024×681`, 11 nhãn `ann-149`..`ann-159`):** `proposed` chặn sạch **3/3** `Bus` (`ann-149`..`ann-151`), `1/1` `Motorcycle` (`ann-155`), và `1/1` `Taxi` chụp từ góc nhìn bên trong (`ann-158`, `IsInside=1`) bằng khung đỏ `blocked`; tách đám đông người đi bộ `ann-156` (`[0, 297, 1024, 559]`, `IsGroupOf=1`) sang khung cam `review (ignore)`; và chuyển chính xác `5/5` xe con thật (`3 Car` + `2 Taxi` $\rightarrow$ `car`, gồm cả hai ca chạm mép trái `x1=0` là `ann-152` và `ann-157` khớp tuyệt đối `expected`).
   - Toàn bộ ảnh đối chiếu khác trong `outputs/overlays/` (đều từ ảnh `share_allowed=yes`): [img-14_compare.png](outputs/overlays/img-14_compare.png), [img-18_compare.png](outputs/overlays/img-18_compare.png), [img-22_compare.png](outputs/overlays/img-22_compare.png).

   ![So sánh baseline vs proposed trên img-11](outputs/overlays/img-11_compare.png)
   ![So sánh baseline vs proposed trên img-19](outputs/overlays/img-19_compare.png)

### Phân tích lỗi và bước tiếp theo

Nhóm giữ nguyên toàn bộ kết quả chạy 1 lần trên `pool` (không sửa ngược vào `pool` hay `expected`) và phân tích các ca sai / giới hạn thực tế của `proposed`:

1. **Ca sai logic thứ tự ưu tiên quy tắc — `ann-160` (`img-20`, `Bicycle` + `IsGroupOf=1`):**
   - **Mô tả:** `ann-160` (`[534, 490, 811, 677]`) là cụm xe đạp (`ClassName=Bicycle`, `IsGroupOf=1`). Vì `Bicycle` nằm ngoài danh mục lớp đích (`person`, `car`), đáp án `expected` yêu cầu `status=blocked, ignore=false` (`out_of_scope_group`). Tuy nhiên `proposed` lại xuất `status=review, ignore=true` (`IsGroupOf=1: crowd/group region marked ignore`).
   - **Nguyên nhân:** Trong `_apply_semantic_rules` ([src/convert_labels.py](src/convert_labels.py)), pipeline kiểm tra cờ `IsGroupOf=1` **trước** khi tra bảng ánh xạ [evidence/mapping.csv](evidence/mapping.csv). Khi `rule.action == "blocked"`, đáng lẽ phải loại bỏ ngay thay vì đẩy sang hàng đợi `review`.

2. **Ca sai lọt nhãn minh họa do thiếu cờ ở dữ liệu nguồn — [outputs/overlays/img-18_compare.png](outputs/overlays/img-18_compare.png) (`ann-141`, `ann-142`) và [outputs/overlays/img-14_compare.png](outputs/overlays/img-14_compare.png) (`ann-120`):**
   - **Mô tả trên `img-18` (`1024×481`):** Ảnh là một tấm áp phích (*October is Breast Cancer Awareness Month*). Các hộp `Woman` (`ann-145`..`ann-148`), `Man` (`ann-143`) và hộp bao nhóm `Person` (`ann-144`) đều gắn `IsDepiction=1` nên bị `proposed` chặn (khung đỏ). Tuy nhiên **hai hộp `Girl` nằm chồng khít trên chính áp phích đó là `ann-141` `[23, 81, 332, 481]` (trùng `ann-145` `[27, 82, 327, 480]` với `IoU = 0.966`) và `ann-142` `[214, 47, 368, 429]` (trùng `ann-146` `[214, 51, 371, 425]` với `IoU = 0.961`) lại mang cờ `IsDepiction=0` trong file gốc**, khiến nửa phải của [outputs/overlays/img-18_compare.png](outputs/overlays/img-18_compare.png) vẫn còn **2 khung xanh lá `person [converted]`** lọt qua. Tương tự trên [outputs/overlays/img-14_compare.png](outputs/overlays/img-14_compare.png) (tranh vẽ nét chì), hộp tổng `ann-120` `[0, 0, 1024, 768]` có `IsGroupOf=1, IsDepiction=0` nên bị xếp `review` (khung cam) dù cả 6/6 hộp con bên trong (`ann-116`..`119`, `121`..`122`) đều là `IsDepiction=1` (khung đỏ).
   - **Nguyên nhân:** `proposed` đánh giá từng dòng nhãn độc lập, chưa có cơ chế kiểm tra nhất quán hoặc lan truyền cờ theo độ chồng lấn không gian trong cùng một ảnh.

   ![Ca sai sót cờ IsDepiction trên poster img-18](outputs/overlays/img-18_compare.png)

3. **Giới hạn lệch quy ước biểu diễn `blocked` (11/22 ca biên) và trùng lặp box khi gộp lớp:**
   - **Lệch quy ước `blocked`:** Trong `expected`, TV1 để `ignore=false` và bỏ trống 4 tọa độ `(,,,)` cho tất cả `12/12` ca `blocked`; trong khi `proposed` đặt `ignore=true` cho `8` ca bị chặn bởi `IsInside`/`IsDepiction` và giữ nguyên 4 tọa độ pixel cho toàn bộ ca `blocked` để phục vụ vẽ overlay. Điều này làm tỷ lệ khớp chặt toàn schema đạt `10/22 (45.5%)` dù `proposed` đã chặn đúng `11/12` ca `blocked`.
   - **Trùng box cùng lớp sau gộp:** Trên [outputs/overlays/img-19_compare.png](outputs/overlays/img-19_compare.png), hai chiếc taxi được gán cả `Car` và `Taxi` ở nguồn (`ann-152` & `ann-157` tại `[0, 347, 190, 509/514]`; `ann-154` & `ann-159` tại `[552, 356, 979/980, 675/678]`), tạo ra hai hộp `car [converted]` chồng khít nếu không khử trùng lặp sau bước gộp lớp.

4. **Đề xuất khắc phục cho phiên bản quy tắc tiếp theo (`v2`):**
   - Đưa kiểm tra lớp bị cấm (`rule.action == "blocked"` trong `mapping.csv`) lên **trước** nhánh `IsGroupOf=1` trong `_apply_semantic_rules` để xử lý dứt điểm lỗi kiểu `ann-160`.
   - Bổ sung bước **lan truyền cờ `IsDepiction=1`/`IsInside=1` theo IoU cao (`>= 0.85`) hoặc khi toàn bộ hộp con bên trong đều bị gắn cờ `depiction`**, giúp chặn các nhãn bị thiếu cờ ở nguồn như `ann-141`, `ann-142` và `ann-120`.
   - Tách rõ 2 định dạng đầu ra trong `target_guideline_v2`: bản audit giữ tọa độ và `ignore` để vẽ `outputs/overlays/`, còn bản xuất train chuẩn hóa đồng nhất `ignore=false` và xóa tọa độ cho mọi dòng `status=blocked`.
   - Bổ sung bước **class-wise NMS (`IoU >= 0.85`)** sau khi hợp nhất lớp con (`Man`/`Woman`/`Boy`/`Girl` $\rightarrow$ `person`, `Taxi` $\rightarrow$ `car`).

### Thử thách bổ sung

Kết quả Ablation Study chạy trên tập phát triển **`dev` (`7` ảnh, `71` nhãn)** từ [evidence/ablation_summary.csv](evidence/ablation_summary.csv):

| Variant | Split | `tolerance_px` | `total_boxes` | `converted` | `review` | `blocked` | `ignore=true` | OOB (`> [W,H]`) | Degenerate | `expected_matched / expected_total` |
| :--- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `baseline` | `dev` | `0` | `71` | `71` (100.0%) | `0` (0.0%) | `0` (0.0%) | `0` (0.0%) | `0` | `0` | `0/0 (N/A)` |
| `only_semantic` | `dev` | `0` | `71` | `57` (80.3%) | `2` (2.8%) | `12` (16.9%) | `13` (18.3%) | `0` | `0` | `0/0 (N/A)` |
| `only_geometry` | `dev` | `0` | `71` | `71` (100.0%) | `0` (0.0%) | `0` (0.0%) | `0` (0.0%) | `0` | `0` | `0/0 (N/A)` |
| `proposed_tol0` | `dev` | `0` | `71` | `57` (80.3%) | `2` (2.8%) | `12` (16.9%) | `13` (18.3%) | `0` | `0` | `0/0 (N/A)` |
| `proposed_tol2` | `dev` | `2` | `71` | `57` (80.3%) | `2` (2.8%) | `12` (16.9%) | `13` (18.3%) | `0` | `0` | `0/0 (N/A)` |

- **Phân tích đóng góp từng thành phần:** Trên `dev` (`71` hộp), toàn bộ `14/71 (19.7%)` hộp cần lọc (`1` `Bus` `ann-004`, `9` ca `IsDepiction=1`, `2` ca `IsInside=1`, `2` ca `IsGroupOf=1`) đều được bắt bởi nhánh ngữ nghĩa (`only_semantic`). Nhánh hình học (`only_geometry`) không phát sinh thêm `review`/`blocked` trên `dev` vì Open Images V7 đã chuẩn hóa chặt `71/71` hộp thực trong `[0, 1]` (`26/71` hộp chạm đúng biên `0`/`W`/`H`, kích thước nhỏ nhất là `16 × 19 px >= 4 px` tại `ann-023`). Dù vậy, nhánh hình học đóng vai trò hàng rào bảo vệ bắt buộc cho nguồn thực tế chưa chuẩn hóa hoặc sai lệch xoay `Rotation`.
- **Phân tích độ nhạy `tolerance_px` (`0 px` vs `2 px`):** Trên `dev`, `proposed_tol0` và `proposed_tol2` cho kết quả trùng nhau (`57/2/12`) do không có hộp nào vượt biên `1–2 px`. Độ nhạy thực sự được kiểm chứng trong `test_boundary_overflow_tolerance_sensitivity` ([tests/test_convert_labels.py](tests/test_convert_labels.py)): với hộp vượt biên trái `-2 px` (`XMin=-0.002` trên ảnh `1000 px`), `tolerance_px=0` đánh dấu `review` để kiểm duyệt thủ công, còn `tolerance_px=2` cắt gọn về `x1=0` và xuất `converted`. Nhóm chốt `tolerance_px=0` để đảm bảo kiểm soát chặt sai lệch tọa độ khi đánh giá `pool`.
- **Giải thích `expected_matched / expected_total = 0/0 (N/A)`:** Bộ 22 ca biên `expected` chỉ lập cho `pool` nhằm tránh rò rỉ đáp án sang `dev`. Ở vòng nâng cấp tiếp theo, cần bổ sung nhãn `expected` cho `dev` cùng mẫu kiểm thử tổng hợp vượt biên `1–2 px` và các lớp `Car`/`Taxi`/`Van` (hiện thiếu trên `dev`).

### Demo và đóng góp

- **2A202603046 - Vũ Văn Đằng (Lead — Công việc 2):** Thiết lập khung repo nhóm `03046`, xây dựng `src/convert_labels.py` (`baseline`, `proposed`, `ablation`, `render_overlays`), `src/validate_submission.py`, 12 unit tests (`pytest`), chạy khóa pipeline 1 lần trên `pool` (`evidence/annotations.csv`), ablation trên `dev` (`evidence/ablation_summary.csv`), xuất 5 ảnh đối chiếu (`outputs/overlays/`) và viết mục *Cài đặt và chạy lại*. *(Demo: chạy lệnh `python -m src.convert_labels` + `pytest`; giải thích ca sai `ann-160` do thứ tự ưu tiên cờ `IsGroupOf` trước quy tắc chặn lớp `Bicycle`, và khác biệt quy ước cột `ignore`/tọa độ ở các ca `blocked`).*
- **2A202603096 - Đinh Hồng Hải (Thành viên 2 — Công việc 1):** Thực hiện tải và kiểm quyền 22 ảnh Open Images V7 Validation (CC BY 2.0, chia 7 `dev` / 15 `pool` độc lập theo 22 `group_id` tác giả), hoàn thiện `data_manifest.csv`, khóa bảng quy tắc ánh xạ `evidence/mapping.csv` (v1), trích xuất `data/selected_annotations.csv`, chốt độc lập 22 ca biên `method=expected` trên `pool` (`data/expected_edge_cases.csv` & `evidence/annotations.csv`) và viết mục *Dữ liệu và quyền sử dụng*.
- **2A202603093 - Bùi Thảo Linh (Thành viên 3 — Công việc 3: Nghiên cứu, Đối chứng, Phân tích lỗi & Đóng gói):** Đọc và trích dẫn tài liệu chuẩn (Kuznetsova et al., 2020; Lin et al., 2014; Everingham et al., 2015) cho giả thuyết và quy chuẩn nhãn; kiểm chứng toàn vẹn 22 ảnh/checksum/kích thước, tính đầy đủ chỉ số tử số/mẫu số đối chứng `baseline` vs `proposed` trên `104` nhãn `pool` và `22` ca biên `expected` (`21/22` khớp `status+target_class`, `10/22` khớp chặt toàn schema); phân tích sâu ca đúng (`img-11`, `img-19`) và ca sai/giới hạn (`ann-160`, sót cờ `IsDepiction` trên `img-18` với `IoU > 0.96`, khác biệt quy ước `blocked`); hoàn thiện bảng Ablation từ `evidence/ablation_summary.csv`, cập nhật `submission.json` (`status="completed"`), rà soát chéo và xác minh `validate_submission.py` + `pytest` (`12/12` passed). *(Demo: đối chiếu trực tiếp 5 ảnh trong `outputs/overlays/`, kiểm tra số liệu `evidence/annotations.csv` và chạy xác minh bản nộp trên nhánh `main`.)*
