"""Text accounting stays deterministic and offline."""

import unittest

from context_xray.tokens import COUNT_METHOD, count_text


class TokenTests(unittest.TestCase):
    def test_empty_ascii_and_multibyte_round_up_by_utf8_bytes(self) -> None:
        for text, expected in (("", 0), ("12345", 2), ("a", 1), ("界界", 2), ("🙂", 1)):
            with self.subTest(text=text):
                self.assertEqual(count_text(text), expected)
        self.assertEqual(COUNT_METHOD, "utf8_bytes_div4_ceiling")

    def test_nontext_and_invalid_unicode_rejected(self) -> None:
        for value in (None, 3, b"abc", "\ud800"):
            with self.subTest(value=repr(value)), self.assertRaises((TypeError, ValueError)):
                count_text(value)  # type: ignore[arg-type]
