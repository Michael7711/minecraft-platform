import unittest
from datetime import datetime, timedelta, timezone

from examples.rollback_points import Point, describe, rollback_choices

NOW = datetime(2026, 1, 1, 12, 0, tzinfo=timezone.utc)
WINDOW = timedelta(hours=2)


def point(minutes_ago, saved=True):
    return Point(f"p{minutes_ago}", NOW - timedelta(minutes=minutes_ago), saved)


class RollbackChoicesTest(unittest.TestCase):
    def test_newest_first_within_window(self):
        points = [point(m) for m in (130, 120, 60, 5, 30)]
        names = [p.name for p in rollback_choices(points, NOW, WINDOW, None)]
        self.assertEqual(names, ["p5", "p30", "p60", "p120"])

    def test_never_older_than_last_offsite_copy(self):
        points = [point(m) for m in (90, 45, 10)]
        offsite = NOW - timedelta(minutes=50)
        names = [p.name for p in rollback_choices(points, NOW, WINDOW, offsite)]
        self.assertEqual(names, ["p10", "p45"])

    def test_future_points_ignored(self):
        self.assertEqual(rollback_choices([point(-5)], NOW, WINDOW, None), [])

    def test_unsaved_points_are_labelled(self):
        self.assertEqual(describe(point(10), NOW), "10 min ago")
        self.assertIn("not saved", describe(point(10, saved=False), NOW))


if __name__ == "__main__":
    unittest.main()
