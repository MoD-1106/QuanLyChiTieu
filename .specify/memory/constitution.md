# SDD_test Constitution

## Core Principles

### I. Test-First (KHÔNG THƯƠNG LƯỢNG)

- Mọi thay đổi hành vi MUST bắt đầu bằng test: viết test → chạy và thấy test FAIL (Red) →
  viết mã tối thiểu để PASS (Green) → refactor khi test vẫn xanh.
- Không được merge mã sản phẩm nào thiếu test tương ứng đã từng fail trước khi mã được viết.
- Sửa lỗi MUST đi kèm một test tái hiện lỗi, được thêm trước bản sửa.
- Test MUST chạy được bằng một lệnh duy nhất của thư viện chuẩn (`python -m unittest`).

**Lý do**: Test viết trước định nghĩa hành vi mong muốn một cách kiểm chứng được và ngăn hồi quy.

### II. Chỉ dùng thư viện chuẩn Python

- Mã sản phẩm và mã test MUST chỉ import từ thư viện chuẩn Python; cấm mọi gói bên thứ ba
  (không `pip install`, không `requirements.txt` có phụ thuộc runtime hay test).
- Công cụ hỗ trợ ngoài mã (ví dụ trình soạn thảo, linter cá nhân) không được trở thành điều
  kiện bắt buộc để chạy hay kiểm thử dự án.
- Phiên bản Python tối thiểu MUST được ghi rõ trong tài liệu dự án.

**Lý do**: Không phụ thuộc giúp cài đặt tức thì, dễ tái lập, không rủi ro chuỗi cung ứng.

### III. Tiền là số nguyên, đơn vị đồng

- Mọi số tiền MUST được lưu trữ, tính toán và truyền giữa các thành phần dưới dạng số nguyên
  (`int`) biểu diễn số đồng Việt Nam. Cấm dùng `float` cho tiền ở bất kỳ tầng nào.
- Đầu vào tiền không phải số nguyên hợp lệ MUST bị từ chối với thông báo lỗi rõ ràng, không
  được làm tròn ngầm.
- Việc định dạng hiển thị (dấu phân cách hàng nghìn, hậu tố "đ") chỉ diễn ra ở tầng xuất ra;
  đầu ra `--json` MUST trả số tiền dạng số nguyên.

**Lý do**: Số thực gây sai số làm tròn; VND không có đơn vị lẻ nên số nguyên là chính xác tuyệt đối.

### IV. Giao diện CLI với chế độ --json

- Mọi lệnh MUST hỗ trợ cờ `--json`; khi bật, stdout chỉ chứa đúng một tài liệu JSON hợp lệ
  (UTF-8), không lẫn văn bản khác.
- Chế độ mặc định xuất văn bản dễ đọc cho người; lỗi MUST ghi ra stderr và trả mã thoát khác 0.
  Ở chế độ `--json`, lỗi MUST đồng thời được biểu diễn thành đối tượng JSON có cấu trúc.
- Cấu trúc JSON của mỗi lệnh là một hợp đồng: thay đổi phá vỡ tương thích MUST được ghi nhận
  và có test hợp đồng bao phủ.

**Lý do**: JSON cho phép tự động hoá và kiểm thử đầu ra chính xác; văn bản phục vụ người dùng.

## Ràng buộc kỹ thuật

- Ngôn ngữ: Python 3, chỉ thư viện chuẩn (xem Nguyên tắc II).
- Lưu trữ cục bộ trên máy người dùng; không gọi mạng.
- Mã hoá văn bản UTF-8 cho file dữ liệu và đầu ra, hỗ trợ đầy đủ tiếng Việt có dấu.

## Quy trình phát triển & cổng chất lượng

- Mỗi tác vụ trong `tasks.md` MUST liệt kê test cần viết trước tác vụ cài đặt tương ứng.
- Trước khi coi một tác vụ là xong: toàn bộ test PASS, không có import ngoài thư viện chuẩn,
  không có `float` trong luồng xử lý tiền, mọi lệnh mới có test cho cả đầu ra văn bản và `--json`.
- Review MUST kiểm tra tuân thủ bốn nguyên tắc cốt lõi; vi phạm phải được sửa hoặc ghi lý do
  trong mục Complexity Tracking của plan.

## Governance

- Hiến pháp này có hiệu lực cao hơn mọi quy ước khác của dự án.
- Sửa đổi MUST được đề xuất bằng văn bản, nêu lý do và tác động, và cập nhật file này cùng
  Sync Impact Report.
- Phiên bản theo semantic versioning: MAJOR khi bỏ/định nghĩa lại nguyên tắc; MINOR khi thêm
  nguyên tắc/mục hoặc mở rộng đáng kể; PATCH khi làm rõ câu chữ.
- Mỗi plan (`/speckit-plan`) MUST có bước Constitution Check đối chiếu bốn nguyên tắc.

**Version**: 1.0.0 | **Ratified**: 2026-12-12 | **Last Amended**: 2026-12-12
