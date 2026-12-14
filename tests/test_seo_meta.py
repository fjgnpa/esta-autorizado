#!/usr/bin/env python3
"""Títulos, meta descriptions y lastmod del sitio generado: sin cortes, sin «|» de ESMA y con la misma fecha que muestra cada página."""
import html, re, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from seo_meta import dfit, tn1

BASE = "https://registromica.es/"


class HelperTests(unittest.TestCase):
    def test_dfit_picks_first_that_fits_and_never_cuts(self):
        self.assertEqual(dfit(["a" * 161, "bb"]), "bb")
        self.assertEqual(dfit(["ccc", "dd"]), "ccc")
        self.assertEqual(dfit("x" * 200), "x" * 200)
        self.assertFalse(dfit(["a b " * 50, "c d " * 50]).endswith("…"))

    def test_first_trade_name_only(self):
        self.assertEqual(tn1("GCEX|GC Exchange"), "GCEX")
        self.assertEqual(tn1("Acheron | Acheron Trading"), "Acheron")
        self.assertEqual(tn1("Amdax B.V.|Amdax Group"), "Amdax B.V.")
        self.assertEqual(tn1("Coinbase"), "Coinbase")


class BuiltSiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        for d in ("scripts", "data", "site"):
            shutil.copytree(ROOT / d, cls.tmp / d, ignore=shutil.ignore_patterns("__pycache__", "*.pdf"))
        env = {"PATH": "/usr/bin:/bin:/usr/local/bin", "SITE_BASE": BASE}
        subprocess.run([sys.executable, str(cls.tmp / "scripts/build_site.py")], check=True, env=env, capture_output=True, cwd=cls.tmp)
        cls.site = cls.tmp / "site"
        cls.lastmod = {}
        for f in ("sitemap-paginas.xml", "sitemap-fichas.xml"):
            for u, d in re.findall(r"<loc>([^<]+)</loc><lastmod>([^<]+)</lastmod>", (cls.site / f).read_text()):
                cls.lastmod[u[len(BASE):]] = d

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def meta(self, text, pat):
        m = re.search(pat, text)
        return html.unescape(m.group(1)) if m else ""

    def test_descriptions_and_titles(self):
        self.assertGreater(len(self.lastmod), 500)
        for u in self.lastmod:
            t = (self.site / (u or "index.html")).read_text()
            desc = self.meta(t, r'<meta name="description" content="([^"]*)"')
            title = self.meta(t, r"<title>(.*?)</title>")
            self.assertTrue(desc and not desc.endswith("…") and "…" not in desc, (u, desc))
            self.assertLessEqual(len(desc), 160, (u, desc))
            self.assertNotIn("(inferida) (", desc, u)
            self.assertNotIn("|", title, u)
            self.assertNotIn("…", title, u)
            if u.startswith(("p/", "marca/")) or u in ("", "marcas.html", "proveedores.html") or u.startswith("pais/"):
                self.assertRegex(desc, r"\d\d/\d\d/\d{4}", (u, desc))

    def test_lastmod_matches_the_date_each_page_shows(self):
        for u, lm in self.lastmod.items():
            if not u.startswith(("p/", "marca/", "pais/")):
                continue
            t = (self.site / u).read_text()
            dms = re.findall(r'"dateModified":\s*"([^"]+)"', t)
            if dms:
                self.assertEqual(lm, max(dms), u)
            else:  # /pais/: sin JSON-LD con fecha; muestra «Registro ESMA a dd/mm/aaaa»
                d, m, y = re.search(r"Registro ESMA a (\d\d)/(\d\d)/(\d{4})", t).groups()
                self.assertGreaterEqual(lm, f"{y}-{m}-{d}", u)


if __name__ == "__main__":
    unittest.main()
