import unittest
from pathlib import Path

from zastepstwa.parser import ParseError, parse_changes

FIXTURE = (Path(__file__).parent / "fixtures" / "plan_lekcji.html").read_text(encoding="utf-8")


class ParserTest(unittest.TestCase):
    def test_finds_only_changed_lessons(self) -> None:
        changes = parse_changes(FIXTURE)
        self.assertEqual([c.kind for c in changes], ["odwołane", "zastępstwo"])

    def test_cancelled_lesson(self) -> None:
        cancelled = parse_changes(FIXTURE)[0]
        self.assertEqual(cancelled.date, "2026-12-07")
        self.assertEqual(cancelled.lesson_no, 2)
        self.assertEqual((cancelled.time_from, cancelled.time_to), ("08:50", "09:35"))
        self.assertEqual(cancelled.subject, "Historia")
        self.assertEqual(cancelled.teacher, "Ewa Wiśniewska (s. 5)")

    def test_substitution_details(self) -> None:
        substitution = parse_changes(FIXTURE)[1]
        self.assertEqual(substitution.subject, "Fizyka")
        details = dict(substitution.details)
        self.assertEqual(details["Nauczyciel"], "Jan Kowalski")
        self.assertEqual(details["Sala"], "21")
        self.assertEqual(details["Data dodania"], "2026-12-06 19:12")

    def test_key_is_stable(self) -> None:
        self.assertEqual(parse_changes(FIXTURE)[1].key, parse_changes(FIXTURE)[1].key)

    def test_expired_session_raises(self) -> None:
        with self.assertRaises(ParseError):
            parse_changes("<html><h2 class='inside'>Brak dostępu</h2></html>")


if __name__ == "__main__":
    unittest.main()
