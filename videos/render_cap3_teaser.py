"""Tráiler del Capítulo 3 · El primer combate (Navidad), con viñetas del cap. 2, frases del guion
del cap. 3 y la sudadera DAVAI como regalo final.

Usage: python3 render_cap3_teaser.py [reel|feed|all]
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

import render as R
import render_cap2_ig as IG
import render_cap2_navidad_sudadera as S
from render import RED, WHITE, ease, font, FONT_BLACK, FONT_BOLD

HERE = Path(__file__).parent


class Teaser(S.NavidadSudadera):
    OUTRO = ("CAPÍTULO 3 · MUY PRONTO", "FELIZ NAVIDAD, GUERREROS", "ACTIVA LAS NOTIFICACIONES")

    def frame_card(self, seg, t, dur):
        """Black card with big lines punching in one after another."""
        L = self.L
        im = Image.new("RGB", (L.W, L.H), (8, 8, 8))
        layer = Image.new("RGBA", (L.W, L.H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        lines = seg["lines"]
        size = seg.get("size", 92)
        lh = size + 20
        y0 = L.H / 2 - len(lines) * lh / 2
        for i, line in enumerate(lines):
            a = ease((t - 0.15 - i * 0.45) / 0.3)
            if a <= 0:
                continue
            s = 1 + 0.4 * (1 - a)
            f = font(FONT_BLACK, int(size * s))
            w = d.textlength(line, font=f)
            col = RED if i in seg.get("red", []) else WHITE
            d.text((L.W / 2 - w / 2, y0 + i * lh - size * (s - 1) / 2), line, font=f, fill=col + (int(255 * a),))
        if seg.get("sub"):
            a = ease((t - 0.3 - len(lines) * 0.45) / 0.4)
            if a > 0:
                f = font(FONT_BOLD, 40)
                w = d.textlength(seg["sub"], font=f)
                d.text((L.W / 2 - w / 2, y0 + len(lines) * lh + 30), seg["sub"], font=f, fill=(180, 180, 180, int(255 * a)))
        im.paste(layer, (0, 0), layer)
        im.paste(self.footer, (0, 0), self.footer)
        return im


base = {s.get("src"): s for s in IG.STORY if s.get("src")}
STORY = [
    dict(base["p4"], dur=2.4, noenter=True, cap=["CAPÍTULO 3", "EL PRIMER COMBATE"], shake=[0.12, 0.55],
         path=[(0, 1.55, 0.62, 0.45), (0.5, 1.4, 0.6, 0.45), (1, 1.15, 0.5, 0.45)]),
    dict(kind="card", dur=2.2, lines=["TORNEO", "DE NAVIDAD"], red=[1], size=110),
    dict(kind="card", dur=2.4, lines=["DAVAI…", "¿Y SI PIERDO?"], red=[1], size=96),
    dict(base["p3"], dur=4.0, cap=["NO ES NO TENER MIEDO.", "ES SUBIR AL RING CON ÉL."]),
    dict(kind="card", dur=2.8, lines=["EL GOLPE", "MÁS DIFÍCIL", "ES EL QUE AGUANTAS"], red=[2], size=86),
    dict(base["p5"], dur=3.4, cap=["Y TE LEVANTAS.", "¡DAVAI!"], shake=[0.1, 0.5]),
    dict(base["p7"], dur=3.6, cap=["HA SIDO", "UN HONOR"], shake=[0.7]),
    dict(kind="card", dur=2.2, lines=["Y EN NOCHEBUENA…"], size=90),
    dict(kind="product", dur=5.4),
    dict(kind="outro", dur=3.4),
]


def run(which="all"):
    marks, total = IG.bounds(STORY)
    hits = [STORY[0]["dur"]] + [t0 for s, t0 in marks if s["kind"] in ("product", "outro")]
    wav = HERE / "_tmp_music_cap3.wav"
    subprocess.run([sys.executable, str(HERE / "music.py"), str(wav), f"{total:.2f}"] + [f"{h:.2f}" for h in hits] + ["--xmas"], check=True)
    for k, (w, h) in {"reel": (1080, 1920), "feed": (1080, 1350)}.items():
        if which in (k, "all"):
            R.render(f"cap3_teaser_{k}", w, h, STORY, renderer=Teaser)
            src = HERE / f"davai_cap3_teaser_{k}.mp4"
            out = HERE / f"davai_cap3_teaser_{k}_musica.mp4"
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(src), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)], check=True)
            src.unlink()
            print(out)
    wav.unlink()


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else "all")
