"""#17 quitó las mayúsculas de .kick y .mq-h; el resto de rótulos se quedó igual."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import label_case

# Fragmentos de site/assets/app.css en main tras #17 (5ad48831).
AFTER_17 = """
.ac-h{font-size:var(--fs-s);font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:var(--tx3);padding:8px 10px 4px}
.svc b{display:grid;place-items:center;flex:none;width:26px;height:26px;border-radius:8px;background:var(--accbg);color:var(--acc2);font-size:var(--fs-s);text-transform:uppercase;font-weight:750}
.tl h3{font-size:var(--fs-s);text-transform:uppercase;letter-spacing:.06em;color:var(--tx3);margin:18px 0 8px}
.ed-g dt{font-size:var(--fs-s);font-weight:650;letter-spacing:.04em;text-transform:uppercase;color:var(--tx3);margin-bottom:6px}
.tl-figs dt{font-size:var(--fs-s);font-weight:650;letter-spacing:.03em;text-transform:uppercase;color:var(--tx3);margin-bottom:4px;line-height:1.3}
"""


class LabelCaseTests(unittest.TestCase):
    def test_published_css_has_no_uppercase_labels(self):
        css = (ROOT / "site/assets/app.css").read_text()
        self.assertEqual(label_case.uppercase_errors(css), [])
        self.assertIn(".svc b{", css)
        self.assertIn("text-transform:uppercase", css.split(".svc b{", 1)[1].split("}", 1)[0])

    def test_leftover_uppercase_after_17_is_rejected(self):
        errs = label_case.uppercase_errors(AFTER_17)
        text = "\n".join(errs)
        self.assertGreaterEqual(len(errs), 4)
        for sel in (".ac-h", ".tl h3", ".ed-g dt", ".tl-figs dt"):
            self.assertIn(sel, text)
        self.assertNotIn(".svc b", text)
        self.assertIn("#17", text)
        self.assertIn("docs/DESIGN.md", text)

    def test_kick_uppercase_would_also_fail(self):
        drifted = ".kick{display:block;font-size:var(--fs-s);text-transform:uppercase}"
        errs = label_case.uppercase_errors(drifted)
        self.assertTrue(errs)
        self.assertIn(".kick", "\n".join(errs))


if __name__ == "__main__":
    unittest.main()
