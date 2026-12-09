import unittest
from pathlib import Path

from zastepstwa.discord import build_embed
from zastepstwa.parser import parse_changes

FIXTURE = (Path(__file__).parent / "fixtures" / "plan_lekcji.html").read_text(encoding="utf-8")


class EmbedTest(unittest.TestCase):
    def test_substitution_embed(self) -> None:
        embed = build_embed(parse_changes(FIXTURE)[1])
        self.assertEqual(embed["title"], "Zastępstwo — lekcja 1 (08:00–08:45)")
        self.assertEqual(embed["description"], "📅 wtorek, 08.12")
        self.assertIn({"name": "Sala", "value": "21", "inline": True}, embed["fields"])


if __name__ == "__main__":
    unittest.main()
