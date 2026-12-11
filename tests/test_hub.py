"""SmileyyHub contract: --settings and --language are taken out of the arguments."""

import unittest

from zastepstwa.hub import parse


class HubArgsTest(unittest.TestCase):
    def test_nothing(self):
        args = parse([])
        self.assertFalse(args.settings)
        self.assertIsNone(args.language)
        self.assertEqual(args.rest, [])

    def test_settings_and_language(self):
        args = parse(["--language", "pl", "--settings"])
        self.assertTrue(args.settings)
        self.assertEqual(args.language, "pl")
        self.assertEqual(args.rest, [])

    def test_equals_form_and_case(self):
        self.assertEqual(parse(["--language=EN"]).language, "en")

    def test_unknown_language_is_ignored(self):
        args = parse(["--language", "de", "--settings"])
        self.assertIsNone(args.language)
        self.assertTrue(args.settings)

    def test_language_without_value(self):
        args = parse(["--language"])
        self.assertIsNone(args.language)
        self.assertEqual(args.rest, [])

    def test_other_arguments_stay(self):
        args = parse(["-psn_0_123", "--settings", "song.mp3"])
        self.assertEqual(args.rest, ["-psn_0_123", "song.mp3"])


class MainTest(unittest.TestCase):
    """__main__: --language zapisuje język, --settings trafia do okna, --once dalej działa."""

    def setUp(self):
        import tempfile
        from pathlib import Path
        from unittest import mock

        from zastepstwa import i18n, storage

        self.tmp = tempfile.TemporaryDirectory()
        folder = Path(self.tmp.name)
        for name, value in (("APP_DIR", folder), ("CONFIG_FILE", folder / "config.json")):
            patcher = mock.patch.object(storage, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.addCleanup(i18n.set_language, "en")
        self.addCleanup(self.tmp.cleanup)

    def test_hub_arguments(self):
        from unittest import mock

        from zastepstwa import __main__ as entry
        from zastepstwa.storage import load_config

        with mock.patch("zastepstwa.app.run") as run:
            entry.main(["--language", "pl", "--settings"])
        run.assert_called_once_with(open_settings=True)
        self.assertEqual(load_config().language, "pl")

    def test_once_still_works(self):
        from unittest import mock

        from zastepstwa import __main__ as entry

        with mock.patch("zastepstwa.app.run") as run, self.assertRaises(SystemExit):
            entry.main(["--once"])  # bez danych logowania: komunikat i wyjście
        run.assert_not_called()


if __name__ == "__main__":
    unittest.main()
