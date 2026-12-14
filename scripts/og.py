"""Imagen OG (1200x630) de Registro MiCA: site/assets/og.png.

Se ejecuta sola al final de scripts/build_site.py (cada build y cada refresco), así que las tres cifras
de abajo («pueden operar en España», «proveedores activos», «marcas revisadas») salen siempre de
data/build.json. También se puede lanzar a mano: python3 scripts/og.py

Cómo se mantiene el diseño exacto:
- scripts/og-base.png es la imagen publicada desde el 17/10/2026 (cifras 208 / 373 / 114), en paleta de 256 colores.
- Se rellenan las cifras actuales en scripts/og.html y se rasteriza con el Chromium de Playwright 1.65.3
  (el mismo motor con el que se creó og-base.png).
- Solo se copian a la base los tres rectángulos de las cifras (STATS_BOXES), pasando cada píxel al color
  más cercano de la paleta de la base. Todo lo demás queda byte a byte igual que la base.
- Si las cifras no cambian, og.png sale idéntico (no hay commits de ruido).
Necesita Playwright + su Chromium y Pillow. Si falta alguno, o el rasterizador no es Playwright 1.65.3,
no se toca og.png y se avisa por pantalla (el resto del sitio se publica igual).
"""
import json, os, pathlib, subprocess, sys, tempfile

R = pathlib.Path(__file__).resolve().parent.parent
PLAYWRIGHT_VERSION = "1.65.3"          # versión con la que se rasterizó og-base.png
CHROMIUM_REVISION = "1255"             # Chromium 159.0.8154.6 (headless shell) de Playwright 1.65.3
BASE_STATS = {"es": 208, "count": 373, "brands": 114}   # cifras pintadas en scripts/og-base.png
# Rectángulos (x0, y0, x1, y1; x1/y1 excluidos) que contienen solo las cifras, no sus rótulos.
STATS_BOXES = [(60, 514, 315, 546), (318, 514, 525, 546), (525, 514, 592, 546)]


def stats_from_data(root=R):
    """Cifras que debe mostrar la imagen: pueden operar en España, proveedores activos, marcas revisadas."""
    M = json.load(open(root / "data/build.json"))["meta"]
    return {"es": int(M["es"]), "count": int(M["count"]), "brands": int(M["brands"])}


def fill_template(stats, root=R):
    L = json.load(open(root / "data/logos.json"))["brands"]
    return ((root / "scripts/og.html").read_text()
            .replace("{{ES}}", str(stats["es"])).replace("{{N}}", str(stats["count"]))
            .replace("{{B}}", str(stats["brands"])).replace("{{LOGO}}", L["Bit2Me"]["logo"]))


def find_renderer():
    """Devuelve ('python', exe) si hay un Python con Playwright, o ('shell', exe) si hay chrome-headless-shell."""
    cands = [sys.executable, os.environ.get("OG_PYTHON"), "/tmp/pwv/bin/python"]
    for exe in cands:
        if exe and pathlib.Path(exe).exists():
            r = subprocess.run([exe, "-c", "import playwright, importlib.metadata as m; print(m.version('playwright'))"],
                               capture_output=True, text=True)
            if r.returncode == 0:
                return "python", exe, r.stdout.strip()
    cache = pathlib.Path(os.environ.get("PLAYWRIGHT_BROWSERS_PATH") or (pathlib.Path.home() / ".cache/ms-playwright"))
    # Solo la revisión 1255 (Chromium 159.0.8154.6), la de Playwright 1.65.3 con la que se rasterizó og-base.png.
    for exe in [os.environ.get("OG_CHROME_SHELL")] + sorted(str(p) for p in cache.glob(f"chromium_headless_shell-{CHROMIUM_REVISION}/chrome-headless-shell-*/chrome-headless-shell")):
        if exe and pathlib.Path(exe).exists():
            return "shell", exe, None
    return None, None, None


# Sin suavizado LCD (subpíxel): en los runners de GitHub Chromium lo activa y los bordes de las cifras
# salen con franjas de color que, al pasar a la paleta de la base, se vuelven azules.
RENDER_ARGS = ["--disable-lcd-text"]

_PW_SNIPPET = r"""
import sys
from playwright.sync_api import sync_playwright
src, dst = sys.argv[1], sys.argv[2]
with sync_playwright() as p:
    b = p.chromium.launch(args=["--disable-lcd-text"]); pg = b.new_page(viewport={"width": 1200, "height": 630}, device_scale_factor=1)
    pg.goto(src); pg.wait_for_timeout(600); pg.screenshot(path=dst); b.close()
"""


def render(html, dst, root=R):
    kind, exe, ver = find_renderer()
    if not kind:
        raise RuntimeError("sin Playwright/Chromium para rasterizar la imagen OG")
    if kind == "python" and ver != PLAYWRIGHT_VERSION:
        raise RuntimeError(f"Playwright {ver} distinto de {PLAYWRIGHT_VERSION} (el de og-base.png): no se regenera og.png")
    tmp = root / "scripts/_og.html"   # en scripts/ para que las rutas relativas a ../site/assets funcionen
    tmp.write_text(html)
    try:
        if kind == "python":
            subprocess.run([exe, "-c", _PW_SNIPPET, tmp.as_uri(), str(dst)], check=True, capture_output=True)
        else:
            subprocess.run([exe] + RENDER_ARGS + ["--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1", "--window-size=1200,630",
                            "--virtual-time-budget=3000", f"--screenshot={dst}", tmp.as_uri()], check=True, capture_output=True)
    finally:
        tmp.unlink(missing_ok=True)
    return kind, ver


def _nearest_palette_map(src_rgb_bytes, pal):
    """Índice de paleta más cercano (distancia euclídea RGB) para cada color distinto del recorte. Sin numpy."""
    ncol = len(pal) // 3
    cols = [(pal[3 * i], pal[3 * i + 1], pal[3 * i + 2]) for i in range(ncol)]
    cache = {}
    out = bytearray(len(src_rgb_bytes) // 3)
    for k in range(0, len(src_rgb_bytes), 3):
        c = (src_rgb_bytes[k], src_rgb_bytes[k + 1], src_rgb_bytes[k + 2])
        i = cache.get(c)
        if i is None:
            r, g, b = c
            i = min(range(ncol), key=lambda j: (cols[j][0] - r) ** 2 + (cols[j][1] - g) ** 2 + (cols[j][2] - b) ** 2)
            cache[c] = i
        out[k // 3] = i
    return out


def compose(base_png, raw_png, out_png):
    """Copia los rectángulos de las cifras de raw_png sobre base_png (paleta), al color de paleta más cercano."""
    from PIL import Image
    base = Image.open(base_png)
    if base.mode != "P":
        raise RuntimeError("og-base.png debe estar en modo paleta (P)")
    raw = Image.open(raw_png).convert("RGB")
    if raw.size != base.size:
        raise RuntimeError(f"tamaño inesperado del render: {raw.size[0]}x{raw.size[1]}")
    pal = base.getpalette()[:768]
    idx = bytearray(base.tobytes())
    W = base.size[0]
    for (x0, y0, x1, y1) in STATS_BOXES:
        q = _nearest_palette_map(raw.crop((x0, y0, x1, y1)).tobytes(), pal)
        w = x1 - x0
        for row in range(y1 - y0):
            o = (y0 + row) * W + x0
            idx[o:o + w] = q[row * w:(row + 1) * w]
    out = Image.frombytes("P", base.size, bytes(idx))
    out.putpalette(base.getpalette())
    fd, tmp = tempfile.mkstemp(suffix=".png", dir=str(pathlib.Path(out_png).parent))
    os.close(fd)
    out.save(tmp, optimize=True)
    os.replace(tmp, out_png)


def build_og(root=R, out=None, strict=False):
    out = pathlib.Path(out) if out else root / "site/assets/og.png"
    stats = stats_from_data(root)
    try:
        from PIL import Image  # noqa: F401
    except Exception as ex:
        msg = f"aviso: imagen OG sin regenerar (falta Pillow: {ex})"
        if strict: raise
        print(msg); return False
    with tempfile.TemporaryDirectory() as td:
        raw = pathlib.Path(td) / "og-raw.png"
        try:
            kind, ver = render(fill_template(stats, root), raw, root)
        except Exception as ex:
            msg = f"aviso: imagen OG sin regenerar ({ex})"
            if strict: raise
            print(msg); return False
        compose(root / "scripts/og-base.png", raw, out)
    print(f"og.png ok: {stats['es']} pueden operar en España · {stats['count']} proveedores activos · {stats['brands']} marcas revisadas ({out.stat().st_size} bytes)")
    return True


if __name__ == "__main__":
    ok = build_og(strict="--strict" in sys.argv)
    sys.exit(0 if ok or "--strict" not in sys.argv else 1)
