#!/usr/bin/env python3
"""Imagen OG (site/assets/og.png): sus tres cifras deben ser las de data/build.json y site/meta.json."""
import json, os, re, shutil, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import og


def data_stats():
    return og.stats_from_data(ROOT)


class TemplateTests(unittest.TestCase):
    def test_template_gets_current_numbers(self):
        st = data_stats()
        h = og.fill_template(st)
        foot = re.search(r'<div class="foot">(.*?)</div></div>', h, re.S).group(1)
        nums = [int(x) for x in re.findall(r"<b>(\d+)</b>", foot)]
        self.assertEqual(nums, [st["es"], st["count"], st["brands"]])
        self.assertNotIn("{{", h)

    def test_template_numbers_match_published_meta(self):
        st = data_stats()
        meta = json.loads((ROOT / "site/meta.json").read_text())
        self.assertEqual(st["es"], meta["canOperateInSpain"])
        self.assertEqual(st["count"], meta["active"])
        brands = json.loads((ROOT / "data/brands.json").read_text())["brands"]
        self.assertEqual(st["brands"], len(brands))


class ImageTests(unittest.TestCase):
    def test_published_og_is_base_outside_the_number_boxes(self):
        from PIL import Image
        base = Image.open(ROOT / "scripts/og-base.png").convert("RGB")
        cur = Image.open(ROOT / "site/assets/og.png").convert("RGB")
        self.assertEqual(base.size, (1200, 630))
        self.assertEqual(cur.size, (1200, 630))
        W, H = base.size
        bp, cp = base.load(), cur.load()
        outside = 0
        for y in range(H):
            for x in range(W):
                if bp[x, y] != cp[x, y] and not any(x0 <= x < x1 and y0 <= y < y1 for x0, y0, x1, y1 in og.STATS_BOXES):
                    outside += 1
        self.assertEqual(outside, 0, "og.png cambió fuera de los rectángulos de las cifras")

    def test_published_og_shows_current_numbers(self):
        if not og.find_renderer()[0]:
            self.fail("No hay Playwright 1.65.3 / Chromium headless shell r1255 para comprobar las cifras de og.png")
        with tempfile.TemporaryDirectory() as td:
            fresh = Path(td) / "og.png"
            self.assertTrue(og.build_og(out=fresh, strict=True))
            import os
            if os.environ.get("OG_DEBUG_OUT"):
                shutil.copy(fresh, os.environ["OG_DEBUG_OUT"])
            self.assertEqual(fresh.read_bytes(), (ROOT / "site/assets/og.png").read_bytes(),
                             "site/assets/og.png no coincide con la imagen generada con las cifras actuales")


if __name__ == "__main__":
    unittest.main()
