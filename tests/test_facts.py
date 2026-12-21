#!/usr/bin/env python3
"""El chequeo de hechos falla con el README y el sitemap que ya se publicaron mal."""
import json, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import facts

# Frases publicadas en main antes de este cambio (README y scripts/build_site.py).
OLD_README = """Web: https://fjgnpa.github.io/esta-autorizado/

- GitHub Actions (`.github/workflows/pages.yml`) refresca cada lunes y bajo demanda (opciones `offline` y `force`), y publica en GitHub Pages.

- `data/config.json`: `useCustomDomain: false` → `siteBaseGithub` (github.io). Para pasar a `registromica.es` basta `useCustomDomain: true` (o la variable de repositorio `SITE_BASE`), **después** de configurar el dominio en Pages y el DNS. Canónicas, sitemap, robots.txt, OG y textos legales salen de esa base. `deploy/CNAME` no se usa todavía.
"""
OLD_LEGAL = """priv = f\"\"\"<div class="wrap narrow legal"><header class="ph"><p class="eyebrow">Legal</p><h1>Política de privacidad</h1><p class="muted">Última actualización: 24/10/2026</p></header>
MAIN = [("", "1.0", "daily", M["date"]), ("aviso-legal.html", "0.1", "yearly", "2026-10-17"), ("privacidad.html", "0.1", "yearly", "2026-10-17")]
"""


class FactsTests(unittest.TestCase):
    def test_current_readme_and_legal_dates_pass(self):
        config = json.loads((ROOT / "data/config.json").read_text())
        workflow = (ROOT / ".github/workflows/pages.yml").read_text()
        src = (ROOT / "scripts/build_site.py").read_text()
        errs = facts.check_readme((ROOT / "README.md").read_text(), config, workflow)
        errs += facts.check_register_cadence(src, workflow)
        errs += facts.check_legal_source(src)
        self.assertEqual(errs, [])

    def test_old_readme_is_rejected(self):
        config = json.loads((ROOT / "data/config.json").read_text())
        workflow = (ROOT / ".github/workflows/pages.yml").read_text()
        errs = facts.check_readme(OLD_README, config, workflow)
        text = "\n".join(errs)
        self.assertIn("data/config.json", text)
        self.assertIn("github.io", text)
        self.assertIn("deploy/CNAME", text)
        self.assertIn("lunes y jueves", text)
        self.assertGreaterEqual(len(errs), 3)

    def test_old_newsletter_monday_only_is_rejected(self):
        workflow = (ROOT / ".github/workflows/pages.yml").read_text()
        old = '<h2>Los cambios del registro, cada lunes</h2>'
        errs = facts.check_register_cadence(old, workflow)
        text = "\n".join(errs)
        self.assertIn("lunes y jueves", text)
        self.assertIn("6f96460", text)
        self.assertIn("newsletter()", text)

    def test_newsletter_heading_must_follow_the_cron(self):
        # El chequeo de #11 solo rechazaba el <h2> exacto de entonces.
        # Cualquier otro titular que no dijera lunes y jueves pasaba.
        workflow = (ROOT / ".github/workflows/pages.yml").read_text()
        src = (ROOT / "scripts/build_site.py").read_text()
        self.assertEqual(facts.check_register_cadence(src, workflow), [])
        for drifted in (
            "<h2>Los cambios del registro, cada lunes.</h2>",
            "<h2>Los cambios del registro, cada semana</h2>",
            "<h2>Los cambios del registro, cada lunes y jueves.</h2>",
            "newsletter() sin titular",
        ):
            errs = facts.check_register_cadence(drifted, workflow)
            text = "\n".join(errs)
            self.assertTrue(errs, drifted)
            self.assertIn("lunes y jueves", text)
            self.assertIn("6f96460", text)

    def test_old_privacidad_lastmod_is_rejected(self):
        errs = facts.check_legal_source(OLD_LEGAL)
        text = "\n".join(errs)
        self.assertIn("LEGAL_UPDATED", text)
        self.assertIn("24/10/2026", text)
        self.assertIn("2026-10-17", text)
        self.assertIn("privacidad.html", text)


if __name__ == "__main__":
    unittest.main()
