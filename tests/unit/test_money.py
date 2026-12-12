import unittest

from expense_tracker.errors import InvalidAmountError
from expense_tracker.money import MAX_AMOUNT, format_vnd, parse_amount


class ParseAmountTest(unittest.TestCase):
    def test_accepts_plain_digits(self):
        cases = {"50000": 50000, " 7 ": 7, "1": 1, "9007199254740991": 9007199254740991}
        for text, expected in cases.items():
            with self.subTest(text=text):
                value = parse_amount(text)
                self.assertEqual(value, expected)
                self.assertIs(type(value), int)

    def test_max_amount_is_2_pow_53_minus_1(self):
        self.assertEqual(MAX_AMOUNT, 2**53 - 1)

    def test_rejects_invalid_values(self):
        bad = ["0", "-5", "+5", "12.5", "1,000", "5_000", "abc", "", "   ", "٣", "9007199254740992", "1e3"]
        for text in bad:
            with self.subTest(text=text):
                with self.assertRaises(InvalidAmountError) as ctx:
                    parse_amount(text)
                self.assertEqual(ctx.exception.code, "INVALID_AMOUNT")
                self.assertEqual(ctx.exception.exit_code, 1)
                self.assertTrue(ctx.exception.message)

    def test_error_message_punctuation(self):
        # Hồi quy: dấu phẩy trong câu từng bị thay thành dấu chấm cùng với dấu phân cách hàng nghìn.
        with self.assertRaises(InvalidAmountError) as ctx:
            parse_amount("12.5")
        self.assertEqual(
            ctx.exception.message,
            "Số tiền phải là số nguyên dương (đồng), chỉ gồm chữ số, tối đa 9.007.199.254.740.991.",
        )


class FormatVndTest(unittest.TestCase):
    def test_format(self):
        self.assertEqual(format_vnd(0), "0 đ")
        self.assertEqual(format_vnd(999), "999 đ")
        self.assertEqual(format_vnd(280000), "280.000 đ")
        self.assertEqual(format_vnd(1234567890), "1.234.567.890 đ")


if __name__ == "__main__":
    unittest.main()
