"""Las cuatro frases de la pastilla de España, en un solo sitio.

La ficha (esb, stsmall, BST) y el buscador (esP en site/assets/app.js) tienen que
decir lo mismo, y esP tiene que mirar «pend» y «ret» antes que el flag e[4].
Antes de d52d96d una autorización retirada salía en verde. Antes de c507121 un
autorizado que aún no empieza salía como «España no notificada».
"""
import re

PUEDE = "Puede operar en España"
NO_NOTIF = "España no notificada"
RETIRADA = "Autorización retirada"
EMPIEZA = "Autorizado, empieza el"

PHRASES = (
    ("PUEDE", PUEDE),
    ("NO_NOTIF", NO_NOTIF),
    ("RETIRADA", RETIRADA),
    ("EMPIEZA", EMPIEZA),
)


def search_pill_errors(js):
    errs = []
    for _name, phrase in PHRASES:
        if phrase not in js:
            errs.append(
                f"site/assets/app.js no dice «{phrase}». "
                "Las frases están en scripts/status_text.py; esP tiene que usar exactamente esas."
            )
    m = re.search(r"esP=e=>(.*?);", js)
    body = m.group(1) if m else ""
    if not body:
        errs.append(
            "site/assets/app.js: falta esP. El buscador pinta la pastilla con las frases de scripts/status_text.py."
        )
        return errs
    ip, ir, ie = body.find("pend"), body.find("ret"), body.find("e[4]")
    if not (ip >= 0 and ir >= 0 and ie >= 0 and ip < ir < ie):
        errs.append(
            "site/assets/app.js: esP tiene que mirar «pend» y después «ret» antes del flag e[4]. "
            "Antes de d52d96d una autorización retirada salía en verde (esP solo miraba e[4]). "
            "Antes de c507121 un autorizado que aún no empieza salía como «España no notificada» "
            "(esP miraba «ret» y luego e[4], sin «pend»)."
        )
    return errs


def ficha_pill_errors(src):
    """esb, stsmall, BST y el resto de pastillas leen los nombres, no una segunda copia."""
    errs = []
    if "from status_text import" not in src or any(name not in src for name, _ in PHRASES):
        errs.append(
            "scripts/build_site.py tiene que importar PUEDE, NO_NOTIF, RETIRADA y EMPIEZA "
            "desde scripts/status_text.py."
        )
    blocks = (
        ("esb", r"def esb\(e\):.*?(?=\ndef )", ("PUEDE", "NO_NOTIF", "RETIRADA", "EMPIEZA")),
        ("stsmall", r"def stsmall\(e\):.*?(?=\ndef )", ("PUEDE", "RETIRADA", "EMPIEZA")),
        ("BST", r"BST = \{.*?\}", ("PUEDE", "NO_NOTIF", "RETIRADA")),
        ("ret_block", r"def ret_block\(\):.*?(?=\nhome = )", ("RETIRADA",)),
    )
    wanted = dict(PHRASES)
    for label, pattern, names in blocks:
        m = re.search(pattern, src, re.S)
        body = m.group(0) if m else ""
        if not body:
            errs.append(f"scripts/build_site.py: no encuentro {label}.")
            continue
        for name in names:
            phrase = wanted[name]
            if name not in body:
                errs.append(
                    f"scripts/build_site.py: {label} tiene que usar {name} («{phrase}») "
                    "de scripts/status_text.py, no una copia."
                )
            if phrase in body:
                errs.append(
                    f"scripts/build_site.py: {label} vuelve a escribir «{phrase}» a mano. Usa {name}."
                )
    # #10 dejó fuera ret_block, la leyenda de la portada y la pastilla de metodología.
    for name, phrase in PHRASES:
        if re.search(r"\}" + re.escape(phrase), src):
            errs.append(
                f"scripts/build_site.py vuelve a escribir «{phrase}» a mano en una pastilla. "
                f"Usa {name} de scripts/status_text.py."
            )
    return errs
