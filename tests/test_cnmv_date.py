"""cnmvListDate se quedó en 20/10 cuando el PDF de la CNMV ya era del 30/11."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import cnmv_date  # noqa: E402

# ModDate real del listado que obligó a corregir 20/10 a mano: D:20261130115340+01'00'.
PDF_30_NOV = b"%PDF-1.4\n/ModDate (D:20261130115340+01'00')\n%%EOF"
OLD = '{\n "_doc": "no tocar",\n "reviewed": "2026-10-24",\n "cnmvListDate": "2026-10-20",\n "note": "visto el 20/10"\n}\n'


class CnmvDateTests(unittest.TestCase):
    def test_mod_date_is_the_list_date(self):
        self.assertEqual(cnmv_date.list_date(PDF_30_NOV, {"Last-Modified": "Tue, 20 Oct 2026 00:00:00 GMT"}), "2026-11-30")
        updated, aviso, new = cnmv_date.apply_list_date(OLD, PDF_30_NOV)
        self.assertEqual(aviso, "")
        self.assertEqual(new, "2026-11-30")
        self.assertIn('"cnmvListDate": "2026-11-30"', updated)
        self.assertNotIn('"cnmvListDate": "2026-10-20"', updated)
        self.assertIn('"reviewed": "2026-10-24"', updated)
        self.assertIn("visto el 20/10", updated)

    def test_october_date_with_november_pdf_is_rejected(self):
        err = cnmv_date.stale_message("2026-10-20", cnmv_date.list_date(PDF_30_NOV))
        self.assertIn("20/10/2026", err)
        self.assertIn("30/11/2026", err)
        self.assertIn("ModDate", err)
        self.assertIn("Last-Modified", err)
        self.assertEqual(cnmv_date.stale_message("2026-11-30", "2026-11-30"), "")

    def test_last_modified_is_the_fallback(self):
        pdf = b"%PDF-1.4 sin fecha"
        headers = {"Last-Modified": "Mon, 30 Nov 2026 10:53:40 GMT"}
        self.assertEqual(cnmv_date.list_date(pdf, headers), "2026-11-30")
        updated, aviso, new = cnmv_date.apply_list_date(OLD, pdf, headers)
        self.assertEqual((aviso, new), ("", "2026-11-30"))
        self.assertIn('"cnmvListDate": "2026-11-30"', updated)

    def test_missing_both_leaves_the_value(self):
        updated, aviso, new = cnmv_date.apply_list_date(OLD, b"%PDF-1.4", None)
        self.assertEqual(updated, OLD)
        self.assertIsNone(new)
        self.assertIn("no se toca", aviso)
        self.assertIn("ModDate", aviso)
        self.assertIn("Last-Modified", aviso)

    def test_refresh_writes_cnmv_list_date_from_the_pdf(self):
        src = (ROOT / "scripts" / "refresh.py").read_text(encoding="utf-8")
        self.assertIn("from cnmv_date import apply_list_date", src)
        body = src.split("def write_snapshot():", 1)[1].split("\nwrite_snapshot()", 1)[0]
        self.assertIn("stamp_cnmv_list_date()", body)
        fn = src.split("def stamp_cnmv_list_date(", 1)[1].split("\ndef ", 1)[0]
        self.assertIn('D/"editorial.json"', fn)
        self.assertIn("apply_list_date(", fn)
        self.assertIn("write_text", fn)
        self.assertIn("aviso", fn)


if __name__ == "__main__":
    unittest.main()
