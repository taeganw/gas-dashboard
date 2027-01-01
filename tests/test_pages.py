import json
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import fetch_trends  # noqa: E402
import freshness  # noqa: E402


class Freshness(unittest.TestCase):
    def run_for(self, today):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "prices.json").write_text(json.dumps({"updated": "2027-01-01 02:00 PM UTC"}))
            (root / "index.html").write_text("<footer>Updated 2027-01-01 02:00 PM UTC \u00b7 regular</footer>")
            return freshness.main(root, today), (root / "index.html").read_text()

    def test_thresholds(self):
        rc, page = self.run_for(date(2027, 1, 1))
        self.assertEqual((rc, "Updated" in page), (0, True))
        rc, page = self.run_for(date(2027, 1, 2))
        self.assertEqual((rc, page), (0, "<footer>Prices from Jan 1 \u00b7 regular</footer>"))
        self.assertEqual(self.run_for(date(2027, 1, 3))[0], 2)


class Trends(unittest.TestCase):
    def test_gap_is_not_compared_with_a_much_older_day(self):
        history = [{"date": "2026-12-01", "price": 3.0}, {"date": "2027-01-01", "price": 3.5}]
        week, month, _ = fetch_trends.compute_trends(history, "2027-01-01")
        self.assertFalse(week["available"])
        self.assertTrue(month["available"])

    def test_small_gap_is_accepted(self):
        history = [{"date": "2026-12-23", "price": 3.0}, {"date": "2027-01-01", "price": 3.5}]
        self.assertTrue(fetch_trends.compute_trends(history, "2027-01-01")[0]["available"])


if __name__ == "__main__":
    unittest.main()
