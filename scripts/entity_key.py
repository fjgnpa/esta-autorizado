#!/usr/bin/env python3
"""Identidad de un proveedor entre instantáneas del registro.

La clave de ficha (record_key) sigue siendo el LEI tal como viene, o el nombre si no hay LEI:
así data/slugs.json no cambia. Si ESMA corrige un LEI por otro distinto (p. ej. una letra O
por un cero), data/editorial.json → «leiAliases» dice que el LEI nuevo es la misma sociedad
que el anterior: la clave usa el LEI anterior. Para saber si dos filas son el mismo proveedor se usa
same_provider: un LEI reparado (dígito de más o de menos, un punto final, o el código
vacío con el mismo nombre y el mismo país) no es una baja ni un alta. El sufijo
S.L.U., S.L. o S.A. no parte el nombre. Si varias filas comparten clave, se empareja
la del mismo nombre: un LEI copiado no se lleva por delante a la otra sociedad.
"""
import re

def legal_name(x):
    return x.get("legalName") or x.get("l") or ""

def home_state(x):
    return (x.get("homeState") or x.get("h") or "").strip().upper()

def _load_lei_aliases():
    """data/editorial.json → «leiAliases»: LEI corregido por ESMA → LEI anterior de la misma sociedad."""
    import json, pathlib
    p = pathlib.Path(__file__).resolve().parent.parent / "data" / "editorial.json"
    try:
        raw = json.loads(p.read_text(encoding="utf-8")).get("leiAliases") or {}
    except (OSError, ValueError):
        return {}
    out = {}
    for k, v in raw.items():
        if k.startswith("_") or not isinstance(v, str):
            continue
        k, v = k.strip().upper(), v.strip().upper()
        if k and v and k != v:
            out[k] = v
    return out

LEI_ALIASES = _load_lei_aliases()

def canonical_lei(lei):
    """LEI de la sociedad tras aplicar los alias (sigue la cadena, sin bucles)."""
    seen = set()
    while lei in LEI_ALIASES and lei not in seen:
        seen.add(lei)
        lei = LEI_ALIASES[lei]
    return lei

def raw_lei(x):
    return canonical_lei((x.get("lei") or "").strip().upper())

def norm_name(s):
    return re.sub(r"\s+", " ", str(s or "").replace("\xa0", " ")).strip().lower()

# Forma social al final del nombre. S.L.U. va antes que S.L., y S.A.U. antes que S.A.
_LEGAL_SUFFIX = re.compile(
    r"(?:[\s,]+(?:s\.?\s*l\.?\s*u\.?|s\.?\s*l\.?\s*l\.?|s\.?\s*a\.?\s*u\.?|s\.?\s*l\.?|s\.?\s*a\.?))+\.?$",
    re.I,
)

def name_stem(s):
    """Nombre jurídico sin S.L.U., S.L. o S.A. al final. La clave de ficha no usa esto."""
    n = norm_name(s)
    prev = None
    while n and n != prev:
        prev = n
        stripped = _LEGAL_SUFFIX.sub("", n).strip(" ,.")
        if not stripped:
            return prev
        n = stripped
    return n

def lei_core(s):
    return re.sub(r"[^A-Z0-9]", "", (s or "").upper())

def record_key(x):
    """Clave estable de ficha y de data/slugs.json. No la uses para detectar bajas."""
    lei = raw_lei(x)
    if lei:
        return lei
    return "name:" + norm_name(legal_name(x))

def leis_related(a, b):
    if not a or not b:
        return False
    if a == b:
        return True
    return min(len(a), len(b)) >= 18 and (a.startswith(b) or b.startswith(a))

def same_provider(a, b):
    """True si a y b son el mismo proveedor aunque el LEI haya cambiado de formato."""
    if record_key(a) == record_key(b):
        return True
    ca, cb = lei_core(raw_lei(a)), lei_core(raw_lei(b))
    if leis_related(ca, cb):
        return True
    if name_stem(legal_name(a)) != name_stem(legal_name(b)):
        return False
    if not home_state(a) or home_state(a) != home_state(b):
        return False
    if ca and cb and len(ca) >= 18 and len(cb) >= 18 and not leis_related(ca, cb):
        return False
    return True

def diff_providers(prev, nxt):
    """Empareja filas del mismo proveedor. Devuelve (pares, bajas, altas).

    Si varias filas comparten clave, gana la del mismo nombre normalizado.
    Una clave compartida no se cruza con otra sociedad: el resto, si sigue
    en la instantánea siguiente con el mismo nombre, se empareja por el nombre.
    """
    used_prev, used_next = set(), set()
    pairs = []

    def take(i, j):
        used_prev.add(i)
        used_next.add(j)
        pairs.append((prev[i], nxt[j]))

    prev_by, next_by = {}, {}
    for i, a in enumerate(prev):
        prev_by.setdefault(record_key(a), []).append(i)
    for j, b in enumerate(nxt):
        next_by.setdefault(record_key(b), []).append(j)

    for key, left in prev_by.items():
        right = next_by.get(key, [])
        for i in left:
            hit = next((j for j in right if j not in used_next and norm_name(legal_name(prev[i])) == norm_name(legal_name(nxt[j]))), None)
            if hit is not None:
                take(i, hit)
        left_left = [i for i in left if i not in used_prev]
        right_left = [j for j in right if j not in used_next]
        if len(left_left) == 1 and len(right_left) == 1:
            take(left_left[0], right_left[0])

    shared = {key for key, left in prev_by.items() if len({norm_name(legal_name(prev[i])) for i in left}) > 1}
    for i, a in enumerate(prev):
        if i in used_prev:
            continue
        cands = [j for j, b in enumerate(nxt) if j not in used_next and same_provider(a, b)]
        named = [j for j in cands if norm_name(legal_name(a)) == norm_name(legal_name(nxt[j]))]
        if named:
            take(i, named[0])
            continue
        if len(cands) == 1 and record_key(a) not in shared:
            take(i, cands[0])
            continue
        if record_key(a) in shared:
            by_name = [j for j, b in enumerate(nxt) if j not in used_next and norm_name(legal_name(a)) == norm_name(legal_name(b)) and home_state(a) and home_state(a) == home_state(b)]
            if len(by_name) == 1:
                take(i, by_name[0])

    removed = [a for i, a in enumerate(prev) if i not in used_prev]
    added = [b for j, b in enumerate(nxt) if j not in used_next]
    return pairs, removed, added

def identity_churn(removed, added):
    """Bajas y altas que en realidad son el mismo proveedor. El mensaje dice cómo arreglarlo."""
    msgs = []
    for a in removed:
        for b in added:
            if not same_provider(a, b):
                continue
            msgs.append(
                f"{legal_name(a)} ({home_state(a)}): el LEI pasó de {raw_lei(a) or 'vacío'} a {raw_lei(b) or 'vacío'} "
                "y no es una baja. Compara las instantáneas con diff_providers (scripts/entity_key.py); no uses la clave en bruto."
            )
    return msgs
