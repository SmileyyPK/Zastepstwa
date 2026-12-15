import unittest

from classping import storage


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


class LegacyFolderTest(unittest.TestCase):
    """Dawna nazwa (Zastępstwa): ~/.zastepstwa przechodzi do ~/.classping."""

    def setUp(self) -> None:
        import shutil
        import tempfile
        from pathlib import Path
        self.base = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.base, True)

    def test_moves_old_folder(self) -> None:
        from classping.storage import migrate_legacy
        old, new = self.base / ".zastepstwa", self.base / ".classping"
        old.mkdir()
        (old / "seen.json").write_text("[]", encoding="utf-8")
        self.assertTrue(migrate_legacy(old, new))
        self.assertFalse(old.exists())
        self.assertEqual((new / "seen.json").read_text(encoding="utf-8"), "[]")

    def test_keeps_new_folder(self) -> None:
        from classping.storage import migrate_legacy
        old, new = self.base / ".zastepstwa", self.base / ".classping"
        old.mkdir()
        new.mkdir()
        self.assertFalse(migrate_legacy(old, new))
        self.assertTrue(old.exists())
