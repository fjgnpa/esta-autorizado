#!/usr/bin/env python3
"""Identidad de un proveedor entre instantáneas del registro.

La clave de ficha (record_key) sigue siendo el LEI tal como viene, o el nombre si no hay LEI:
así data/slugs.json no cambia. Para saber si dos filas son el mismo proveedor se usa
same_provider: un LEI reparado (dígito de más o de menos, un punto final, o el código
vacío con el mismo nombre y el mismo país) no es una baja ni un alta.
"""
import re

def legal_name(x):
    return x.get("legalName") or x.get("l") or ""

def home_state(x):
    return (x.get("homeState") or x.get("h") or "").strip().upper()

def raw_lei(x):
    return (x.get("lei") or "").strip().upper()

def norm_name(s):
    return re.sub(r"\s+", " ", str(s or "").replace("\xa0", " ")).strip().lower()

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
    if norm_name(legal_name(a)) != norm_name(legal_name(b)):
        return False
    if not home_state(a) or home_state(a) != home_state(b):
        return False
    if ca and cb and len(ca) >= 18 and len(cb) >= 18 and not leis_related(ca, cb):
        return False
    return True

def diff_providers(prev, nxt):
    """Empareja filas del mismo proveedor. Devuelve (pares, bajas, altas)."""
    used = set()
    buckets = {}
    for i, b in enumerate(nxt):
        buckets.setdefault(record_key(b), []).append(i)
    pairs, pending = [], []
    for a in prev:
        cands = [i for i in buckets.get(record_key(a), []) if i not in used]
        if cands:
            i = cands[0]
            used.add(i)
            pairs.append((a, nxt[i]))
        else:
            pending.append(a)
    removed = []
    for a in pending:
        hit = next((i for i, b in enumerate(nxt) if i not in used and same_provider(a, b)), None)
        if hit is None:
            removed.append(a)
        else:
            used.add(hit)
            pairs.append((a, nxt[hit]))
    added = [b for i, b in enumerate(nxt) if i not in used]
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
