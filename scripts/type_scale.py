"""La escala tipográfica del sitio publicado tiene 4 tamaños, más --fs-logo.

docs/DESIGN.md: --fs-s 13 px, --fs-b 16 px, --fs-l 20 px, --fs-xl 32 px.
#17 pasó app.css a esas variables, pero dejó font-size:14px en app.js y
font-size:.7em en los recuentos de marcas.html (14 px sobre un h2 de 20 px).
"""
import re
from pathlib import Path

_FS = re.compile(r"font-size\s*:\s*([^;}{\"']+)", re.I)
_FONT = re.compile(r"(?<![\w-])font\s*:\s*([^;}{]+)", re.I)
_OK_SIZE = re.compile(
    r"^(?:inherit|var\(--fs-(?:s|b|l|xl|logo)\))$",
    re.I,
)
_OK_FONT = re.compile(
    r"^(?:inherit|(?:\d+\s+)?var\(--fs-(?:s|b|l|xl|logo)\)(?:/\S+)?(?:\s+.+)?)$",
    re.I,
)

SCAN = (
    "site/assets/app.css",
    "site/assets/app.js",
    "scripts/build_site.py",
    "site/marcas.html",
)


def _bad_sizes(text):
    bad = []
    for m in _FS.finditer(text):
        val = m.group(1).strip()
        if not _OK_SIZE.match(val):
            bad.append(val)
    return bad


def _bad_fonts(css):
    bad = []
    for m in _FONT.finditer(css):
        val = " ".join(m.group(1).split())
        if not _OK_FONT.match(val):
            bad.append(val)
    return bad


def type_scale_errors(sources):
    """sources: mapping path -> text. Missing keys are errors."""
    errs = []
    for name in SCAN:
        text = sources.get(name)
        if text is None:
            errs.append(f"falta {name} para comprobar la escala tipográfica.")
            continue
        for val in _bad_sizes(text):
            errs.append(
                f"{name}: font-size:{val} no está en la escala "
                "(--fs-s, --fs-b, --fs-l, --fs-xl, --fs-logo). "
                "#17 dejó font-size:14px en app.js y font-size:.7em en marcas.html."
            )
        if name.endswith(".css"):
            for val in _bad_fonts(text):
                errs.append(
                    f"{name}: font:{val} no usa la escala tipográfica de docs/DESIGN.md."
                )
    return errs


def repo_sources(root):
    root = Path(root)
    return {name: (root / name).read_text() for name in SCAN}
