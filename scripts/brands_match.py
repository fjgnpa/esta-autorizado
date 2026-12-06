#!/usr/bin/env python3
"""Resolución y validación de data/brands.json contra las entidades del registro ESMA.

Resuelve cada marca por LEI (si se indica en "leis") o por nombre jurídico normalizado
(sin sensibilidad a espacios sobrantes, comas, puntos ni tildes), evitando que un cambio
tipográfico de ESMA deje una marca en «No figura» en silencio.
Uso: python3 scripts/brands_match.py [--verify-build data/build.json]
"""
import difflib
import json
import pathlib
import re
import sys
import unicodedata

R = pathlib.Path(__file__).resolve().parent.parent
LEI_RE = re.compile(r"^[A-Z0-9]{20}$")


def norm_legal(s):
    s = unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "", s)


def _words(s):
    s = unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode().lower()
    return set(re.findall(r"[a-z0-9]+", s))


def _slug(s):
    s = unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def _suggest(target, ents):
    nt = norm_legal(target)
    if not nt:
        return None
    by_norm = {norm_legal(e["l"]): e for e in ents if norm_legal(e["l"])}
    close = difflib.get_close_matches(nt, list(by_norm), n=1, cutoff=0.6)
    if close:
        e = by_norm[close[0]]
        lei = f" (LEI {e['lei']})" if e.get("lei") else ""
        return f"«{e['l']}»{lei}"
    return None


def _brand_matches_entity(brand_name, ent):
    nb = norm_legal(brand_name)
    if len(nb) < 4:
        return False
    if "." in brand_name:
        host = brand_name.lower().strip()
        return host in (ent.get("w") or "").lower() or nb in norm_legal(ent.get("n")) or nb in norm_legal(ent.get("l"))
    bwords = [w for w in re.findall(r"[a-z0-9]+", unicodedata.normalize("NFKD", brand_name).encode("ascii", "ignore").decode().lower()) if len(w) >= 2]
    if not bwords:
        return False
    comm_words = _words(ent.get("n"))
    legal_words = _words(ent.get("l"))
    if len(bwords) == 1:
        w = bwords[0]
        return w in comm_words or w in legal_words
    return all(w in comm_words for w in bwords) or all(w in legal_words for w in bwords)


def resolve_brands(brands_cfg, ents, nc=()):
    """Resuelve marcas contra ents y nc.

    Devuelve (brands, unresolved, unlinked_candidates):
    - brands: lista lista para data/build.json (y rellena ent["brands"]).
    - unresolved: lista de dicts {brand, kind, value, suggestion} para referencias rotas.
    - unlinked_candidates: lista de dicts {brand, matches} para marcas sin sociedad que ahora aparecen en ESMA.
    """
    by_lei = {e["lei"].upper(): e for e in ents if e.get("lei")}
    by_exact = {re.sub(r"\s+", " ", e["l"]).strip().lower(): e for e in ents}
    by_norm = {}
    for e in ents:
        by_norm.setdefault(norm_legal(e["l"]), []).append(e)

    brands, unresolved, unlinked_candidates = [], [], []
    for b in brands_cfg:
        hits = []
        seen_slugs = set()

        def add_hit(ent):
            if ent["slug"] not in seen_slugs:
                seen_slugs.add(ent["slug"])
                hits.append(ent)

        for lei in b.get("leis", []):
            key = str(lei or "").strip().upper()
            ent = by_lei.get(key)
            if ent:
                add_hit(ent)
            else:
                unresolved.append({
                    "brand": b["brand"],
                    "kind": "lei",
                    "value": lei,
                    "suggestion": None,
                })

        for ln in b.get("legalNames", []):
            exact_key = re.sub(r"\s+", " ", str(ln or "")).strip().lower()
            ent = by_exact.get(exact_key)
            if ent:
                add_hit(ent)
                continue
            norm_hits = by_norm.get(norm_legal(ln), [])
            if norm_hits:
                for h in norm_hits:
                    add_hit(h)
            else:
                unresolved.append({
                    "brand": b["brand"],
                    "kind": "legalName",
                    "value": ln,
                    "suggestion": _suggest(ln, ents),
                })

        for h in hits:
            if b["brand"] not in h["brands"]:
                h["brands"].append(b["brand"])

        want = {norm_legal(b["brand"])} | {norm_legal(x) for x in b.get("ncasp", [])}
        warn = [x for x in nc if norm_legal(x["n"]) in want or norm_legal(x["l"]) in want]
        if hits:
            st = "ok"
        elif b.get("state"):
            st = b["state"]
        elif b["category"] == "wallet":
            st = "autocustodia"
        elif b["category"] == "banco/neobanco/pagos":
            st = "sincripto"
        else:
            st = "nofigura"

        if not b.get("legalNames") and not b.get("leis") and b.get("category") != "wallet":
            cands = [e for e in ents if _brand_matches_entity(b["brand"], e)]
            if cands:
                unlinked_candidates.append({
                    "brand": b["brand"],
                    "matches": [(c["l"], c.get("lei", ""), c.get("h", "")) for c in cands[:3]],
                })

        brands.append({
            "b": b["brand"],
            "cat": b["category"],
            "e": [h["slug"] for h in hits],
            "status": st,
            "aliases": b.get("aliases", []),
            "src": b["source"],
            "note": b["note"],
            "warn": warn[:3],
        })

    return brands, unresolved, unlinked_candidates


def format_unresolved(unresolved):
    lines = []
    for u in unresolved:
        hint = (
            f" — coincidencia más cercana en ESMA: {u['suggestion']}. Actualiza data/brands.json (mejor aún añadiendo su LEI en \"leis\")"
            if u["suggestion"]
            else " — revisa si cambió de razón social o salió del registro y actualiza data/brands.json"
        )
        lines.append(f"{u['brand']}: {u['kind']} {u['value']!r} no coincide con ninguna entidad de ESMA{hint}")
    return lines


def validate_brands_schema(brands_cfg):
    errs = []
    seen_names, seen_slugs = set(), set()
    req = ("brand", "category", "legalNames", "source", "note")
    for i, b in enumerate(brands_cfg):
        for k in req:
            if k not in b:
                errs.append(f"data/brands.json[{i}]: falta el campo obligatorio {k!r}")
        name = b.get("brand", "")
        if not name:
            continue
        if name in seen_names:
            errs.append(f"data/brands.json: marca duplicada {name!r}")
        seen_names.add(name)
        sl = _slug(name)
        if sl in seen_slugs:
            errs.append(f"data/brands.json: slug duplicado {sl!r} (marca {name!r})")
        seen_slugs.add(sl)
        for lei in b.get("leis", []):
            if not LEI_RE.fullmatch(str(lei or "").strip().upper()):
                errs.append(f"data/brands.json ({name}): LEI inválido {lei!r} (debe tener 20 caracteres alfanuméricos)")
    return errs


def verify_build_brands(brands_cfg, build_data):
    """Comprueba que ninguna marca con legalNames/leis en data/brands.json quedó sin enlazar en data/build.json."""
    by_brand = {b["b"]: b for b in build_data.get("brands", [])}
    ents = build_data.get("ents", [])
    errs = []
    for b in brands_cfg:
        declared = list(b.get("legalNames") or []) + list(b.get("leis") or [])
        if not declared:
            continue
        built = by_brand.get(b["brand"])
        if not built or not built.get("e"):
            sugg = _suggest(declared[0], ents)
            hint = f" (en ESMA figura {sugg})" if sugg else ""
            errs.append(
                f"{b['brand']}: declara {declared!r} en data/brands.json pero quedó sin entidad en build.json "
                f"(status={built['status'] if built else 'ausente'}){hint}. "
                f"Usa scripts/brands_match.py en refresh.py y corrige el nombre/LEI en data/brands.json."
            )
    return errs


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    brands_cfg = json.loads((R / "data/brands.json").read_text(encoding="utf-8"))["brands"]
    build_path = R / "data/build.json"
    verify_build = None
    if "--verify-build" in argv:
        idx = argv.index("--verify-build")
        verify_build = pathlib.Path(argv[idx + 1]) if idx + 1 < len(argv) else build_path
    build_data = json.loads((verify_build or build_path).read_text(encoding="utf-8"))
    ents = [dict(e, brands=[]) for e in build_data["ents"]]

    errs = validate_brands_schema(brands_cfg)
    _, unresolved, unlinked = resolve_brands(brands_cfg, ents)
    errs.extend(format_unresolved(unresolved))
    if verify_build is not None:
        errs.extend(verify_build_brands(brands_cfg, build_data))

    if unlinked:
        print("aviso: marcas sin sociedad en data/brands.json que ahora coinciden con ESMA:")
        for u in unlinked:
            cand_txt = ", ".join(f"{l} ({h}, LEI {lei or '—'})" for l, lei, h in u["matches"])
            print(f"  - {u['brand']} -> {cand_txt}")

    if errs:
        print("ERROR en mapeo de marcas:")
        for e in errs:
            print("  -", e)
        return 1
    print(f"ok: {len(brands_cfg)} marcas verificadas sin referencias rotas ({len(unlinked)} candidatas nuevas en ESMA)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
