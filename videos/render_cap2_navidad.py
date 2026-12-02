"""Capítulo 2 · edición navideña: nieve, luces, textos de Navidad y música con campanas.

Usage: python3 render_cap2_navidad.py [reel|feed|all]
"""
import math
import random
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

import render as R
import render_cap2 as C2
import render_cap2_ig as IG
from render import RED, WHITE, ease, font, text_center, FONT_BLACK

HERE = Path(__file__).parent
GOLD = (232, 186, 74)
GREEN = (38, 140, 76)


def flake_sprite(r, blur):
    s = int(r * 2 + blur * 4 + 4)
    im = Image.new("L", (s, s), 0)
    ImageDraw.Draw(im).ellipse((s / 2 - r, s / 2 - r, s / 2 + r, s / 2 + r), fill=255)
    return im.filter(ImageFilter.GaussianBlur(blur)) if blur else im


class Navidad(C2.Cap2):
    OUTRO = ("FELIZ NAVIDAD, GUERREROS", "DAVAI · NAVIDAD 2026", "LISTA DE ESPERA EN LA BIO")
    PRODUCT_TXT = ("ESTA NAVIDAD,", "VISTE COMO UN GUERRERO", "COLECCIÓN DAVAI 2026")

    def __init__(self, L, segs):
        super().__init__(L, segs)
        rnd = random.Random(2026)
        self.flakes = []
        for _ in range(170):
            depth = rnd.random()  # 0 = far, 1 = near
            r = 1.5 + depth * 6
            self.flakes.append(dict(
                x=rnd.random() * L.W, y=rnd.random() * L.H,
                v=40 + depth * 120, drift=rnd.uniform(10, 40), ph=rnd.random() * 6.28,
                spr=flake_sprite(r, 1.5 if depth > 0.75 else 0.6), a=int(120 + depth * 120)))
        self.lights = []
        n = 15
        for i in range(n):
            x = (i + 0.5) * L.W / n
            y = 34 + 22 * math.sin(i / (n - 1) * math.pi)  # hanging garland
            self.lights.append((x, y, [RED, GOLD, GREEN][i % 3], rnd.random() * 6.28))

    def overlay(self, im, T):
        L = self.L
        layer = Image.new("RGBA", (L.W, L.H), (0, 0, 0, 0))
        # garland wire + twinkling lights
        d = ImageDraw.Draw(layer)
        pts = [(0, 30)] + [(x, y - 8) for x, y, _, _ in self.lights] + [(L.W, 30)]
        d.line(pts, fill=(30, 50, 30, 255), width=3)
        for x, y, col, ph in self.lights:
            k = 0.55 + 0.45 * math.sin(T * 3.2 + ph)
            glow = Image.new("RGBA", (70, 70), (0, 0, 0, 0))
            ImageDraw.Draw(glow).ellipse((15, 15, 55, 55), fill=col + (int(110 * k),))
            glow = glow.filter(ImageFilter.GaussianBlur(9))
            layer.alpha_composite(glow, (int(x - 35), int(y - 35)))
            d.ellipse((x - 8, y - 6, x + 8, y + 12), fill=tuple(int(c * (0.6 + 0.4 * k)) for c in col) + (255,))
            d.rectangle((x - 4, y - 12, x + 4, y - 5), fill=(90, 90, 90, 255))
        # snow
        white = Image.new("RGBA", (1, 1), (255, 255, 255, 255))
        for f in self.flakes:
            y = (f["y"] + f["v"] * T) % (L.H + 40) - 20
            x = (f["x"] + f["drift"] * math.sin(T * 0.9 + f["ph"])) % L.W
            spr = f["spr"]
            a = spr.point(lambda v, aa=f["a"]: v * aa // 255)
            col = white.resize(spr.size)
            col.putalpha(a)
            layer.alpha_composite(col, (int(x - spr.width / 2), int(y - spr.height / 2)))
        im.paste(layer, (0, 0), layer)
        return im

    def frame(self, T):
        return self.overlay(super().frame(T), T)


STORY = [dict(s) for s in IG.STORY]
STORY[0]["cap"] = ["EL LOBO VUELVE", "POR NAVIDAD"]


def run(which="all"):
    marks, total = IG.bounds(STORY)
    hits = [STORY[0]["dur"]] + [t0 for s, t0 in marks if s.get("src") == "p8" or s["kind"] in ("product", "outro")]
    wav = HERE / "_tmp_music_xmas.wav"
    subprocess.run([sys.executable, str(HERE / "music.py"), str(wav), f"{total:.2f}"] + [f"{h:.2f}" for h in hits] + ["--xmas"], check=True)
    for k, (w, h) in {"reel": (1080, 1920), "feed": (1080, 1350)}.items():
        if which in (k, "all"):
            R.render(f"cap2_navidad_{k}", w, h, STORY, renderer=Navidad)
            src = HERE / f"davai_cap2_navidad_{k}.mp4"
            out = HERE / f"davai_cap2_navidad_{k}_musica.mp4"
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(src), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)], check=True)
            src.unlink()
            print(out)
    wav.unlink()


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else "all")
