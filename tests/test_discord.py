import unittest
from pathlib import Path

from zastepstwa import i18n
from zastepstwa.discord import build_embed
from zastepstwa.parser import parse_changes

FIXTURE = (Path(__file__).parent / "fixtures" / "plan_lekcji.html").read_text(encoding="utf-8")


class EmbedTest(unittest.TestCase):
    def tearDown(self) -> None:
        i18n.set_language("en")

    def test_substitution_embed_in_english(self) -> None:
        i18n.set_language("en")
        embed = build_embed(parse_changes(FIXTURE)[1])
        self.assertEqual(embed["title"], "Zastępstwo — lesson 1 (08:00–08:45)")
        self.assertEqual(embed["description"], "📅 Tuesday, 08.12")
        self.assertEqual(embed["fields"][0]["name"], "Subject")
        # pola z dymka Librusa zostają po polsku
        self.assertIn({"name": "Sala", "value": "21", "inline": True}, embed["fields"])

    def test_substitution_embed_in_polish(self) -> None:
        i18n.set_language("pl")
        embed = build_embed(parse_changes(FIXTURE)[1])
        self.assertEqual(embed["title"], "Zastępstwo — lekcja 1 (08:00–08:45)")
        self.assertEqual(embed["description"], "📅 wtorek, 08.12")
        self.assertEqual(embed["fields"][0]["name"], "Przedmiot")
        self.assertIn({"name": "Sala", "value": "21", "inline": True}, embed["fields"])


if __name__ == "__main__":
    unittest.main()
