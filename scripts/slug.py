"""Un solo slug para fichas, marcas y países.

NFKD antes de quitar lo que no es ASCII: si no, la ö de Würzburg desaparece
(volksbank-raiffeisenbank-wrzburg-eg) en las fichas y se conserva en las marcas
(bison-borse-stuttgart). Los slugs ya guardados en data/slugs.json no se reescriben.
"""
import hashlib, re, unicodedata


def slugify(s, salt=""):
    t = unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode().lower()
    t = re.sub(r"[^a-z0-9]+", "-", t).strip("-")
    if t:
        return t
    return "e-" + hashlib.md5((salt or str(s) or "x").encode()).hexdigest()[:8]
