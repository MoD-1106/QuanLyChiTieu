# Research: CLI quản lý chi tiêu cá nhân

**Feature**: [spec.md](./spec.md) | **Plan**: [plan.md](./plan.md) | **Date**: 2026-12-12

Technical Context không còn mục NEEDS CLARIFICATION nào. Người dùng đã chọn stack (Python thuần,
file JSON, argparse, unittest). Tài liệu này ghi lại các quyết định thiết kế còn mở và lý do chọn.

## R1. Phiên bản Python tối thiểu

- **Decision**: Python ≥ 3.10. Máy phát triển đang chạy 3.13.7.
- **Rationale**: Từ 3.10 có `match`, cú pháp kiểu `X | None`, và `dataclass(slots=True)`. Các
  bản cũ hơn đã hết vòng đời hỗ trợ.
- **Alternatives considered**: 3.8+ (phải bỏ cú pháp kiểu mới, không có lợi gì thêm); 3.12+
  (loại một số máy không cần thiết).

## R2. Định dạng và vị trí file dữ liệu

- **Decision**: Một file JSON UTF-8 có cấu trúc `{"version": 1, "next_id": N, "expenses": [...]}`.
  Đường dẫn được chọn theo thứ tự ưu tiên:
  1. cờ `--data-file PATH`;
  2. biến môi trường `EXPENSE_TRACKER_FILE`;
  3. mặc định `~/.expense_tracker/expenses.json`.
- **Rationale**: Trường `version` cho phép đổi lược đồ về sau. Trường `next_id` giữ mã định danh
  luôn tăng. Biến môi trường và cờ dòng lệnh giúp test chạy trên thư mục tạm, không đụng dữ liệu
  thật. Dữ liệu cỡ 10.000 bản ghi chỉ khoảng 1–2 MB, đọc/ghi toàn bộ file mỗi lệnh vẫn nhanh.
- **Alternatives considered**: `sqlite3` (cũng thuộc thư viện chuẩn nhưng người dùng đã chọn
  JSON; nặng hơn mức cần); JSON Lines chỉ ghi nối (khó đảm bảo tính nguyên vẹn khi phải đánh
  `next_id`).

## R3. Ghi file an toàn (không để lại file nửa vời, không làm mất dữ liệu)

- **Decision**: Ghi dữ liệu ra file tạm trong cùng thư mục (dùng `tempfile.NamedTemporaryFile`
  với `delete=False`), gọi `flush` và `os.fsync`, rồi thay file cũ bằng `os.replace`. Nếu có lỗi,
  xoá file tạm. Khi đọc thấy file hỏng (JSON sai hoặc lược đồ sai), báo lỗi `DATA_FILE_CORRUPT`
  và không bao giờ ghi đè file đó.
- **Rationale**: `os.replace` thay file nguyên khối trên cả Windows và POSIX khi hai file cùng
  ổ đĩa, đáp ứng FR-012 và SC-005.
- **Alternatives considered**: ghi thẳng đè lên file cũ (bị ngắt giữa chừng sẽ mất dữ liệu);
  tạo bản sao `.bak` (thêm phức tạp mà không cần, vì `os.replace` đã đủ an toàn).

## R4. Phân tích và kiểm tra số tiền

- **Decision**: Chuỗi đầu vào được `strip` rồi phải khớp regex `^[0-9]+$`, sau đó chuyển bằng
  `int()`. Giá trị phải nằm trong khoảng 1 … 9.007.199.254.740.991 (2^53 − 1). Mọi trường hợp
  khác trả lỗi `INVALID_AMOUNT`.
- **Rationale**: Tuân thủ Nguyên tắc III: không đi qua `float`, không làm tròn. Không nhận dấu
  `-`, `+`, phần thập phân hay dấu phân cách. Giới hạn trên bảo đảm số tiền trong JSON vẫn chính
  xác khi được đọc bởi công cụ dùng số thực 64 bit (ví dụ JavaScript), vẫn dư sức cho hàng tỷ đồng.
  Khi đọc file, chỉ chấp nhận `int` thật, không chấp nhận `bool` hay `float`.
- **Alternatives considered**: `int(s)` trực tiếp (vẫn nhận `"+5"`, `" 5_000 "` và chữ số
  Unicode); `decimal.Decimal` (thừa, vì VND không có đơn vị lẻ).

## R5. Chuẩn hoá danh mục

- **Decision**: Chuẩn hoá Unicode NFC, `strip`, gộp các khoảng trắng liên tiếp thành một, rồi
  `casefold()`. Dạng đã chuẩn hoá được lưu và hiển thị. Nếu kết quả rỗng thì trả lỗi
  `INVALID_CATEGORY`.
- **Rationale**: Tiếng Việt gõ bằng các bộ gõ khác nhau có thể ra NFC hoặc NFD; nếu không chuẩn
  hoá, "ăn uống" có thể thành hai danh mục khác nhau. `casefold` so khớp hoa/thường đúng hơn
  `lower` với ký tự Unicode.
- **Alternatives considered**: lưu nguyên văn và chỉ chuẩn hoá khi so sánh (hiển thị không thống
  nhất, nhóm khi tổng hợp phức tạp hơn).

## R6. Hợp đồng `--json` và mã thoát

- **Decision**: Mọi lệnh con (`add`, `list`, `summary`) nhận `--json` qua một parser cha dùng
  chung. Hành vi:
  - Thành công: in đúng một đối tượng `{"ok": true, ...}` ra stdout.
  - Lỗi: in `{"ok": false, "error": {"code", "message"}}` ra stdout, đồng thời in thông điệp
    cho người đọc ra stderr.
  - Lỗi cú pháp lệnh: lớp con của `ArgumentParser` ghi đè `error()` để ném ngoại lệ; `main` kiểm
    tra `--json` có trong `argv` hay không để chọn cách định dạng.
  - Mã thoát: `0` thành công; `1` dữ liệu đầu vào không hợp lệ; `2` sai cú pháp lệnh (theo quy
    ước của argparse); `3` lỗi file dữ liệu.
  - JSON xuất với `ensure_ascii=False`; stdout và stderr được `reconfigure(encoding="utf-8")`.
  - Ngoại lệ: `-h/--help` không thuộc hợp đồng JSON. Trợ giúp luôn được in dạng văn bản ra stdout
    với mã thoát 0, kể cả khi có `--json`. `main` gọi `parse_args` trong `redirect_stdout` và bắt
    `SystemExit` để trả về mã thoát thay vì để ngoại lệ thoát ra (xem contracts/cli.md, mục
    "Ngoại lệ: `-h` / `--help`").
- **Rationale**: Nguyên tắc IV yêu cầu stdout chỉ chứa JSON và lỗi cũng phải có cấu trúc.
  Console Windows mặc định không dùng UTF-8, nên cần `reconfigure`.
- **Alternatives considered**: đặt `--json` ở cấp toàn cục trước lệnh con (khó dùng hơn; argparse
  không gộp cờ giữa parser cha và lệnh con một cách gọn gàng).

## R7. Hiển thị tiền ở chế độ văn bản

- **Decision**: Định dạng `f"{n:,}".replace(",", ".") + " đ"`, ví dụ `280.000 đ`.
- **Rationale**: Theo quy ước Việt Nam, xác định, không phụ thuộc `locale` của hệ điều hành.
- **Alternatives considered**: `locale.format_string` (phụ thuộc locale được cài trên máy, khó
  kiểm thử).

## R8. Thời điểm ghi và mã định danh

- **Decision**: `created_at` là chuỗi ISO 8601 giờ địa phương có độ lệch múi giờ, chính xác đến
  giây (`datetime.now().astimezone().isoformat(timespec="seconds")`). `id` là số nguyên lấy từ
  `next_id`, bắt đầu từ 1.
- **Rationale**: Đọc được, sắp xếp được, không mơ hồ về múi giờ. `id` số nguyên ngắn, dễ gõ nếu
  sau này có lệnh sửa/xoá.
- **Alternatives considered**: UUID (dài, không cần cho một người dùng); epoch (khó đọc).

## R9. Tổ chức kiểm thử

- **Decision**: Dùng `unittest` với ba nhóm:
  - `tests/unit`: kiểm tra số tiền, danh mục, định dạng tiền.
  - `tests/integration`: kho lưu trữ và các dịch vụ, chạy trên thư mục tạm.
  - `tests/contract`: gọi `cli.main(argv)` và bắt stdout/stderr, cộng thêm một vài test chạy
    `subprocess` thật để kiểm tra mã thoát và mã hoá ký tự.

  `main` nhận `argv` và các luồng xuất làm tham số để test được. Lệnh chạy:
  `python -m unittest discover -s tests -t .`
- **Rationale**: Nguyên tắc I (chạy bằng một lệnh) và Nguyên tắc II (không dùng pytest).
- **Alternatives considered**: chỉ test qua `subprocess` (chậm, khó chẩn đoán khi lỗi).
