"""Ayudas para los títulos y las meta descriptions del sitio (sin efectos al importar)."""
import re


def dfit(cands, n=160):
    """Meta description sin cortes: recibe alternativas de más a menos completas (cada una es una frase entera y
    todas conservan la respuesta y «Datos a dd/mm/aaaa»); devuelve la primera que cabe, nunca recorta con «…»."""
    cands = [cands] if isinstance(cands, str) else cands
    for c in cands:
        if len(c) <= n: return c
    return cands[-1]
def tn1(name): return re.split(r"\s*\|\s*", name or "", maxsplit=1)[0].strip() or name
