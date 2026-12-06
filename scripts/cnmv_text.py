#!/usr/bin/env python3
"""El texto del listado CNMV sale del PDF en cada refresco.

data/sources/cnmv.txt se reescribe en write_snapshot, igual que el resto de
data/sources. No se edita a mano.
"""
import subprocess


def extract(pdf_bytes):
    """Texto de pdftotext -layout. El mismo comando que usa el refresco."""
    if not pdf_bytes:
        return ""
    proc = subprocess.run(["pdftotext", "-layout", "-", "-"], input=pdf_bytes, capture_output=True)
    return proc.stdout.decode("utf-8", "ignore")


def sync_error(saved, extracted):
    """Vacío si el txt guardado es el texto del PDF. Si no, dice cómo arreglarlo."""
    if saved == extracted:
        return ""
    return (
        "data/sources/cnmv.txt no coincide con el texto de data/sources/cnmv.pdf. "
        "No lo edites a mano: scripts/refresh.py lo reescribe en write_snapshot "
        "con pdftotext -layout, igual que el resto de data/sources."
    )
