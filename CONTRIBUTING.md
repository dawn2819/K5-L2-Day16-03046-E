# Hướng dẫn Git cho các thành viên nhóm 03046 (`heheheheh`)

Làm đúng quy trình dưới đây để mọi thành viên commit lên repo [dawn2819/K5-L2-Day16-03046-E](https://github.com/dawn2819/K5-L2-Day16-03046-E) mà **không bị ghi đè code của nhau**.

---

## 1. Cài đặt lần đầu (chạy 1 lần trên máy cá nhân)

### Bước 1: Nhờ Lead thêm quyền truy cập
Lead (`dawn2819`) vào GitHub repo $\rightarrow$ **Settings** $\rightarrow$ **Collaborators** $\rightarrow$ **Add people** $\rightarrow$ nhập GitHub username của từng thành viên. Thành viên kiểm tra email và bấm **Accept invitation**.

### Bước 2: Clone repo và cấu hình tên
```bash
git clone https://github.com/dawn2819/K5-L2-Day16-03046-E.git
cd K5-L2-Day16-03046-E

git config user.name "Ten-Hoac-Username-Cua-Ban"
git config user.email "email-github-cua-ban@example.com"
```

### Bước 3: Tạo môi trường Python & kiểm tra chạy thử
```bash
pip install -r requirements.txt
python src/validate_submission.py
pytest
```

---

## 2. Quy trình làm việc hàng ngày (Mỗi người 1 nhánh riêng)

**Không commit trực tiếp lên `main`** khi đang làm dở để tránh xung đột. Dùng đúng tên nhánh theo vai trò trong [TASKS.md](TASKS.md):
- Thành viên 1 (Data & Manifest): `feat/tv1-data-manifest`
- Thành viên 2 (Code & Overlay): `feat/tv2-pipeline-code`
- Thành viên 3 (Eval & Report): `feat/tv3-eval-report`

```bash
# 1. Luôn kéo bản mới nhất của main trước khi tạo/làm nhánh
git checkout main
git pull origin main

# 2. Tạo nhánh mới (lần đầu) hoặc chuyển sang nhánh của mình
git checkout -b feat/tv2-pipeline-code
# (Nếu nhánh đã tồn tại: git checkout feat/tv2-pipeline-code && git merge main)

# 3. Kiểm tra trước khi commit
python src/validate_submission.py
pytest

# 4. Stage, commit và push
git status
git add <ten-file-ban-sua>
git commit -m "feat(tv2): implement proposed label converter and geometry check"
git push -u origin feat/tv2-pipeline-code
```

Sau đó lên GitHub bấm **Compare & pull request** để gộp vào `main` (các thành viên khác review nhanh rồi **Merge pull request**).

---

## 3. Quy tắc bắt buộc (tránh bị chặn nghiệm thu)

1. **KHÔNG commit file CSV thô khổng lồ** (`data/raw/*.csv`, file nén `.zip`). `.gitignore` đã chặn sẵn, không dùng `git add -f` để ép thêm vào.
2. **KHÔNG commit ảnh chưa kiểm quyền** vào `data/selected/` hay `outputs/overlays/`. Mọi ảnh đưa lên repo phải có trong `data_manifest.csv` với `rights_status=allowed` và `share_allowed=yes`.
3. **KHÔNG sửa file của thành viên khác** nếu chưa báo trong nhóm (đặc biệt: không sửa `expected` để làm đẹp kết quả `proposed`).
4. **Trước khi push bản cuối:** Toàn bộ các dòng CSV phải lưu dạng **UTF-8**, giữ nguyên tên cột mẫu, và pass cả `python src/validate_submission.py` lẫn `pytest`.
