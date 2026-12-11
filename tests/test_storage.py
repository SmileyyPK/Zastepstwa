import unittest

from zastepstwa import storage


class SecurityToolTest(unittest.TestCase):
    """Hasło na macOS: odczyt z wyniku `security find-generic-password -g`."""

    def test_plain_password(self):
        self.assertEqual(storage.parse_security_password('keychain: "x"\npassword: "abc 1"\n'), "abc 1")

    def test_hex_password_with_polish_letters(self):
        output = 'password: 0x7A61C5BCC3B3C582C487313233  "za\\305\\274\\303\\263\\305\\202\\304\\207123"'
        self.assertEqual(storage.parse_security_password(output), "zażółć123")

    def test_password_that_looks_like_hex(self):
        self.assertEqual(storage.parse_security_password('password: "0x12"'), "0x12")

    def test_no_password_line(self):
        self.assertIsNone(storage.parse_security_password("keychain: x"))

    def test_quote_escapes_backslash_and_quote(self):
        self.assertEqual(storage._quote('a"b\\c'), '"a\\"b\\\\c"')


if __name__ == "__main__":
    unittest.main()
