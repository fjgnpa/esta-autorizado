#!/usr/bin/env python3
"""meta.badDates no repite la misma fecha ilegible."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import bad_dates  # noqa: E402


class BadDatesTests(unittest.TestCase):
    def test_bad_dates_has_no_duplicate_entries(self):
        bag = []
        bad_dates.remember(bag, "endDate", "Payhound Limited")
        bad_dates.remember(bag, "endDate", "Payhound Limited")
        self.assertEqual(bag, [("endDate", "Payhound Limited")])
        self.assertEqual(bad_dates.duplicate_message(bag), "")
        self.assertEqual(len(bag), len({tuple(x) for x in bag}))

    def test_payhound_pair_is_rejected(self):
        # Lo que el doble parseo del CSV dejó en meta.badDates.
        published = [["endDate", "Payhound Limited"], ["endDate", "Payhound Limited"]]
        err = bad_dates.duplicate_message(published)
        self.assertIn("endDate='Payhound Limited'", err)
        self.assertIn("remember()", err)
        self.assertIn("scripts/bad_dates.py", err)

    def test_refresh_records_each_bad_date_once(self):
        src = (ROOT / "scripts/refresh.py").read_text(encoding="utf-8")
        self.assertIn('remember(STATS["badDates"], field, s)', src)
        self.assertNotIn('STATS["badDates"].append', src)
        self.assertNotIn(
            'csv_items = parse_esma((SRC/"CASPS.csv").read_text(encoding="utf-8-sig")) if (SRC/"CASPS.csv").exists() else []',
            src,
        )


if __name__ == "__main__":
    unittest.main()
