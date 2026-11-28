#!/usr/bin/env python3
"""Sustituye el CTA "PÍDELO POR DM" de los posts 05, 06 y 07 de DAVAI COMBAT sports.

Motivo: la marca aún no vende, así que el botón no puede invitar a comprar.
  05 -> "DINOS TU COLOR"
  06 -> "DINOS TU COLOR"
  07 -> "ENTRA EN LA LISTA"

Los originales de /instagram/ NO se tocan; el resultado se guarda junto a este
script con el mismo nombre de archivo.

Parámetros del botón original (medidos píxel a píxel y ajustados por mínimos
cuadrados contra el render original):
  - rojo #E30613, fondo liso #0A0A0A
  - x de inicio 60, alto 60 px, radio de esquina 6 px
  - padding horizontal 26 px a cada lado
  - Oswald SemiBold (600) a 22 px, letter-spacing 4 px (también tras la última
    letra, como hace CSS), línea base a 40 px del borde superior del botón
  - ancho = 26 + avance del texto con tracking + 26, redondeado a px entero
    (original: 243 px)

Uso:
  python3 corregir_cta.py --font /ruta/oswald-latin-600-normal.woff
  python3 corregir_cta.py --font ... --check   # reproduce el botón viejo y mide el error
"""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO = Path(__file__).resolve().parents[5]
SRC_DIR = REPO / "instagram"
OUT_DIR = Path(__file__).resolve().parent

RED = (0xE3, 0x06, 0x13)
WHITE = (0xFF, 0xFF, 0xFF)
BTN_X = 60
BTN_H = 60
RADIUS = 6
PAD_X = 26
FONT_PX = 22
TRACK = 4.0
BASELINE = 40  # desde el borde superior del botón
SS = 4  # supersampling

PIEZAS = {
    "05_short_muaythai_colores.png": "DINOS TU COLOR",
    "06_rashguard_colores.png": "DINOS TU COLOR",
    "07_polo_4_colores.png": "ENTRA EN LA LISTA",
}
OLD_TEXT = "PÍDELO POR DM"


def is_red(px):
    return (np.abs(px[..., 0] - 227) < 12) & (px[..., 1] < 30) & (px[..., 2] < 40)


def find_button(arr):
    """Devuelve (x0, y0, x1, y1) inclusivos del botón rojo en la columna izquierda."""
    red = is_red(arr)
    # columna x=180 atraviesa el botón (entre letras puede haber blanco: usamos varias)
    cols = red[:, 70:290]
    rows = np.where(cols.sum(1) > 150)[0]
    rows = rows[rows > 1000]
    # bloque contiguo más bajo (tolerando huecos por el texto blanco)
    y1 = rows.max()
    y0 = y1
    while y0 - 1 >= 0 and (red[y0 - 1, 70:290].any() or arr[y0 - 1, 180, 1] > 120):
        y0 -= 1
    # extremo con antialias de esquina: fila superior real
    mid = (y0 + y1) // 2
    xs = np.where(red[mid, :600])[0]
    return int(xs.min()), int(y0), int(xs.max()), int(y1)


def sample_bg(arr, box):
    x0, y0, x1, y1 = box
    ring = np.concatenate([
        arr[y0 - 6:y0 - 2, x0 - 4:x1 + 30].reshape(-1, 3),
        arr[y1 + 2:y1 + 4, x0 - 4:x1 + 30].reshape(-1, 3),
        arr[y0:y1, x1 + 3:x1 + 30].reshape(-1, 3),
        arr[y0:y1, x0 - 6:x0 - 2].reshape(-1, 3),
    ])
    vals, counts = np.unique(ring, axis=0, return_counts=True)
    bg = tuple(int(v) for v in vals[counts.argmax()])
    spread = np.abs(ring.astype(int) - np.array(bg)).max()
    return bg, int(spread)


def text_advance(font, text):
    # avance con kerning (como el navegador) + tracking tras cada letra
    return font.getlength(text) + TRACK * len(text)


def render_button(text, font_path):
    """Botón RGBA a tamaño final, dibujado a SS× y reducido con filtro caja."""
    f_big = ImageFont.truetype(str(font_path), FONT_PX * SS)
    f_1x = ImageFont.truetype(str(font_path), FONT_PX)
    w = int(round(PAD_X * 2 + text_advance(f_1x, text)))
    W, H = w * SS, BTN_H * SS
    shape = Image.new("L", (W, H), 0)
    ImageDraw.Draw(shape).rounded_rectangle((0, 0, W - 1, H - 1), radius=RADIUS * SS, fill=255)
    glyphs = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(glyphs)
    for i, ch in enumerate(text):
        # posición = avance del prefijo (incluye kerning) + tracking acumulado
        x = PAD_X * SS + f_big.getlength(text[:i]) + TRACK * SS * i
        d.text((x, BASELINE * SS), ch, font=f_big, fill=255, anchor="ls")
    shape = shape.reduce(SS)
    glyphs = glyphs.reduce(SS)
    btn = Image.new("RGBA", (w, BTN_H), RED + (0,))
    btn.putalpha(shape)
    white = Image.new("RGBA", (w, BTN_H), WHITE + (255,))
    white.putalpha(Image.fromarray(np.minimum(np.array(glyphs), np.array(shape))))
    btn.alpha_composite(white)
    return btn


def process(name, text, font_path, check=False):
    src = SRC_DIR / name
    img = Image.open(src).convert("RGB")
    arr = np.array(img)
    box = find_button(arr)
    x0, y0, x1, y1 = box
    assert x0 == BTN_X and y1 - y0 + 1 == BTN_H, f"{name}: botón inesperado {box}"
    bg, spread = sample_bg(arr, box)
    assert spread <= 2, f"{name}: el fondo alrededor no es liso (desv. {spread})"

    out = img.copy()
    # Tapar el botón viejo (con 1 px de margen para borrar el antialias)
    ImageDraw.Draw(out).rectangle((x0 - 1, y0 - 1, x1 + 1, y1 + 1), fill=bg)
    btn = render_button(OLD_TEXT if check else text, font_path)
    canvas = out.convert("RGBA")
    canvas.alpha_composite(btn, (BTN_X, y0))
    out = canvas.convert("RGB")

    if check:
        a = np.array(out).astype(int)
        b = arr.astype(int)
        diff = np.abs(a - b)[y0 - 2:y1 + 3, x0 - 2:x1 + 3]
        print(f"[check] {name}: dif. media {diff.mean():.2f}, máx {diff.max()}, "
              f"px >40: {(diff.max(2) > 40).sum()}")
        return

    dst = OUT_DIR / name
    out.save(dst, optimize=True)
    # comprobación: fuera de la zona del botón (viejo o nuevo) nada cambia
    a = np.array(out).astype(int)
    mask = np.ones(a.shape[:2], bool)
    mask[y0 - 1:y1 + 2, x0 - 1:max(x1 + 2, BTN_X + btn.width + 1)] = False
    unchanged = (np.abs(a - arr.astype(int))[mask].max() == 0)
    print(f"{name}: '{text}' -> x {BTN_X}-{BTN_X + btn.width - 1}, y {y0}-{y1} "
          f"({btn.width}x{BTN_H}), fondo {bg}, resto intacto: {unchanged}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--font", required=True, help="Oswald 600 (.ttf/.woff)")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    for name, text in PIEZAS.items():
        process(name, text, args.font, check=args.check)


if __name__ == "__main__":
    main()
