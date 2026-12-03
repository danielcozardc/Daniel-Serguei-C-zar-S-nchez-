"""Capítulo 3 · El primer combate, con la página de cómic definitiva (src3/comic.png).
Se borran los tiempos de las esquinas, se reescriben los bocadillos que la IA dejó ilegibles
y se corrigen las etiquetas de los iconos. Música navideña (la página es del torneo de Navidad).

Usage: python3 render_cap3_comic.py [reel|feed|all|preview]
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

import render as R
import render_cap2_ig as IG
import render_ep3 as E3
from render import font, FONT_BOLD

HERE = Path(__file__).parent
U = R.UP
COMIC = Image.open(HERE / "src3" / "comic.png").convert("RGB")

BOX = {
    1: (0, 0, 375, 378), 2: (378, 0, 735, 378), 3: (737, 0, 1024, 378),
    4: (0, 380, 381, 668), 5: (384, 380, 704, 668), 6: (706, 380, 1024, 668),
    7: (0, 670, 338, 949), 8: (341, 670, 684, 949), 9: (687, 670, 1024, 949),
    10: (0, 952, 334, 1241), 11: (337, 952, 672, 1241), 12: (675, 952, 1024, 1241),
    13: (0, 1243, 385, 1425),
}
STAMP_W = {10: 120, 11: 130, 12: 130, 13: 130}

# erase the "1. 00:00 – 00:03" stamps: fill each box from the pixels to its right and below, then soften
import numpy as np  # noqa: E402

A = np.asarray(COMIC).astype(float)
for k, (x0, y0, _, _) in BOX.items():
    bx0, by0, bx1, by1 = x0 + 4, y0 + 3, x0 + STAMP_W.get(k, 126), y0 + 31
    right = A[by0:by1, bx1 + 3:bx1 + 4, :]                      # column just right of the stamp
    below = A[by1 + 2:by1 + 3, bx0:bx1, :]                      # row just below it
    h, w = by1 - by0, bx1 - bx0
    wx = np.linspace(0, 1, w)[None, :, None]                    # nearer the right edge -> trust the right column
    wy = np.linspace(0, 1, h)[:, None, None]
    rl = right.mean(axis=2, keepdims=True)
    dark = np.median(right[rl[..., 0] < 110], axis=0) if (rl < 110).any() else np.array([16.0, 16.0, 18.0])
    right = np.where(rl < 110, right, dark)                     # bubble edge on the right: use the dark tone instead
    lum = below.mean(axis=2, keepdims=True)
    wy = wy * (lum < 110)                                       # ignore the row below where it hits a white bubble
    fill = (right * (wx + 0.15) + below * wy) / (wx + 0.15 + wy)
    A[by0:by1, bx0:bx1, :] = fill
COMIC = Image.fromarray(A.clip(0, 255).astype(np.uint8))
for k, (x0, y0, _, _) in BOX.items():
    box = (x0 + 2, y0 + 1, x0 + STAMP_W.get(k, 126) + 2, y0 + 30)
    COMIC.paste(COMIC.crop(box).filter(ImageFilter.GaussianBlur(4)), box[:2])

# new bubble texts, left -> right; None keeps the artwork's own (already readable) bubbles
TEXTS = {
    4: ["No tienes que ser perfecto. Solo valiente.", "Confía en lo que has entrenado.", "¡Vamos!"],
    7: ["¡Respira, guerrero!", "Caer no es perder. ¡Levántate!"],
    8: ["¡Levántate! Puedes con esto. Recuerda quién eres."],
    9: ["¡Lo has hecho, guerrero!", "¿Gané?", "¡Sí!"],
    10: ["Gracias por creer en mí, Davai.", "Tú creíste en ti. Eso te hace fuerte."],
    11: ["¿Qué viene después?", "Lo mejor… Has ganado confianza y valor."],
}


def key(k):
    return f"c3_{k}"


for k, box in BOX.items():
    kk = key(k)
    if k in TEXTS:
        E3.PANELS[kk] = (COMIC, box, TEXTS[k], None)
        E3.build_panel(kk)
    else:
        R.BOXES[kk] = box
        R.SOURCES[kk] = COMIC
        R.CROPS.pop(kk, None)
        R.crop(kk)

# panel 9 sidebar and panel 7 wall: the AI garbled these labels
def relabel(k, rect, lines, size, color, line_h=None):
    im = R.CROPS[key(k)]
    x0, y0 = BOX[k][:2]
    r = tuple(int(v) for v in ((rect[0] - x0) * U, (rect[1] - y0) * U, (rect[2] - x0) * U, (rect[3] - y0) * U))
    edge = [im.getpixel((r[0] - 2, yy)) for yy in range(r[1], r[3], 3)] + [im.getpixel((r[2] + 2, yy)) for yy in range(r[1], r[3], 3)]
    bg = tuple(sorted(c[i] for c in edge)[len(edge) // 2] for i in range(3))
    d = ImageDraw.Draw(im)
    d.rectangle(r, fill=bg)
    f = font(FONT_BOLD, int(size * U))
    lh = (line_h or size * 1.15) * U
    ty = (r[1] + r[3]) / 2 - len(lines) * lh / 2
    for i, l in enumerate(lines):
        tw = d.textlength(l, font=f)
        d.text(((r[0] + r[2]) / 2 - tw / 2, ty + i * lh), l, font=f, fill=color)


for y, label in ((776, "MENTE"), (826, "CONSTANCIA"), (879, "RESULTADOS")):
    relabel(9, (946, y - 6, 1016, y + 6), [label], 8.5, (235, 235, 235))
relabel(7, (BOX[7][0] + 266, BOX[7][1] + 30, BOX[7][0] + 335, BOX[7][1] + 100), ["MENTE", "CUERPO", "ESTRATEGIA"], 11,
        (120, 120, 124), 20)

P, LR, ONE = E3.P, E3.LR, E3.ONE
STORY = [
    P(key(5), 2.6, ["CAPÍTULO 3", "EL PRIMER COMBATE"], [(0, 1.5, 0.45, 0.45), (0.5, 1.35, 0.5, 0.45), (1, 1.1, 0.5, 0.48)],
      shake=[0.12, 0.55], noenter=True),
    dict(kind="intro", dur=2.6),
    P(key(1), 4.0, ["TORNEO", "DE NAVIDAD"], [(0, 1.35, 0.35, 0.3), (0.45, 1.3, 0.55, 0.4), (1, 1.02, 0.5, 0.5)]),
    P(key(2), 4.6, ["¿Y SI NO", "ESTOY PREPARADO?"], LR(0.18, 0.22, 0.2, 0.65)),
    P(key(3), 3.8, ["LA SALIDA", "AL RING"], [(0, 1.45, 0.4, 0.62), (0.5, 1.3, 0.5, 0.35), (1, 1.02, 0.5, 0.5)]),
    P(key(4), 5.0, ["CONFÍA EN LO", "QUE HAS ENTRENADO"],
      [(0, 1.5, 0.45, 0.12), (0.3, 1.5, 0.5, 0.3), (0.6, 1.5, 0.55, 0.5), (1, 1.02, 0.5, 0.5)]),
    P(key(5), 3.4, ["EL COMBATE", "COMIENZA"], [(0, 1.2, 0.5, 0.45), (1, 1.05, 0.5, 0.5)], shake=[0.35, 0.7]),
    P(key(6), 3.4, ["Y ENTONCES…", "CAE"], [(0, 1.1, 0.5, 0.5), (0.5, 1.35, 0.45, 0.55), (1, 1.2, 0.45, 0.55)], shake=[0.2]),
    P(key(7), 4.4, ["CAER", "NO ES PERDER"], LR(0.2, 0.55, 0.2, 0.82)),
    P(key(8), 4.6, ["EL VALOR ES", "LEVANTARSE"], [(0, 1.45, 0.3, 0.2), (0.4, 1.45, 0.3, 0.2), (0.8, 1.1, 0.5, 0.5), (1, 1.02, 0.5, 0.5)],
      hit=True),
    P(key(9), 4.6, ["¡HA", "GANADO!"], [(0, 1.5, 0.25, 0.18), (0.3, 1.5, 0.45, 0.25), (0.6, 1.4, 0.6, 0.34), (1, 1.02, 0.5, 0.5)],
      hit=True),
    P(key(10), 4.6, ["GRACIAS,", "DAVAI"], LR(0.15, 0.17, 0.5, 0.82)),
    P(key(11), 4.6, ["LO MEJOR", "ESTÁ POR LLEGAR"], LR(0.2, 0.22, 0.25, 0.77)),
    P(key(12), 4.4, ["EN NOCHEBUENA,", "EL REGALO"], ONE(0.72, 0.24)),
    P(key(13), 3.4, ["HONOR · VALOR", "· RESPETO"], [(0, 1.3, 0.35, 0.45), (1, 1.05, 0.45, 0.5)]),
    dict(kind="product", dur=5.4, hit=True),
    dict(kind="outro", dur=3.4, hit=True),
]


def run(which="all"):
    if which == "preview":
        out = Path("/tmp/claude-0/cap3")
        out.mkdir(parents=True, exist_ok=True)
        for k in (4, 7, 8, 9, 10, 11, 1):
            im = R.CROPS[key(k)]
            im.resize((im.width // 2, im.height // 2)).save(out / f"p{k}.png")
        return
    marks, total = IG.bounds(STORY)
    hits = [t0 + (s["dur"] if s.get("noenter") else 0) for s, t0 in marks if s.get("hit") or s.get("noenter")]
    wav = HERE / "_tmp_music_cap3c.wav"
    subprocess.run([sys.executable, str(HERE / "music.py"), str(wav), f"{total:.2f}"] + [f"{h:.2f}" for h in hits] + ["--xmas"],
                   check=True)
    for k, (w, h) in {"reel": (1080, 1920), "feed": (1080, 1350)}.items():
        if which in (k, "all"):
            R.render(f"cap3c_{k}", w, h, STORY, renderer=E3.Ep3)
            src = HERE / f"davai_cap3c_{k}.mp4"
            out = HERE / f"davai_cap3_el_primer_combate_{k}.mp4"
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(src), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)], check=True)
            src.unlink()
            print(out)
    wav.unlink()


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else "all")
