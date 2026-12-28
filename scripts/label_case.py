"""Los rótulos del sitio no van en mayúsculas.

docs/DESIGN.md: antetítulos y rótulos son texto pequeño normal, sin caja ni
mayúsculas. #17 quitó el uppercase de .kick y .mq-h, pero dejó
text-transform:uppercase en .ac-h, .tl h3, .ed-g dt y .tl-figs dt.
"""
import re

# Única excepción: la letra de servicio MiCA (a–j) se pinta en mayúscula.
_ALLOW = {".svc b"}
_UPPER = re.compile(r"text-transform\s*:\s*uppercase", re.I)
_RULE = re.compile(r"([^{}]+)\{([^{}]*)\}")


def uppercase_errors(css):
    errs = []
    for raw_sel, body in _RULE.findall(css):
        if not _UPPER.search(body):
            continue
        selectors = [s.strip() for s in raw_sel.split(",") if s.strip()]
        blocked = [s for s in selectors if s not in _ALLOW]
        if not blocked:
            continue
        shown = ", ".join(blocked)
        errs.append(
            f"site/assets/app.css: {shown} usa text-transform:uppercase. "
            "Los rótulos van en texto normal (docs/DESIGN.md). "
            "#17 dejó las mayúsculas en .ac-h, .tl h3, .ed-g dt y .tl-figs dt."
        )
    return errs
