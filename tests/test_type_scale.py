"""#17 pasó el CSS a 4 tamaños; 14px y .7em se quedaron fuera de app.css."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import type_scale

OLD_JS = (
    'b[2]?`<p class="muted" style="margin:.7em 0 0;font-size:14px">${E(b[2])}</p>`:""'
)
OLD_BUILD = (
    '<span class="muted" style="font-weight:600;font-size:.7em">{len(v)}</span>'
)
OLD_HTML = '<h2>Exchange <span class="muted" style="font-weight:600;font-size:.7em">47</span></h2>'


class TypeScaleTests(unittest.TestCase):
    def test_published_sources_stay_on_the_scale(self):
        self.assertEqual(type_scale.type_scale_errors(type_scale.repo_sources(ROOT)), [])

    def test_leftover_14px_and_point_seven_em_are_rejected(self):
        sources = type_scale.repo_sources(ROOT)
        sources["site/assets/app.js"] = OLD_JS
        sources["scripts/build_site.py"] = OLD_BUILD
        sources["site/marcas.html"] = OLD_HTML
        errs = type_scale.type_scale_errors(sources)
        text = "\n".join(errs)
        self.assertIn("14px", text)
        self.assertIn(".7em", text)
        self.assertIn("site/assets/app.js", text)
        self.assertIn("scripts/build_site.py", text)
        self.assertIn("site/marcas.html", text)
        self.assertIn("#17", text)

    def test_css_pixel_size_is_rejected(self):
        sources = type_scale.repo_sources(ROOT)
        sources["site/assets/app.css"] = ".logo{font-size:17.5px}"
        errs = type_scale.type_scale_errors(sources)
        text = "\n".join(errs)
        self.assertIn("17.5px", text)
        self.assertIn("site/assets/app.css", text)


if __name__ == "__main__":
    unittest.main()
