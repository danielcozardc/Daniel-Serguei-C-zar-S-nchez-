"""Capítulo 4 · La derrota, con la página de cómic definitiva (src4/comic.png).
Se borran los tiempos de las esquinas; los bocadillos ya vienen bien. La viñeta 10 (Nochebuena) no sale.
Salida: davai_cap4_la_derrota_{reel,feed}_sin_musica.mp4 (para poner el audio en Instagram)
        y davai_cap4_la_derrota_v2_{reel,feed}.mp4 (con música).

Usage: python3 render_cap4_v2.py [reel|feed|all|preview]
"""
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

import render as R
import render_cap2_ig as IG
import render_ep3 as E3
import render_ep4 as E4

HERE = Path(__file__).parent
COMIC = Image.open(HERE / "src4" / "comic.png").convert("RGB")

BOX = {
    1: (0, 0, 1024, 373),
    2: (0, 376, 362, 676), 3: (365, 376, 695, 676), 4: (698, 376, 1024, 676),
    5: (0, 679, 345, 962), 6: (349, 679, 688, 962), 7: (691, 679, 1024, 962),
    8: (0, 965, 324, 1242), 9: (327, 965, 695, 1242), 10: (699, 965, 1024, 1242),
}


def erase(A, bx0, by0, bx1, by1, from_right=True):
    """Fill a stamp box from the column beside it and the row above it."""
    side = A[by0:by1, bx1 + 3:bx1 + 4, :] if from_right else A[by0:by1, bx0 - 4:bx0 - 3, :]
    above = A[by0 - 3:by0 - 2, bx0:bx1, :]
    sl = side.mean(axis=2, keepdims=True)
    dark = np.median(side[sl[..., 0] < 215], axis=0) if (sl < 215).any() else np.array([16.0, 16.0, 18.0])
    side = np.where(sl < 215, side, dark)
    h, w = by1 - by0, bx1 - bx0
    wx = np.linspace(0, 1, w)[None, :, None]
    wx = (wx if from_right else wx[:, ::-1]) + 0.15
    wy = np.linspace(1, 0, h)[:, None, None] * (above.mean(axis=2, keepdims=True) < 215)
    A[by0:by1, bx0:bx1, :] = (side * wx + above * wy) / (wx + wy)


A = np.asarray(COMIC).astype(float)
boxes = [(915, 343, 1004, 364, False)]                       # panel 1: stamp bottom-right
for k, (x0, y0, x1, y1) in BOX.items():
    if k != 1:
        boxes.append((x0 + 8, y1 - 25, x0 + 90, y1 - 6, True))
for b in boxes:
    erase(A, *b)
COMIC = Image.fromarray(A.clip(0, 255).astype(np.uint8))
for bx0, by0, bx1, by1, _ in boxes:
    box = (bx0 - 2, by0 - 1, bx1 + 2, by1 + 1)
    COMIC.paste(COMIC.crop(box).filter(ImageFilter.GaussianBlur(4)), box[:2])


def key(k):
    return f"c4v2_{k}"


for k, box in BOX.items():
    R.BOXES[key(k)] = box
    R.SOURCES[key(k)] = COMIC
    R.CROPS.pop(key(k), None)
    R.crop(key(k))

P, LR, ONE = E3.P, E3.LR, E3.ONE
STORY = [
    P(key(3), 2.6, ["CAPÍTULO 4", "LA DERROTA"], [(0, 1.5, 0.55, 0.4), (0.5, 1.35, 0.6, 0.4), (1, 1.1, 0.55, 0.45)],
      shake=[0.12, 0.55], noenter=True),
    dict(kind="intro", dur=2.6),
    P(key(1), 4.6, ["SEGUNDO", "TORNEO"], [(0, 1.7, 0.16, 0.45), (0.35, 1.6, 0.16, 0.5), (0.7, 1.4, 0.55, 0.55), (1, 1.02, 0.5, 0.5)],
      wide=True),
    P(key(2), 4.8, ["ANTES", "DEL COMBATE"], LR(0.28, 0.23, 0.24, 0.82)),
    P(key(3), 3.6, ["PERO SU RIVAL", "ERA MÁS RÁPIDO"], [(0, 1.2, 0.55, 0.45), (1, 1.05, 0.5, 0.5)], shake=[0.35, 0.7]),
    P(key(4), 3.8, ["Y", "PERDIÓ"], [(0, 1.1, 0.5, 0.5), (0.5, 1.35, 0.7, 0.35), (1, 1.2, 0.6, 0.45)], hit=True),
    P(key(5), 4.0, ["DAVAI,", "AYÚDAME"], ONE(0.3, 0.27), hit=True),
    P(key(6), 5.6, ["EL HONOR", "ES CÓMO PIERDES"], LR(0.21, 0.7, 0.27, 0.6)),
    P(key(7), 4.2, ["RIVALES HOY,", "MEJORES MAÑANA"], LR(0.24, 0.62, 0.39, 0.45)),
    P(key(8), 3.6, ["VOLVER", "MÁS FUERTE"], [(0, 1.25, 0.4, 0.35), (1, 1.05, 0.5, 0.5)], shake=[0.3, 0.65]),
    P(key(9), 4.8, ["LA DERROTA TAMBIÉN", "ES PARTE DEL CAMINO"], LR(0.25, 0.26, 0.33, 0.64)),
    dict(kind="product", dur=5.4, hit=True),
    dict(kind="outro", dur=3.4, hit=True),
]


def run(which="all"):
    if which == "preview":
        out = Path("/tmp/claude-0/cap4")
        out.mkdir(parents=True, exist_ok=True)
        COMIC.save(out / "clean.png")
        return
    marks, total = IG.bounds(STORY)
    hits = [t0 + (s["dur"] if s.get("noenter") else 0) for s, t0 in marks if s.get("hit") or s.get("noenter")]
    wav = HERE / "_tmp_music_cap4v2.wav"
    subprocess.run([sys.executable, str(HERE / "music.py"), str(wav), f"{total:.2f}"] + [f"{h:.2f}" for h in hits], check=True)
    for k, (w, h) in {"reel": (1080, 1920), "feed": (1080, 1350)}.items():
        if which in (k, "all"):
            R.render(f"cap4v2_{k}", w, h, STORY, renderer=E4.Ep4)
            src = HERE / f"davai_cap4v2_{k}.mp4"
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(src), "-map", "0:v", "-c:v", "copy", "-an",
                            "-movflags", "+faststart", str(HERE / f"davai_cap4_la_derrota_{k}_sin_musica.mp4")], check=True)
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(src), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                            str(HERE / f"davai_cap4_la_derrota_v2_{k}.mp4")], check=True)
            src.unlink()
            print(k, "ok")
    wav.unlink()


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else "all")
