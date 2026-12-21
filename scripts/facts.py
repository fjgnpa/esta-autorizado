#!/usr/bin/env python3
"""El README, el titular de la newsletter y las fechas legales tienen que coincidir con la configuración.

La web canónica sale de data/config.json y el calendario de
.github/workflows/pages.yml. La fecha de aviso legal y de privacidad sale de
LEGAL_UPDATED en scripts/build_site.py, usada a la vez en el HTML y en el sitemap.
"""
import json, re, sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def check_readme(readme, config, workflow):
    """Errores del README. Cada mensaje dice qué archivo hay que seguir."""
    errs = []
    custom = (config.get("siteBaseCustom") or "").rstrip("/")
    host = custom.split("//", 1)[-1].split("/", 1)[0]
    web = ""
    for line in readme.splitlines():
        if line.startswith("Web:"):
            web = line.split(":", 1)[1].strip()
            break
    if config.get("useCustomDomain"):
        if not host or host not in web:
            errs.append(
                f"README: la línea «Web:» tiene que ser la base canónica {custom or 'siteBaseCustom'} "
                "(data/config.json tiene useCustomDomain en true). No dejes github.io como dirección del sitio."
            )
        if "no se usa todavía" in readme:
            errs.append(
                "README: dice que deploy/CNAME no se usa todavía, pero useCustomDomain está activo "
                "y build_site.py copia deploy/CNAME al artefacto. Actualiza la sección Dominio."
            )
        if re.search(r"`useCustomDomain:\s*false`\s*→", readme):
            errs.append(
                "README: presenta `useCustomDomain: false` como el estado actual. "
                "El estado está en data/config.json; descríbelo desde ahí."
            )
    m = re.search(r'cron:\s*"([^"]+)"', workflow)
    days = set((m.group(1).split()[-1] if m else "").split(","))
    if {"1", "4"} <= days and not re.search(r"lunes y jueves", readme, re.I):
        errs.append(
            "README: .github/workflows/pages.yml refresca los lunes y los jueves "
            "(cron con los días 1 y 4). Di «lunes y jueves»; no dejes solo el lunes."
        )
    return errs


def check_register_cadence(build_src, workflow):
    """El titular de la newsletter sigue el cron. «cada lunes» se quedó al pasar a lunes y jueves."""
    m = re.search(r'cron:\s*"([^"]+)"', workflow)
    days = set((m.group(1).split()[-1] if m else "").split(","))
    if not ({"1", "4"} <= days):
        return []
    h2s = re.findall(r"<h2>(Los cambios del registro,[^<]*)</h2>", build_src)
    wanted = "Los cambios del registro, cada lunes y jueves"
    if not h2s:
        return [
            "scripts/build_site.py: newsletter() no tiene el <h2> «Los cambios del registro, …». "
            ".github/workflows/pages.yml refresca los lunes y los jueves (cron con los días 1 y 4, desde 6f96460). "
            f"El titular tiene que ser «{wanted}»."
        ]
    errs = []
    for h2 in h2s:
        if h2 != wanted:
            errs.append(
                f"scripts/build_site.py: newsletter() dice «{h2}». "
                ".github/workflows/pages.yml refresca los lunes y los jueves (cron con los días 1 y 4, desde 6f96460). "
                f"El titular tiene que ser «{wanted}»."
            )
    return errs


def check_legal_source(src):
    """La fecha visible y el lastmod del sitemap salen de LEGAL_UPDATED."""
    errs = []
    if "LEGAL_UPDATED" not in src:
        errs.append(
            "scripts/build_site.py: define LEGAL_UPDATED con la fecha de aviso-legal.html y privacidad.html "
            "y úsala en «Última actualización» y en el lastmod del sitemap. "
            "No escribas la fecha en los dos sitios: la de privacidad se quedó en 2026-10-17 en el sitemap y en 24/10/2026 en la página."
        )
    shown = dict(re.findall(
        r"<h1>(Aviso legal|Política de privacidad)</h1><p class=\"muted\">Última actualización: (\d{2}/\d{2}/\d{4})</p>",
        src))
    labels = {"aviso-legal.html": "Aviso legal", "privacidad.html": "Política de privacidad"}
    for page, label in labels.items():
        uses = src.count(f'LEGAL_UPDATED["{page}"]') + src.count(f"LEGAL_UPDATED['{page}']")
        if "LEGAL_UPDATED" in src and uses < 2:
            errs.append(
                f'scripts/build_site.py: {page} tiene que leer LEGAL_UPDATED["{page}"] en el HTML '
                "y en el lastmod del sitemap. Una sola fecha."
            )
        lit = re.search(r'\("%s"[^)]*?"(\d{4}-\d{2}-\d{2})"\)' % re.escape(page), src)
        if lit:
            errs.append(
                f"scripts/build_site.py: el lastmod de {page} está escrito a mano ({lit.group(1)}). "
                f'Usa LEGAL_UPDATED["{page}"] para que coincida con «Última actualización».'
            )
        raw = shown.get(label)
        if raw and lit:
            iso = date(int(raw[6:10]), int(raw[3:5]), int(raw[0:2])).isoformat()
            if iso != lit.group(1):
                errs.append(
                    f"scripts/build_site.py: {page} dice «Última actualización: {raw}» "
                    f"pero el sitemap usa {lit.group(1)}. Una sola fecha, en LEGAL_UPDATED."
                )
    return errs


def main():
    readme = (ROOT / "README.md").read_text()
    config = json.loads((ROOT / "data/config.json").read_text())
    workflow = (ROOT / ".github/workflows/pages.yml").read_text()
    src = (ROOT / "scripts/build_site.py").read_text()
    errs = check_readme(readme, config, workflow) + check_register_cadence(src, workflow) + check_legal_source(src)
    if errs:
        sys.stderr.write("hechos desfasados:\n" + "\n".join(f"- {e}" for e in errs) + "\n")
        return 1
    print("hechos: README, newsletter y fechas legales coinciden")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
