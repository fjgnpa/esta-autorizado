#!/usr/bin/env python3
"""Aviso editorial de KuCoin (data/editorial.json → "notices"): aparece una sola vez, justo debajo del veredicto, con el enlace a la FMA."""
import json, re, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FMA = "https://www.fma.gv.at/en/announcement-fma-prohibits-kucoin-eu-exchange-gmbh-from-conducting-business-due-to-organisational-measures-to-be-implemented-regarding-the-observance-of-eu-sanctions-measures/"
TEXT = ("Aviso: el 07/12/2026 la FMA austriaca anunció una decisión de urgencia que prohíbe a KuCoin EU Exchange GmbH continuar su actividad "
        "con efecto inmediato. KuCoin EU la recurrió el 03/12/2026 y sostiene que no es firme. El registro MiCA de ESMA a 03/12/2026 todavía "
        "incluye a KuCoin EU Exchange GmbH como autorizada, con España entre sus países.")


class KuCoinNoticeTests(unittest.TestCase):
    def setUp(self):
        self.h = (ROOT / "site/marca/kucoin.html").read_text(encoding="utf-8")

    def test_notice_data_matches_approved_text(self):
        n = json.loads((ROOT / "data/editorial.json").read_text(encoding="utf-8"))["notices"]["kucoin"]
        self.assertEqual(n["text"], TEXT)
        self.assertEqual(n["link"], {"t": "Comunicado de la FMA", "u": FMA})

    def test_notice_renders_once_below_verdict(self):
        self.assertEqual(self.h.count(TEXT), 1)
        aside = f'<aside class="ed-note" role="note">{TEXT} <a href="{FMA}" rel="nofollow noopener noreferrer">[Comunicado de la FMA]</a></aside>'
        self.assertEqual(self.h.count(aside), 1)
        verdict_end = self.h.index("</section>", self.h.index('<section class="verdict'))
        self.assertLess(verdict_end, self.h.index(aside))
        self.assertLess(self.h.index(aside), self.h.index("Sociedades en el registro"))

    def test_esma_verdict_unchanged(self):
        self.assertIn("<h2>Sí. KuCoin puede prestar servicios cripto en España</h2>", self.h)

    def test_no_other_brand_page_has_a_notice(self):
        others = [p for p in (ROOT / "site/marca").glob("*.html") if p.name != "kucoin.html" and 'class="ed-note" role="note"' in p.read_text(encoding="utf-8")]
        self.assertEqual(others, [])


if __name__ == "__main__":
    unittest.main()
