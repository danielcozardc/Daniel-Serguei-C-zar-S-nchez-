"""Capítulo 3 · El primer combate, con la segunda página de cómic (src3/comic_v2.png).
Los bocadillos ya vienen bien escritos; solo se borran los tiempos (arriba y abajo a la izquierda de cada viñeta).
La viñeta 11 (regalo de Nochebuena) no sale: todavía no es Nochebuena.

Usage: python3 render_cap3_v2.py [reel|feed|all|preview]
"""
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

import render as R
import render_cap2_ig as IG
import render_ep3 as E3

HERE = Path(__file__).parent
COMIC = Image.open(HERE / "src3" / "comic_v2.png").convert("RGB")

BOX = {
    1: (0, 0, 343, 428), 2: (346, 0, 680, 428), 3: (684, 0, 1024, 428),
    4: (0, 431, 343, 716), 5: (347, 431, 691, 716), 6: (695, 431, 1024, 716),
    7: (0, 719, 342, 991), 8: (346, 719, 684, 991), 9: (688, 719, 1024, 991),
    10: (0, 994, 344, 1297), 11: (348, 994, 691, 1297), 12: (695, 994, 1024, 1297),
}
TOP = {4, 5, 6, 7, 8, 9, 10, 11, 12}          # panels with a stamp in the top-left corner (all have one bottom-left)


def erase(A, bx0, by0, bx1, by1, from_below):
    right = A[by0:by1, bx1 + 3:bx1 + 4, :]
    near = A[by1 + 2:by1 + 3, bx0:bx1, :] if from_below else A[by0 - 3:by0 - 2, bx0:bx1, :]
    rl = right.mean(axis=2, keepdims=True)
    dark = np.median(right[rl[..., 0] < 215], axis=0) if (rl < 215).any() else np.array([16.0, 16.0, 18.0])
    right = np.where(rl < 215, right, dark)    # a white bubble edge on the right: use the surrounding tone
    h, w = by1 - by0, bx1 - bx0
    wx = np.linspace(0, 1, w)[None, :, None] + 0.15
    wy = np.linspace(0, 1, h)[:, None, None]
    if not from_below:
        wy = wy[::-1]
    wy = wy * (near.mean(axis=2, keepdims=True) < 215)
    A[by0:by1, bx0:bx1, :] = (right * wx + near * wy) / (wx + wy)


A = np.asarray(COMIC).astype(float)
boxes = []
for k, (x0, y0, x1, y1) in BOX.items():
    if k in TOP:
        boxes.append((x0 + 10, y0 + 6, x0 + 98, y0 + 25, True))
    boxes.append((x0 + 10, y1 - 28, x0 + 98, y1 - 9, False))
for b in boxes:
    erase(A, *b)
COMIC = Image.fromarray(A.clip(0, 255).astype(np.uint8))
for bx0, by0, bx1, by1, _ in boxes:
    box = (bx0 - 2, by0 - 1, bx1 + 2, by1 + 1)
    COMIC.paste(COMIC.crop(box).filter(ImageFilter.GaussianBlur(4)), box[:2])


def key(k):
    return f"c3v2_{k}"


for k, box in BOX.items():
    R.BOXES[key(k)] = box
    R.SOURCES[key(k)] = COMIC
    R.CROPS.pop(key(k), None)
    R.crop(key(k))

P, LR, ONE = E3.P, E3.LR, E3.ONE
STORY = [
    P(key(5), 2.6, ["CAPÍTULO 3", "EL PRIMER COMBATE"], [(0, 1.5, 0.45, 0.4), (0.5, 1.35, 0.45, 0.42), (1, 1.1, 0.5, 0.45)],
      shake=[0.12, 0.55], noenter=True),
    dict(kind="intro", dur=2.6),
    P(key(1), 4.0, ["TORNEO", "DE NAVIDAD"], [(0, 1.4, 0.35, 0.22), (0.45, 1.3, 0.5, 0.5), (1, 1.02, 0.5, 0.5)]),
    P(key(2), 4.8, ["¿Y SI NO", "ESTOY PREPARADO?"], LR(0.21, 0.21, 0.22, 0.76)),
    P(key(3), 3.8, ["LA SALIDA", "AL RING"], [(0, 1.45, 0.45, 0.65), (0.5, 1.3, 0.55, 0.4), (1, 1.02, 0.5, 0.5)]),
    P(key(4), 5.0, ["TÉCNICA, CONTROL,", "DISCIPLINA"], LR(0.2, 0.38, 0.5, 0.85)),
    P(key(5), 3.4, ["EL COMBATE", "COMIENZA"], [(0, 1.2, 0.45, 0.45), (1, 1.05, 0.5, 0.5)], shake=[0.35, 0.7]),
    P(key(6), 3.8, ["A VECES LA VIDA", "TE PONE A PRUEBA"], [(0, 1.1, 0.5, 0.5), (0.5, 1.35, 0.45, 0.6), (1, 1.2, 0.45, 0.6)],
      shake=[0.15]),
    P(key(7), 4.2, ["PUEDES", "TENER MIEDO"], ONE(0.75, 0.28)),
    P(key(8), 4.4, ["EL VALOR ES", "LEVANTARSE"], [(0, 1.4, 0.7, 0.2), (0.4, 1.4, 0.7, 0.2), (0.8, 1.1, 0.5, 0.5), (1, 1.02, 0.5, 0.5)],
      hit=True),
    P(key(9), 4.4, ["¡HA", "GANADO!"], [(0, 1.4, 0.3, 0.22), (0.4, 1.3, 0.6, 0.35), (1, 1.02, 0.5, 0.5)], hit=True),
    P(key(10), 4.8, ["HAS GANADO", "CARÁCTER"], LR(0.15, 0.17, 0.25, 0.75)),
    P(key(12), 3.6, ["HONOR · VALOR", "· RESPETO"], [(0, 1.3, 0.4, 0.35), (1, 1.05, 0.5, 0.5)]),
    dict(kind="product", dur=5.4, hit=True),
    dict(kind="outro", dur=3.4, hit=True),
]


def run(which="all"):
    if which == "preview":
        out = Path("/tmp/claude-0/cap3")
        out.mkdir(parents=True, exist_ok=True)
        COMIC.save(out / "v2_clean.png")
        return
    marks, total = IG.bounds(STORY)
    hits = [t0 + (s["dur"] if s.get("noenter") else 0) for s, t0 in marks if s.get("hit") or s.get("noenter")]
    wav = HERE / "_tmp_music_cap3v2.wav"
    subprocess.run([sys.executable, str(HERE / "music.py"), str(wav), f"{total:.2f}"] + [f"{h:.2f}" for h in hits] + ["--xmas"],
                   check=True)
    for k, (w, h) in {"reel": (1080, 1920), "feed": (1080, 1350)}.items():
        if which in (k, "all"):
            R.render(f"cap3v2_{k}", w, h, STORY, renderer=E3.Ep3)
            src = HERE / f"davai_cap3v2_{k}.mp4"
            out = HERE / f"davai_cap3_el_primer_combate_{k}.mp4"
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(src), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)], check=True)
            src.unlink()
            print(out)
    wav.unlink()


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else "all")
