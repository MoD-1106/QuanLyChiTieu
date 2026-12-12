# Quickstart & Validation: CLI quản lý chi tiêu cá nhân

**Contract**: [contracts/cli.md](./contracts/cli.md) | **Data model**: [data-model.md](./data-model.md)

## Yêu cầu

- Python ≥ 3.10. Không cần cài thêm gói nào.
- Chạy mọi lệnh từ thư mục gốc của repo.

## Chạy test

```bash
python -m unittest discover -s tests -t .
```

Kết quả mong đợi: toàn bộ test `OK`.

## Kiểm tra end-to-end thủ công

Để không đụng tới dữ liệu thật, các bước dưới đây dùng một file dữ liệu tạm. Lệnh đặt biến môi
trường theo cú pháp bash; trên PowerShell, dùng `$env:EXPENSE_TRACKER_FILE = "$env:TEMP\et-demo.json"`.

```bash
export EXPENSE_TRACKER_FILE="$(mktemp -d)/expenses.json"

python -m expense_tracker add 50000 "Ăn uống" -n "phở sáng"
python -m expense_tracker add 200000 "đi lại"
python -m expense_tracker add 30000 -c " ăn uống "   # -c vẫn dùng được, tương đương cách gõ trên
```

| # | Lệnh | Kết quả mong đợi | Liên quan |
|---|------|------------------|-----------|
| 1 | `list` | 3 khoản theo thứ tự ghi; `Tổng (3 khoản): 280.000 đ` | US2-1, FR-005 |
| 2 | `list -c "ĂN UỐNG"` | 2 khoản; `Tổng (2 khoản): 80.000 đ` | US2-2, FR-006, FR-008 |
| 3 | `list -c "không có"` | Danh sách rỗng, tổng 0 đ, mã thoát 0 | US2-3 |
| 4 | `summary` | `đi lại 200.000 đ` đứng trước `ăn uống 80.000 đ`; tổng cộng 280.000 đ | US3-1, FR-007 |
| 5 | `summary --json` | Một tài liệu JSON hợp lệ; `total` là `280000` (số nguyên) | US3-4, FR-009 |
| 6 | `add 12.5 -c x` | `Lỗi: ...` ở stderr; mã thoát 1; file không đổi | US1-3, FR-002 |
| 7 | `add -5 -c x --json` | stdout là `{"ok": false, "error": {"code": "INVALID_AMOUNT", ...}}`; mã thoát 1 | FR-009, FR-011 |
| 8 | Ghi rác vào file dữ liệu, rồi chạy `list` | Lỗi `DATA_FILE_CORRUPT`, mã thoát 3; nội dung file vẫn giữ nguyên | FR-012, SC-005 |

Ở bước 7, vì parser không có cờ nào trông giống số âm, argparse coi `-5` là tham số vị trí `AMOUNT`.
Giá trị này bị `parse_amount` từ chối, nên kết quả xác định là `INVALID_AMOUNT` với mã thoát 1.

Để xem mã thoát: dùng `echo $?` trên bash, hoặc `$LASTEXITCODE` trên PowerShell.

## Kiểm tra hiệu năng (SC-002)

Có một test tích hợp tạo sẵn 10.000 khoản chi trong thư mục tạm, rồi kiểm tra rằng mỗi lệnh `list`
và `summary` chạy xong trong dưới 1 giây.
