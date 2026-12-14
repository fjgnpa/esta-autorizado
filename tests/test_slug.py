"""El slug de las fichas perdía la letra de la ö; el de las marcas no."""
import json, re, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from slug import slugify

# scripts/refresh.py antes de este cambio: encode ascii sin NFKD.
def _old_slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower().encode("ascii", "ignore").decode()).strip("-")


class SlugTests(unittest.TestCase):
    def test_umlaut_keeps_the_base_letter(self):
        self.assertEqual(slugify("Volksbank Raiffeisenbank Würzburg eG"), "volksbank-raiffeisenbank-wurzburg-eg")
        self.assertEqual(slugify("Países Bajos"), "paises-bajos")
        self.assertEqual(slugify("Bison (Börse Stuttgart)"), "bison-borse-stuttgart")
        self.assertEqual(slugify("Belayer ООD"), "belayer-d")

    def test_empty_name_still_gets_a_stable_suffix(self):
        self.assertEqual(slugify("", "x"), "e-9dd4e461")

    def test_old_slug_is_the_one_already_published(self):
        old = _old_slug("Volksbank Raiffeisenbank Würzburg eG")
        self.assertEqual(old, "volksbank-raiffeisenbank-wrzburg-eg")
        self.assertNotEqual(old, slugify("Volksbank Raiffeisenbank Würzburg eG"))
        slugs = json.loads((ROOT / "data/slugs.json").read_text())
        self.assertIn(old, slugs.values())

    def test_refresh_and_build_use_the_same_function(self):
        for name in ("scripts/refresh.py", "scripts/build_site.py"):
            src = (ROOT / name).read_text()
            self.assertNotIn("def slugify", src, name)
            self.assertIn("from slug import slugify", src, name)
