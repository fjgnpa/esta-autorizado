"""cnmvListDate sale del PDF de la CNMV, no de una fecha escrita a mano.

Primero el ModDate del PDF (el día YYYYMMDD tal como está, sin pasar a UTC).
Si el PDF no lo trae, la cabecera Last-Modified de la descarga.
Si faltan los dos, el valor guardado no se toca.
"""
import datetime
import email.utils
import re

_MOD = re.compile(rb"/ModDate\s*\(\s*D:(\d{4})(\d{2})(\d{2})")
_FIELD = re.compile(r'("cnmvListDate"\s*:\s*")([^"]*)(")')


def _iso(year, month, day):
    try:
        return datetime.date(year, month, day).isoformat()
    except ValueError:
        return None


def mod_date(pdf_bytes):
    if not pdf_bytes:
        return None
    m = _MOD.search(pdf_bytes)
    if not m:
        return None
    return _iso(int(m.group(1)), int(m.group(2)), int(m.group(3)))


def http_date(headers):
    if not headers:
        return None
    raw = headers.get("Last-Modified")
    if not raw:
        return None
    try:
        return email.utils.parsedate_to_datetime(raw).date().isoformat()
    except (TypeError, ValueError, OverflowError):
        return None


def list_date(pdf_bytes, headers=None):
    """YYYY-MM-DD del listado, o None si no hay ModDate ni Last-Modified."""
    return mod_date(pdf_bytes) or http_date(headers)


def replace_list_date(text, iso_date):
    """Sustituye solo el valor de cnmvListDate. None si el campo no está."""
    if not _FIELD.search(text):
        return None
    return _FIELD.sub(r"\g<1>" + iso_date + r"\3", text, count=1)


def apply_list_date(text, pdf_bytes, headers=None):
    """(texto, aviso, fecha). Con aviso, el texto es el de entrada y no hay que escribirlo."""
    new = list_date(pdf_bytes, headers)
    if not new:
        return text, (
            "aviso: cnmvListDate no se toca: el PDF de la CNMV no trae ModDate "
            "y la descarga no trae Last-Modified"
        ), None
    updated = replace_list_date(text, new)
    if updated is None:
        return text, "aviso: data/editorial.json no tiene cnmvListDate; no se ha añadido", None
    return updated, "", new


def stale_message(saved, pdf_date):
    """Vacío si la fecha guardada es la del PDF. Si no, dice de dónde tiene que salir."""
    if not saved or not pdf_date or saved == pdf_date:
        return ""
    return (
        f"data/editorial.json tiene cnmvListDate {saved} ({_dmy(saved)}) "
        f"pero el PDF de la CNMV es del {_dmy(pdf_date)} ({pdf_date}). "
        "No lo edites a mano: scripts/refresh.py lo fija en cada refresco "
        "con el ModDate del PDF; si el PDF no lo trae, con la cabecera Last-Modified."
    )


def _dmy(iso):
    year, month, day = iso.split("-")
    return f"{day}/{month}/{year}"
