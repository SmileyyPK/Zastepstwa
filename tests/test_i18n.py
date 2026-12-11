"""Testy języka interfejsu: angielski domyślnie, polski do wyboru, zapis w ustawieniach."""

import json
import string
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from zastepstwa import i18n, storage
from zastepstwa.i18n import t


def placeholders(text: str) -> set[str]:
    return {name for _, name, _, _ in string.Formatter().parse(text) if name}


class TranslationsTest(unittest.TestCase):
    def tearDown(self) -> None:
        i18n.set_language("en")

    def test_default_language_is_english(self) -> None:
        self.assertEqual(i18n.DEFAULT_LANGUAGE, "en")
        self.assertEqual(storage.Config().language, "en")
        i18n.set_language(None)
        self.assertEqual(i18n.get_language(), "en")
        self.assertEqual(t("save"), "Save")

    def test_switching_to_polish_changes_texts(self) -> None:
        i18n.set_language("pl")
        self.assertEqual(i18n.get_language(), "pl")
        self.assertEqual(t("save"), "Zapisz")
        self.assertEqual(t("log_sent_new", count=3), "Nowe zmiany wysłane: 3.")
        self.assertEqual(i18n.weekdays()[2], "środa")
        i18n.set_language("en")
        self.assertEqual(t("check_now"), "Check now")
        self.assertEqual(i18n.weekdays()[2], "Wednesday")

    def test_unknown_language_falls_back_to_english(self) -> None:
        self.assertEqual(i18n.set_language("de"), "en")

    def test_every_key_exists_in_both_languages(self) -> None:
        self.assertEqual(set(i18n.STRINGS["en"]), set(i18n.STRINGS["pl"]))
        self.assertEqual(set(i18n.STRINGS), set(i18n.LANGUAGES))
        for language, texts in i18n.STRINGS.items():
            for key, text in texts.items():
                with self.subTest(language=language, key=key):
                    self.assertTrue(text.strip())

    def test_placeholders_match_between_languages(self) -> None:
        for key, english in i18n.STRINGS["en"].items():
            with self.subTest(key=key):
                self.assertEqual(placeholders(english), placeholders(i18n.STRINGS["pl"][key]))

    def test_weekdays_have_seven_days(self) -> None:
        for language in i18n.STRINGS:
            i18n.set_language(language)
            self.assertEqual(len(i18n.weekdays()), 7)


class LanguageSettingTest(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        app_dir = Path(tmp.name)
        for name, value in {"APP_DIR": app_dir, "CONFIG_FILE": app_dir / "config.json"}.items():
            patcher = mock.patch.object(storage, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def test_language_persists(self) -> None:
        storage.save_config(storage.Config(login="", language="pl"))
        self.assertEqual(json.loads(storage.CONFIG_FILE.read_text(encoding="utf-8"))["language"], "pl")
        self.assertEqual(storage.load_config().language, "pl")

    def test_old_settings_without_language_get_english(self) -> None:
        storage.CONFIG_FILE.write_text(json.dumps({"login": "", "webhook_url": "", "interval_minutes": 30}))
        config = storage.load_config()
        self.assertEqual(config.language, "en")
        self.assertEqual(config.interval_minutes, 30)

    def test_unknown_language_in_file_gets_english(self) -> None:
        storage.CONFIG_FILE.write_text(json.dumps({"language": "xx"}))
        self.assertEqual(storage.load_config().language, "en")


if __name__ == "__main__":
    unittest.main()
