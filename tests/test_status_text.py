"""La pastilla del buscador se desincronizó dos veces de la ficha."""
import sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import status_text

# site/assets/app.js en el padre de d52d96d: una retirada con e[4] verdadero salía en verde.
BEFORE_RETIRADA = (
    'esP=e=>e[4]?`<span class="pill ok">${ck}Puede operar en España</span>`'
    ':`<span class="pill no">${xx}España no notificada</span>`;'
)
# site/assets/app.js en el padre de c507121: ya había retirada, pero un pendiente caía en «España no notificada».
BEFORE_PENDIENTE = (
    'const esP=e=>e[10]=="ret"?`<span class="pill no">${xx}Autorización retirada'
    '${e[11]?" · "+E(e[11]):""}</span>`:e[4]?`<span class="pill ok">${ck}Puede operar en España</span>`'
    ':`<span class="pill no">${xx}España no notificada</span>`;'
)


class StatusTextTests(unittest.TestCase):
    def test_current_search_and_ficha_match(self):
        js = (ROOT / "site/assets/app.js").read_text()
        src = (ROOT / "scripts/build_site.py").read_text()
        self.assertEqual(status_text.search_pill_errors(js), [])
        self.assertEqual(status_text.ficha_pill_errors(src), [])

    def test_retirada_used_to_render_green(self):
        errs = status_text.search_pill_errors(BEFORE_RETIRADA)
        text = "\n".join(errs)
        self.assertIn("Autorización retirada", text)
        self.assertIn("Autorizado, empieza el", text)
        self.assertIn("e[4]", text)
        self.assertIn("d52d96d", text)

    def test_pending_used_to_render_as_not_spain(self):
        errs = status_text.search_pill_errors(BEFORE_PENDIENTE)
        text = "\n".join(errs)
        self.assertIn("Autorizado, empieza el", text)
        self.assertIn("c507121", text)
        self.assertIn("pend", text)
