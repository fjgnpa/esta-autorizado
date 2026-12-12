import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import entity_key  # noqa: E402

OLD = "984500457TABOA3BZ224"   # letra O
NEW = "984500457TAB0A3BZ224"   # cero


def snap(stem):
    return json.loads((ROOT / "data/snapshots" / f"{stem}.json").read_text(encoding="utf-8"))["items"]


class LeiAliasTests(unittest.TestCase):
    def test_alias_maps_corrected_lei_to_original(self):
        self.assertEqual(entity_key.canonical_lei(NEW), OLD)
        self.assertEqual(entity_key.record_key({"lei": NEW, "legalName": "Zap (Strike) Europe Limited"}), OLD)
        self.assertEqual(entity_key.record_key({"lei": OLD, "legalName": "Zap (Strike) Europe Limited"}), OLD)
        self.assertTrue(entity_key.same_provider({"lei": OLD, "l": "Zap (Strike) Europe Limited", "h": "MT"},
                                                 {"lei": NEW, "legalName": "Zap (Strike) Europe Limited", "homeState": "MT"}))

    def test_strike_lei_fix_is_neither_removal_nor_addition(self):
        pairs, removed, added = entity_key.diff_providers(snap("2026-12-03"), snap("2026-12-10"))
        names = lambda xs: [x["legalName"].strip() for x in xs]
        self.assertNotIn("Zap (Strike) Europe Limited", names(removed))
        self.assertNotIn("Zap (Strike) Europe Limited", names(added))
        self.assertEqual(len(added), 6)
        self.assertEqual(removed, [])

    def test_site_keeps_original_strike_ficha(self):
        b = json.loads((ROOT / "data/build.json").read_text(encoding="utf-8"))
        slugs = [e["slug"] for e in b["ents"] if "Strike" in e["l"]]
        self.assertEqual(slugs, ["zap-strike-europe-limited"])
        self.assertFalse([g for g in b.get("gone", []) if "Strike" in g["l"]])
        ch = next(c for c in b["changes"] if c["to"] == "2026-12-10")
        self.assertEqual(len(ch["added"]), 6)
        self.assertEqual(ch["removed"], [])
        self.assertTrue((ROOT / "site/p/zap-strike-europe-limited.html").exists())
        self.assertFalse((ROOT / "site/p/zap-strike-europe-limited-2.html").exists())
        page = (ROOT / "site/p/zap-strike-europe-limited.html").read_text(encoding="utf-8")
        self.assertNotIn("Ya no figura", page)
        self.assertNotIn("noindex", page)
        self.assertNotIn("apareció por primera vez en la instantánea del 10/12/2026", page)
        self.assertIn('href="../p/zap-strike-europe-limited.html"', (ROOT / "site/marca/strike.html").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
