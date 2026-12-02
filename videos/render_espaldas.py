"""Vídeo corto: espaldas con HONOR · VALOR · RESPETO -> rashguard real -> cierre.

Usage: python3 render_espaldas.py [reel|feed|all]
"""
import sys

from PIL import Image, ImageDraw

import render as R
import render_cap2 as C2
import render_cap2_espalda as E
from render import RED, WHITE, ease, font, text_center, FONT_BLACK


class Backs(C2.Cap2):
    def frame_backs(self, seg, t, dur):
        L = self.L
        src = R.crop(E.PANEL)
        sw, sh = src.size
        aspect = L.W / L.H
        z, fx, fy = R.camera(seg["path"], t / dur)
        ch = sh / z
        cw = ch * aspect
        x0 = min(max(fx * sw - cw / 2, 0), sw - cw)
        y0 = min(max(fy * sh - ch / 2, 0), sh - ch)
        im = src.resize((L.W, L.H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))
        # bottom gradient for the words
        grad = Image.new("L", (1, L.H), 0)
        for y in range(L.H):
            grad.putpixel((0, y), int(250 * min(1, max(0, (y / L.H - 0.5) / 0.32)) ** 1.2))
        im.paste((0, 0, 0), (0, 0), grad.resize((L.W, L.H)))
        layer = Image.new("RGBA", (L.W, L.H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        tall = L.H / L.W > 1.5
        fsz = 64 if tall else 50
        f = font(FONT_BLACK, fsz)
        base = L.H * (0.76 if tall else 0.77)
        for i, (line, col) in enumerate([("LO QUE LLEVAS EN LA ESPALDA", WHITE), ("NO ES UN ESLOGAN", RED)]):
            a = ease((t - 0.8 - i * 0.6) / 0.45)
            if a > 0:
                text_center(d, L.W / 2, base + i * (fsz + 16) + int(25 * (1 - a)), line, f, col + (int(255 * a),))
        im.paste(layer, (0, 0), layer)
        im.paste(self.footer, (0, 0), self.footer)
        return im


p8 = next(s for s in E.STORY if s.get("src") == E.PANEL)
STORY = [
    dict(p8, dur=5.0, cap=["SIEMPRE", "JUNTOS"],
         path=[(0, 1.4, 0.28, 0.3), (0.2, 1.4, 0.28, 0.3), (0.55, 1.4, 0.72, 0.3), (0.72, 1.4, 0.72, 0.3), (1, 1.0, 0.5, 0.5)]),
    dict(kind="backs", dur=5.2, path=[(0, 1.0, 0.43, 0.45), (1, 1.3, 0.43, 0.62)]),
    dict(kind="product", dur=4.4),
    dict(kind="outro", dur=3.4),
]


def run(which="all"):
    for k, (w, h) in {"reel": (1080, 1920), "feed": (1080, 1350)}.items():
        if which in (k, "all"):
            R.render(f"espaldas_{k}", w, h, STORY, renderer=Backs)


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else "all")
