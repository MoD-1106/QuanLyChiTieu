# Data Model: CLI quản lý chi tiêu cá nhân

**Date**: 2026-12-12 | **Research**: [research.md](./research.md)

## Expense (Khoản chi): được lưu

| Field | Kiểu | Bắt buộc | Quy tắc |
|-------|------|----------|---------|
| `id` | int | có | ≥ 1, duy nhất, tăng dần; lấy từ `next_id` của file (R8) |
| `amount` | int | có | 1 ≤ amount ≤ 9_007_199_254_740_991; không bao giờ là `float` hay `bool` (R4, Nguyên tắc III) |
| `category` | str | có | Đã chuẩn hoá (NFC → strip → gộp khoảng trắng → casefold); không rỗng (R5) |
| `note` | str | có | Có thể là `""`; được `strip`; lưu nguyên văn Unicode |
| `created_at` | str | có | ISO 8601 giờ địa phương kèm độ lệch múi giờ, chính xác đến giây (R8) |

Bản này không có thao tác sửa hay xoá (FR-013), nên khoản chi đã ghi là bất biến và không có vòng
đời trạng thái.

## Category (Danh mục): suy ra, không lưu riêng

Danh mục chính là giá trị `Expense.category` đã chuẩn hoá. Một danh mục "tồn tại" khi có ít nhất
một khoản chi dùng nó.

**Khoá so khớp `Category.key`** (suy ra, không lưu; FR-008): lấy `Expense.category` (hoặc từ khoá
người dùng nhập, đã chuẩn hoá), rồi:

1. tách dấu bằng NFD và bỏ mọi ký tự dấu (Unicode loại `Mn`);
2. đổi `đ` thành `d`;
3. đổi `-` và `_` thành dấu cách, gộp khoảng trắng, `strip`.

Ví dụ `"ăn uống"`, `"an-uong"` và `"An_Uong"` đều có khoá `"an uong"`. Khoá rỗng thì trả lỗi
`INVALID_CATEGORY`.

Quy tắc dùng khoá:

- **Thêm**: nếu đã có khoản chi cùng khoá, khoản mới lấy `category` của khoản có `id` nhỏ nhất cùng
  khoá. Nếu chưa có, lấy dạng chuẩn hoá của từ khoá người dùng nhập.
- **Lọc** `list --category`: chọn các khoản có cùng khoá.
- **Tổng hợp**: gom nhóm theo khoá; tên hiển thị là `category` của khoản có `id` nhỏ nhất trong nhóm.
  Nhờ vậy, dữ liệu cũ từng lưu cả `"di-lai"` lẫn `"đi lại"` cũng được gộp làm một.

## CategorySummary (Bản tổng hợp danh mục): tính lúc chạy

| Field | Kiểu | Quy tắc |
|-------|------|---------|
| `category` | str | Tên đã chuẩn hoá |
| `total` | int | Tổng `amount` của các khoản thuộc danh mục |
| `count` | int | Số khoản thuộc danh mục, ≥ 1 |

Thứ tự sắp xếp: `total` giảm dần, nếu bằng nhau thì `category` tăng dần (FR-007).

## ListResult: tính lúc chạy

- `expenses`: các khoản chi theo thứ tự `id` tăng dần (cũng là thứ tự ghi); nếu có lọc thì chỉ
  gồm các khoản thuộc danh mục đó.
- `count`: số khoản trong `expenses`.
- `total`: tổng `amount` của `expenses`; bằng 0 khi danh sách rỗng.

## Lược đồ file dữ liệu (phiên bản 1)

```json
{
  "version": 1,
  "next_id": 3,
  "expenses": [
    {"id": 1, "amount": 50000, "category": "ăn uống", "note": "phở sáng",
     "created_at": "2026-12-12T07:30:00+07:00"},
    {"id": 2, "amount": 200000, "category": "đi lại", "note": "",
     "created_at": "2026-12-12T08:05:12+07:00"}
  ]
}
```

**Kiểm tra khi đọc** (vi phạm bất kỳ điều nào thì báo `DATA_FILE_CORRUPT` và không ghi đè file):

- Gốc là object và `version == 1`.
- `next_id` là int và lớn hơn mọi `id` trong danh sách.
- `expenses` là list; mỗi phần tử có đủ 5 trường với đúng kiểu; `amount` thoả quy tắc ở bảng trên.
- Các `id` không trùng nhau.

**File chưa tồn tại**: coi như `{"version": 1, "next_id": 1, "expenses": []}`. Các lệnh chỉ đọc
không tạo file; lệnh `add` tạo thư mục cha nếu cần.
