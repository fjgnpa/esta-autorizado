#!/usr/bin/env python3
"""Bitget queda enlazada a Bitget EU GmbH, con el matiz de ESMA sobre la web todavía no operativa."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NOTE = (
    "Bitget EU GmbH figura en el registro MiCA de ESMA con España entre sus países de servicio. "
    "ESMA anota su web como www.bitget-eu.com (not yet operational), es decir, todavía no operativa; "
    "no consta que Bitget ya preste servicio en España."
)


class BitgetBrandTests(unittest.TestCase):
    def test_brands_json_links_bitget_eu_gmbh(self):
        brands = json.loads((ROOT / "data/brands.json").read_text(encoding="utf-8"))["brands"]
        bitget = next(b for b in brands if b["brand"] == "Bitget")
        self.assertEqual(bitget["legalNames"], ["Bitget EU GmbH"])
        self.assertEqual(bitget.get("leis"), ["529900K171H9MPC51120"])
        self.assertEqual(bitget["note"], NOTE)
        self.assertIn("Bitget EU", bitget["source"])

    def test_build_json_resolves_bitget(self):
        build = json.loads((ROOT / "data/build.json").read_text(encoding="utf-8"))
        brand = next(b for b in build["brands"] if b["b"] == "Bitget")
        self.assertEqual(brand["e"], ["bitget-eu-gmbh"])
        self.assertEqual(brand["status"], "ok")
        self.assertEqual(brand["note"], NOTE)
        ent = next(e for e in build["ents"] if e["slug"] == "bitget-eu-gmbh")
        self.assertIn("Bitget", ent["brands"])
        self.assertTrue(ent["es"])

    def test_brand_page_shows_register_status_and_esma_website_caveat(self):
        html = (ROOT / "site/marca/bitget.html").read_text(encoding="utf-8")
        self.assertIn("Bitget EU GmbH", html)
        self.assertIn("España entre sus países de servicio", html)
        self.assertIn(NOTE, html)
        self.assertIn("not yet operational", html)
        self.assertIn("no consta que Bitget ya preste servicio en España", html)
        self.assertNotIn("No. Bitget no figura en el registro MiCA", html)
        self.assertNotIn("Sí. Bitget puede prestar servicios cripto en España", html)
        self.assertNotIn("Bitget puede prestar servicios de criptoactivos en España", html)
        self.assertNotIn("Bitget opera en la UE a través de", html)
        main = html.split("Comprueba otras marcas", 1)[0]
        self.assertNotIn("Puede operar en España", main)

    def test_entity_page_keeps_the_same_esma_website_caveat(self):
        html = (ROOT / "site/p/bitget-eu-gmbh.html").read_text(encoding="utf-8")
        self.assertIn(NOTE, html)
        self.assertIn("not yet operational", html)
        self.assertNotIn("Sí: puede prestar servicios cripto en España", html)
        marcas = (ROOT / "site/marcas.html").read_text(encoding="utf-8")
        card = marcas.split('href="marca/bitget.html"', 1)[1].split("</a>", 1)[0]
        self.assertNotIn("Puede operar en España", card)
        self.assertIn("España notificada", card)


if __name__ == "__main__":
    unittest.main()
