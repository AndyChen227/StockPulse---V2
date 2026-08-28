"""Tests for bounded-sample and collection-session labels."""

from pathlib import Path
import sys
import unittest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from stockpulse.sample_context import collection_session, sample_adequacy  # noqa: E402


class SampleContextTests(unittest.TestCase):
    def test_sample_adequacy_uses_honest_bounded_labels(self) -> None:
        self.assertEqual(sample_adequacy(0)["key"], "no_data")
        self.assertEqual(sample_adequacy(4)["key"], "insufficient")
        self.assertEqual(sample_adequacy(5)["key"], "limited")
        self.assertEqual(sample_adequacy(9)["key"], "limited")
        self.assertEqual(sample_adequacy(10)["key"], "full_daily_bounded")

    def test_collection_session_uses_eastern_time_across_dst(self) -> None:
        self.assertEqual(collection_session("2026-08-20T13:15:00+00:00"), "morning")
        self.assertEqual(collection_session("2026-08-20T22:00:00+00:00"), "evening")
        self.assertEqual(collection_session("2026-01-20T14:15:00+00:00"), "morning")
        self.assertIsNone(collection_session("not-a-time"))


if __name__ == "__main__":
    unittest.main()
