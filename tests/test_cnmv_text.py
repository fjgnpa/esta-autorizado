#!/usr/bin/env python3
"""cnmv.txt tiene que ser el texto del PDF, reescrito en cada refresco."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import cnmv_text  # noqa: E402


class CnmvTextTests(unittest.TestCase):
    def test_refresh_rewrites_cnmv_txt_with_the_other_sources(self):
        src = (ROOT / "scripts/refresh.py").read_text(encoding="utf-8")
        self.assertIn("from cnmv_text import extract", src)
        body = src.split("def write_snapshot():", 1)[1].split("\nwrite_snapshot()", 1)[0]
        self.assertIn("for name, b in TMP.items()", body)
        self.assertIn('(SRC/"cnmv.txt").write_text(cnmv_txt)', body)

    def test_repo_cnmv_txt_matches_the_pdf(self):
        pdf = (ROOT / "data/sources/cnmv.pdf").read_bytes()
        saved = (ROOT / "data/sources/cnmv.txt").read_text(encoding="utf-8")
        extracted = cnmv_text.extract(pdf)
        self.assertEqual(cnmv_text.sync_error(saved, extracted), "")

    def test_frozen_text_is_rejected(self):
        # El txt de e731dab no trae a Abanca; el PDF actual sí.
        stale = "RELACIÓN DE PROVEEDORES DE SERVICIOS DE CRIPTOACTIVOS\n360 TREASURY SYSTEMS AG\n"
        extracted = cnmv_text.extract((ROOT / "data/sources/cnmv.pdf").read_bytes())
        self.assertIn("ABANCA", extracted)
        self.assertNotIn("ABANCA", stale)
        err = cnmv_text.sync_error(stale, extracted)
        self.assertIn("data/sources/cnmv.txt", err)
        self.assertIn("write_snapshot", err)
        self.assertIn("pdftotext -layout", err)


if __name__ == "__main__":
    unittest.main()
