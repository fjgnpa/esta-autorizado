"""Un solo slug para fichas, marcas y países.

NFKD antes de quitar lo que no es ASCII: si no, la ö de Würzburg desaparece
(volksbank-raiffeisenbank-wrzburg-eg) en las fichas y se conserva en las marcas
(bison-borse-stuttgart). Los slugs ya guardados en data/slugs.json no se reescriben.
"""
import hashlib, re, unicodedata
from pathlib import Path

# refresh.py, antes de unificar: lower() y luego ASCII, sin NFKD. La ö desaparecía.
_OLD_ASCII = re.compile(r"""\.lower\(\)\s*\.encode\(\s*['"]ascii['"]""")
_USERS = ("scripts/refresh.py", "scripts/build_site.py")


def slugify(s, salt=""):
    t = unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode().lower()
    t = re.sub(r"[^a-z0-9]+", "-", t).strip("-")
    if t:
        return t
    return "e-" + hashlib.md5((salt or str(s) or "x").encode()).hexdigest()[:8]


def script_sources(root):
    root = Path(root)
    return {f"scripts/{p.name}": p.read_text() for p in sorted((root / "scripts").glob("*.py"))}


def duplicate_errors(sources):
    """Errores si un script vuelve a fabricar slugs por su cuenta.

    El test de #9 solo miraba refresh.py y build_site.py: otro script podía
    redefinir slugify o copiar el encode ASCII sin NFKD y CI no se enteraba.
    """
    errs = []
    for name, src in sources.items():
        if name == "scripts/slug.py":
            if "NFKD" not in src:
                errs.append(
                    "scripts/slug.py tiene que hacer NFKD antes de quitar lo que no es ASCII. "
                    "Sin eso, Würzburg vuelve a wrzburg."
                )
            continue
        if re.search(r"^def slugify\b", src, re.M):
            errs.append(
                f"{name} vuelve a definir slugify. El slug de fichas, marcas y países "
                "sale de scripts/slug.py."
            )
        if _OLD_ASCII.search(src):
            errs.append(
                f"{name} pasa el texto a ASCII sin NFKD (.lower().encode(\"ascii\")). "
                "Así refresh.py convertía Würzburg en wrzburg. Usa slugify de scripts/slug.py."
            )
    for name in _USERS:
        src = sources.get(name, "")
        if "from slug import slugify" not in src:
            errs.append(f"{name} tiene que importar slugify desde scripts/slug.py.")
    return errs
