#!/usr/bin/env python3
"""Una fecha ilegible se anota una sola vez.

El CSV de ESMA se puede releer en el mismo refresco. El error (por ejemplo
la fecha de fin «Payhound Limited») ya se trata al dejarla vacía: no hace
falta listarlo dos veces en meta.badDates.
"""


def remember(bag, field, value):
    """Añade (campo, texto) si esa pareja no está ya."""
    item = (field, value)
    if item not in bag:
        bag.append(item)
    return bag


def duplicate_message(items):
    """Vacío si no hay repetidos. Si los hay, dice cómo dejar de generarlos."""
    seen, dups = set(), []
    for item in items:
        key = tuple(item)
        if key in seen and key not in dups:
            dups.append(key)
        seen.add(key)
    if not dups:
        return ""
    shown = ", ".join(f"{field}={value!r}" for field, value in dups)
    return (
        f"badDates repite {shown}. Anota cada fecha ilegible una sola vez con remember() "
        "(scripts/bad_dates.py): es el mismo error de ESMA y no hace falta listarlo dos veces."
    )
