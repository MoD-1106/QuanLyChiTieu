# expense_tracker: CLI quản lý chi tiêu cá nhân

Công cụ ghi chép chi tiêu chạy trên dòng lệnh, dành cho một người dùng, lưu dữ liệu cục bộ.

## Yêu cầu

- Python **≥ 3.10**
- Không cần cài thêm gói nào; công cụ chỉ dùng thư viện chuẩn

## Sử dụng

Chạy từ thư mục gốc của repo:

```bash
# Thêm khoản chi: số tiền là số nguyên (đồng), danh mục gõ ngay sau số tiền
python -m expense_tracker add 50000 "Ăn uống" -n "phở sáng"
python -m expense_tracker add 200000 "đi lại"
# ...hoặc dùng -c/--category, kết quả giống hệt (chỉ dùng một trong hai cách)
python -m expense_tracker add 30000 -c "ăn uống"

# Xem danh sách kèm tổng, có thể lọc theo danh mục
python -m expense_tracker list
python -m expense_tracker list -c "ăn uống"

# Tổng hợp theo danh mục, sắp từ lớn đến nhỏ
python -m expense_tracker summary
```

Ví dụ kết quả của `summary`:

```text
Danh mục   Số khoản       Tổng
đi lại            1  200.000 đ
ăn uống           1   50.000 đ
Tổng cộng         2  250.000 đ
```

### Chế độ JSON

Mọi lệnh đều nhận cờ `--json`. Khi có cờ này, stdout chỉ chứa đúng một tài liệu JSON, và số tiền
luôn là số nguyên:

```bash
python -m expense_tracker list -c "ăn uống" --json
# {"ok": true, "category": "ăn uống", "count": 1, "total": 50000, "expenses": [...]}
```

Khi có lỗi, stdout chứa `{"ok": false, "error": {"code": ..., "message": ...}}`, và thông điệp cho
người đọc được in ra stderr. Riêng `-h/--help` luôn in văn bản, kể cả khi có `--json`.

### Chuẩn hoá danh mục

Danh mục được so khớp **không phân biệt hoa/thường, khoảng trắng và dấu**. Chữ `đ` coi như `d`;
`-` và `_` coi như dấu cách. Tên hiển thị là dạng có dấu (chữ thường) của **lần nhập đầu tiên**:

```bash
python -m expense_tracker add 50000 "Ăn Uống"     # lưu là "ăn uống"
python -m expense_tracker add 30000 an-uong       # khớp, dùng lại "ăn uống"
python -m expense_tracker list -c an_uong         # tìm ra cả hai khoản
```

Lưu ý: những từ chỉ khác nhau về dấu (ví dụ "ăn" và "ân") cũng được coi là cùng một danh mục.

Mọi thông báo lỗi, kể cả lỗi gõ sai cú pháp lệnh, đều bằng tiếng Việt.

Ghi chú được giữ nguyên văn, trừ khoảng trắng ở đầu và cuối.

### Mã thoát và mã lỗi

| Mã thoát | Mã lỗi | Khi nào |
|----------|--------|---------|
| 0 | | Thành công, kể cả khi danh sách rỗng |
| 1 | `INVALID_AMOUNT`, `INVALID_CATEGORY` | Số tiền không phải số nguyên dương; danh mục rỗng |
| 2 | `USAGE_ERROR` | Sai cú pháp lệnh |
| 3 | `DATA_FILE_CORRUPT`, `DATA_FILE_IO` | File dữ liệu hỏng hoặc không đọc/ghi được |

Chi tiết đầy đủ nằm ở [contracts/cli.md](specs/001-expense-tracker-cli/contracts/cli.md).

### Vị trí file dữ liệu

Công cụ chọn file dữ liệu theo thứ tự ưu tiên sau:

1. Cờ `--data-file PATH`, đặt **trước** lệnh con, ví dụ `python -m expense_tracker --data-file d.json list`
2. Biến môi trường `EXPENSE_TRACKER_FILE`
3. Mặc định `~/.expense_tracker/expenses.json`

Mỗi lần lưu, dữ liệu được ghi ra file tạm rồi mới thay file cũ, nên nếu bị ngắt giữa chừng thì file
cũ vẫn còn nguyên. Nếu file dữ liệu bị hỏng, công cụ báo lỗi và không ghi đè lên file đó.

## Chạy test

```bash
python -m unittest discover -s tests -t .
```
