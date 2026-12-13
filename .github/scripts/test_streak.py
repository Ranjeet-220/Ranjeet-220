import unittest
from datetime import date
from xml.etree import ElementTree

from streak import DAY, render, streaks


class CalendarTests(unittest.TestCase):
    today = date(2026, 1, 3)

    def test_rolling_window_and_multiple_commits(self):
        counts = {self.today - days * DAY: n for days, n in [(0, 8), (1, 4), (364, 5), (365, 7)]}
        title = ElementTree.fromstring(render(counts, self.today))[0].text
        self.assertIn("Contributions: 17 · Active days: 3", title)

    def test_new_year_and_grace_day(self):
        counts = {self.today - days * DAY: 1 for days in (1, 2, 3, 5)}
        current, longest = streaks(counts, self.today)
        self.assertEqual(current, (3, self.today - DAY))
        self.assertEqual(current, longest)
        self.assertEqual(streaks(counts, self.today + DAY)[0], (0, None))

    def test_empty(self):
        self.assertEqual(streaks({}, self.today), ((0, None), (0, None)))


if __name__ == "__main__":
    unittest.main()
