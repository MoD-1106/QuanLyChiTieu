# CLI Contract: `expense_tracker`

**Date**: 2026-12-12 | **Data model**: [../data-model.md](../data-model.md)

Lệnh gọi: `python -m expense_tracker [--data-file PATH] <command> [options] [--json]`

- `--data-file PATH` là cờ toàn cục, đặt trước lệnh con. Nếu không có cờ này, công cụ dùng biến
  môi trường `EXPENSE_TRACKER_FILE`, rồi đến `~/.expense_tracker/expenses.json`.
- `--json` có ở mọi lệnh con (Nguyên tắc IV).
- Mọi văn bản được mã hoá UTF-8.

### Ngoại lệ: `-h` / `--help`

`-h/--help` (ở cấp gốc hoặc ở lệnh con) là trợ giúp cho người đọc, **không** phải một lệnh nghiệp
vụ, nên không thuộc hợp đồng JSON. Khi có `-h/--help`, công cụ luôn in trợ giúp dạng văn bản ra
stdout và trả mã thoát 0, kể cả khi có `--json` (ví dụ `add --help --json`). Script tự động không
được gọi `--help` rồi parse đầu ra như JSON.

## Mã thoát

| Mã | Ý nghĩa |
|----|---------|
| 0 | Thành công (kể cả khi danh sách rỗng) |
| 1 | Dữ liệu đầu vào không hợp lệ (`INVALID_AMOUNT`, `INVALID_CATEGORY`) |
| 2 | Sai cú pháp lệnh (`USAGE_ERROR`) |
| 3 | Lỗi file dữ liệu (`DATA_FILE_CORRUPT`, `DATA_FILE_IO`) |

## Lỗi

Ở chế độ văn bản, lỗi được in ra stderr dạng `Lỗi: <message>`, stdout để trống.

Ở chế độ `--json`, stdout chứa đúng một đối tượng như dưới đây, và stderr vẫn có dòng `Lỗi: ...`:

```json
{"ok": false, "error": {"code": "INVALID_AMOUNT", "message": "Số tiền phải là số nguyên dương (đồng)."}}
```

Các mã lỗi: `INVALID_AMOUNT`, `INVALID_CATEGORY`, `USAGE_ERROR`, `DATA_FILE_CORRUPT`,
`DATA_FILE_IO`.

Mọi `message` đều viết bằng tiếng Việt (FR-014), kể cả lỗi sai cú pháp lệnh do bộ phân tích tham số
sinh ra, ví dụ `thiếu tham số bắt buộc: amount`, `lệnh con không hợp lệ: 'nope' (chọn một trong:
add, list, summary)`, `tham số không nhận ra: --abc`. Trường `code` là hợp đồng ổn định; nội dung
`message` có thể đổi câu chữ.

## So khớp danh mục

Danh mục được so khớp theo khoá không dấu, như mô tả ở mục `Category.key` của data-model.md:
không phân biệt hoa/thường và khoảng trắng, bỏ dấu, `đ` coi như `d`, `-`/`_` coi như dấu cách.
Tên hiển thị luôn là dạng có dấu của lần nhập đầu tiên.

---

## `add`: thêm khoản chi (FR-001…FR-004)

```text
python -m expense_tracker add AMOUNT CATEGORY [--note NOTE] [--json]
python -m expense_tracker add AMOUNT --category CATEGORY [--note NOTE] [--json]
```

| Tham số | Bắt buộc | Mô tả |
|---------|----------|-------|
| `AMOUNT` | có | Số nguyên dương, chỉ gồm chữ số, ví dụ `50000` |
| `CATEGORY` (vị trí) hoặc `-c, --category` | đúng **một** trong hai | Tên danh mục; được chuẩn hoá trước khi lưu |
| `-n, --note` | không | Ghi chú; mặc định là chuỗi rỗng |

Quy tắc chọn danh mục:

- Chỉ có `CATEGORY` vị trí, hoặc chỉ có `-c`: dùng giá trị đó. Hai cách cho kết quả giống hệt nhau.
- Không có cả hai: `USAGE_ERROR`, mã thoát 2.
- Có cả hai (ví dụ `add 1000 "ăn uống" -c "đi lại"`): `USAGE_ERROR`, mã thoát 2, kể cả khi hai giá
  trị giống nhau.
- Lỗi cú pháp được phát hiện trước khi kiểm tra số tiền, nên `add -5` (thiếu danh mục) trả mã
  thoát 2. Còn `add -5 "ăn uống"` trả mã thoát 1 với `INVALID_AMOUNT`.

**Văn bản** (stdout, mã thoát 0):

```text
Đã thêm khoản chi #1: 50.000 đ | ăn uống | phở sáng | 2026-12-12T07:30:00+07:00
```

Khi ghi chú rỗng, phần `| <note>` được bỏ hẳn, không để lại hai dấu `|` liền nhau:

```text
Đã thêm khoản chi #2: 200.000 đ | đi lại | 2026-12-12T08:05:12+07:00
```

Ở chế độ `--json`, trường `note` vẫn luôn có mặt (là `""` khi rỗng).

**JSON**:

```json
{"ok": true, "expense": {"id": 1, "amount": 50000, "category": "ăn uống", "note": "phở sáng", "created_at": "2026-12-12T07:30:00+07:00"}}
```

Khi gặp lỗi, file dữ liệu giữ nguyên, không bị thay đổi.

---

## `list`: danh sách, có thể lọc (FR-005, FR-006)

```text
python -m expense_tracker list [--category CATEGORY] [--json]
```

**Văn bản** (mã thoát 0):

```text
  ID  Ngày        Danh mục   Số tiền     Ghi chú
   1  2026-12-12  ăn uống     50.000 đ   phở sáng
   3  2026-12-12  ăn uống     30.000 đ
Tổng (2 khoản): 80.000 đ
```

Khi không có khoản nào, công cụ in `Chưa có khoản chi nào.` và `Tổng (0 khoản): 0 đ`.

Bố cục cột chỉ mang tính minh hoạ. Test hợp đồng ở chế độ văn bản chỉ kiểm tra rằng mỗi khoản
xuất hiện và dòng tổng đúng; không kiểm tra độ rộng cột.

**JSON**:

```json
{"ok": true, "category": "ăn uống", "count": 2, "total": 80000,
 "expenses": [{"id": 1, "amount": 50000, "category": "ăn uống", "note": "phở sáng", "created_at": "..."},
              {"id": 3, "amount": 30000, "category": "ăn uống", "note": "", "created_at": "..."}]}
```

Trường `category` là `null` khi không lọc. Khi có lọc mà tìm thấy khoản chi, đó là tên hiển thị
của danh mục khớp được (ví dụ lọc `an-uong` thì trả về `"ăn uống"`). Khi có lọc mà không tìm thấy gì,
đó là dạng chuẩn hoá của từ khoá đã nhập.

---

## `summary`: tổng hợp theo danh mục (FR-007)

```text
python -m expense_tracker summary [--json]
```

**Văn bản** (mã thoát 0):

```text
Danh mục   Số khoản   Tổng
đi lại            1   200.000 đ
ăn uống           2    80.000 đ
Tổng cộng         3   280.000 đ
```

**JSON**:

```json
{"ok": true, "count": 3, "total": 280000,
 "categories": [{"category": "đi lại", "count": 1, "total": 200000},
                {"category": "ăn uống", "count": 2, "total": 80000}]}
```

`categories` được sắp theo `total` giảm dần, nếu bằng nhau thì theo `category` tăng dần. Khi
không có dữ liệu: `categories` là `[]`, còn `count` và `total` đều bằng 0.

---

## Tính ổn định

Các tên khoá JSON, mã lỗi và mã thoát ở trên là hợp đồng. Mọi thay đổi phá vỡ tương thích phải
được ghi lại ở đây và có test hợp đồng tương ứng (Nguyên tắc IV).
