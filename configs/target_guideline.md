# Quy chuẩn nhãn đích v1 (Target Guideline) — Nhóm 03046

Tài liệu này định nghĩa hợp đồng chuyển đổi nhãn từ **Open Images V7 Validation** (nguồn ngoài) sang **chuẩn bộ dữ liệu đích (`target_guideline_v1`)** để dùng làm căn cứ viết code và chốt đáp án `expected`.

---

## 1. Tập dữ liệu nguồn
- **Tên:** Open Images Dataset V7 (Validation Split)
- **Tài liệu kỹ thuật tham khảo:** Kuznetsova et al. (2020), *The Open Images Dataset V4: Unified Image Classification, Object Detection, and Visual Relationship Detection at Scale*, IJCV.
- **Giấy phép:**
  - Annotations (`validation-annotations-bbox.csv`): **CC BY 4.0**
  - Metadata & Rotation (`validation-images-with-rotation.csv`): **CC BY 4.0**
  - Ảnh gốc: **CC BY 2.0** (kiểm chứng trực tiếp cột `License`, `Author`, `OriginalLandingURL` cho từng ảnh trong `data_manifest.csv`).
- **Định dạng đầu vào:** Tọa độ chuẩn hóa `[0.0, 1.0]` gồm `XMin, XMax, YMin, YMax` kèm cờ ngữ nghĩa `IsOccluded`, `IsTruncated`, `IsGroupOf`, `IsDepiction`, `IsInside` và góc xoay ảnh `Rotation` (`0, 90, 180, 270`).

---

## 2. Quy chuẩn bộ dữ liệu đích (`target_guideline_v1`)
1. **Hệ tọa độ:** `xyxy_pixel` (`x1, y1, x2, y2` theo pixel, làm tròn số nguyên trên ảnh **đã xoay đúng hướng chuẩn** theo `Rotation` / EXIF).
2. **Ràng buộc hình học hợp lệ:**
   - Mọi box đầu ra có `status=converted` và `ignore=false` bắt buộc thỏa:
     `0 <= x1 < x2 <= width` và `0 <= y1 < y2 <= height`
   - Chiều rộng box `(x2 - x1) >= 4 px` và chiều cao `(y2 - y1) >= 4 px` (tránh box suy biến quá nhỏ không thể dùng huấn luyện).
   - Nếu box nguồn bị lố nhẹ ra ngoài biên ảnh (hoặc do sai số làm tròn vượt `width`/`height`):
     - Với `tolerance_px = 0` (hoặc cấu hình cắt biên hợp lệ còn lại >= 50% diện tích): cắt gọn về `[0, W] x [0, H]` nếu sau khi cắt vẫn đạt kích thước tối thiểu; ngược lại đánh dấu `status=blocked`.
3. **Danh mục lớp đích (tối thiểu 2 lớp):**
   - `person`: người thật ngoài đời (nhận từ `Person`, `Man`, `Woman`, `Boy`, `Girl` khi **không** vi phạm cờ đặc biệt).
   - `car`: ô tô con / xe hơi chở khách (nhận từ `Car`, `Taxi` khi **không** vi phạm cờ đặc biệt).
4. **Quy tắc xử lý ngữ nghĩa & ca biên (`action` / `status`):**
   - **Vùng đám đông (`IsGroupOf=1`):** Không dùng để huấn luyện detector đơn lẻ $\rightarrow$ `status=review`, `ignore=true`, giữ tọa độ pixel để dùng làm vùng bỏ qua (`ignore region`), `target_class` để trống.
   - **Ảnh vẽ / tranh / tượng / màn hình (`IsDepiction=1`):** Không phải vật thể thật ngoài đường/đời $\rightarrow$ `status=blocked` (hoặc `review` nếu thuộc lớp người/xe cần kiểm duyệt lại — nhóm chốt cố định trong `mapping.csv` trước khi chạy `pool`), giải thích rõ ở cột `reason`.
   - **Góc nhìn từ bên trong vật thể (`IsInside=1`):** Không phù hợp cho bài toán phát hiện đối tượng bên ngoài $\rightarrow$ `status=blocked` (hoặc `review`), không đưa vào nhãn `converted`.
   - **Lớp gần nghĩa / ngoài phạm vi (`Van`, `Truck`, `Bus`, `Bicycle`, `Motorcycle`):**
     - `Van` / `Truck` / `Bus`: Tùy quy ước khóa trong `evidence/mapping.csv` (gợi ý: `Van`/`Truck`/`Bus` $\rightarrow$ `review` hoặc `blocked` với lý do khác loại xe con `car`, còn `Bicycle`/`Motorcycle` $\rightarrow$ `blocked` vì không thuộc lớp đích).

---

## 3. Quy tắc chia tập chống rò rỉ nhãn
- Dùng cột **`Author`** (hoặc mã người đăng/phiên thu) trong `validation-images-with-rotation.csv` làm `group_id` trong `data_manifest.csv`.
- **Tuyệt đối không** để ảnh của cùng một `Author` xuất hiện ở cả `role=dev` và `role=pool`.
- TV1 chốt `expected` cho các ca biên trên `pool` dựa solely vào tài liệu này; TV2 chỉ tinh chỉnh `convert_labels.py` trên `dev`, sau đó khóa phiên bản và chạy 1 lần trên `pool`.
