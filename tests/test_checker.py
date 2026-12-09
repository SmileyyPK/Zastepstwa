import unittest
from datetime import date

from zastepstwa.checker import upcoming_mondays


class CheckerTest(unittest.TestCase):
    def test_upcoming_mondays_from_wednesday(self) -> None:
        self.assertEqual(
            upcoming_mondays(2, today=date(2026, 12, 9)),
            [date(2026, 12, 7), date(2026, 12, 14)],
        )


if __name__ == "__main__":
    unittest.main()
