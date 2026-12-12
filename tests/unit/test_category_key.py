"""T035: khoá so khớp danh mục không dấu (data-model.md Category.key)."""

import unicodedata
import unittest

from expense_tracker.errors import InvalidCategoryError
from expense_tracker.models import category_key


class CategoryKeyTest(unittest.TestCase):
    def test_same_key_for_variants(self):
        for text in ["ăn uống", "an-uong", "An_Uong", "  ĂN   UỐNG ", "an uong", "ăn-uống"]:
            with self.subTest(text=text):
                self.assertEqual(category_key(text), "an uong")

    def test_d_stroke(self):
        self.assertEqual(category_key("đi lại"), "di lai")
        self.assertEqual(category_key("ĐI LẠI"), "di lai")
        self.assertEqual(category_key("di-lai"), "di lai")

    def test_nfd_equals_nfc(self):
        self.assertEqual(
            category_key(unicodedata.normalize("NFD", "ăn uống")),
            category_key(unicodedata.normalize("NFC", "ăn uống")),
        )

    def test_empty_key_rejected(self):
        for text in ["", "   ", "---", "_ - _"]:
            with self.subTest(text=repr(text)):
                with self.assertRaises(InvalidCategoryError):
                    category_key(text)


if __name__ == "__main__":
    unittest.main()
