"""Capítulo 2 · Disciplina en acción. Reuses the engine in render.py.

Usage: python3 render_cap2.py [reel|feed|all]
"""
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

import render as R
from render import RED, WHITE, ease, font, text_center, FONT_BLACK, FONT_BOLD

HERE = Path(__file__).parent
comic = Image.open(HERE / "src2" / "comic.png").convert("RGB")

PANELS = {
    "header": (0, 0, 298, 352),
    "p1": (300, 0, 699, 352),
    "p2": (701, 0, 1024, 352),
    "p3": (0, 354, 491, 649),
    "p4": (493, 354, 1024, 649),
    "p5": (0, 652, 487, 943),
    "p6": (490, 652, 1024, 943),
    "p7": (0, 946, 449, 1267),
    "p8": (451, 946, 1024, 1267),
    "end": (0, 1269, 1024, 1536),
}
# erase the "00:00 - 00:02" timestamps in each panel's top-left corner
for x0, y0, _, _ in PANELS.values():
    box = (x0 + 6, y0 + 2, x0 + 112, y0 + 31)
    patch = comic.crop((box[0], box[3], box[2], box[3] + (box[3] - box[1]))).transpose(Image.FLIP_TOP_BOTTOM)
    # speech bubbles can sit right under the timestamp: replace bright pixels by the dark background tone
    bright = patch.convert("L").point(lambda v: 255 if v > 150 else 0).filter(ImageFilter.MaxFilter(5))
    dark = [p for p, b in zip(patch.getdata(), bright.getdata()) if not b] or [(20, 20, 20)]
    med = tuple(sorted(c[i] for c in dark)[len(dark) // 2] for i in range(3))
    patch.paste(med, (0, 0), bright)
    comic.paste(patch.filter(ImageFilter.GaussianBlur(6)), box[:2])

R.COMIC = comic
R.BOXES = dict(PANELS, logo=(20, 35, 278, 166), title=(22, 166, 276, 282))
R.CROPS.clear()

# rashguard product photo: crop the grey studio background out
photo = Image.open(HERE / "src2" / "rashguard.jpg").convert("RGB")
photo = photo.crop((20, 90, photo.width - 20, photo.height - 20))


def cutout(im):
    """Flood the light grey background from the borders and make it transparent."""
    g = im.convert("L").point(lambda v: 255 if v > 175 else 0)
    w, h = g.size
    seed = Image.new("L", (w, h), 0)
    # flood fill from several border points
    work = g.copy()
    for pt in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1), (w // 2, 0), (w // 2, h - 1), (0, h // 2), (w - 1, h // 2)]:
        if work.getpixel(pt) == 255:
            ImageDraw.floodfill(work, pt, 128)
    mask = work.point(lambda v: 0 if v == 128 else 255).filter(ImageFilter.GaussianBlur(1.2))
    out = im.convert("RGBA")
    out.putalpha(mask)
    return out.crop(mask.getbbox())


PRODUCT = cutout(photo)


class Cap2(R.Renderer):
    PRODUCT_TXT = ("EL RASHGUARD", "DE LOS GUERREROS", "COLECCIÓN DAVAI 2026")

    def frame_intro(self, t, dur):
        L = self.L
        im = Image.new("RGB", (L.W, L.H), (8, 8, 8))
        cx, cy = L.W / 2, L.H / 2
        s = 0.85 + 0.15 * ease(t / 0.7) + 0.03 * (t / dur)
        lg = R.logo_img(int(min(L.W - 160, 700) * s)).convert("RGBA")
        lg.putalpha(int(255 * ease(t / 0.5)))
        ly = int(cy - lg.height - 120)
        im.paste(lg, (int(cx - lg.width / 2), ly), lg)
        a2 = ease((t - 0.6) / 0.5)
        if a2 > 0:
            ti = R.crop("title")
            tw = int(min(L.W - 120, 820) * (0.9 + 0.1 * a2))
            ti = ti.resize((tw, int(ti.height * tw / ti.width)), Image.LANCZOS).convert("RGBA")
            ti.putalpha(int(255 * a2))
            off = int(-80 * (1 - a2))
            im.paste(ti, (int(cx - tw / 2) + off, int(cy - 90)), ti)
        a3 = ease((t - 1.3) / 0.5)
        if a3 > 0:
            layer = Image.new("RGBA", (L.W, L.H), (0, 0, 0, 0))
            d = ImageDraw.Draw(layer)
            f = font(FONT_BOLD, 40)
            y = cy + 330 + int(20 * (1 - a3))
            text_center(d, cx, y, "MÁS QUE UN DEPORTE", f, WHITE + (int(255 * a3),))
            text_center(d, cx, y + 56, "UNA MEJOR VERSIÓN DE TI", f, RED + (int(255 * a3),))
            im.paste(layer, (0, 0), layer)
        return im

    def frame_product(self, seg, t, dur):
        L = self.L
        im = Image.new("RGB", (L.W, L.H), (10, 10, 10))
        d = ImageDraw.Draw(im)
        cx = L.W / 2
        tall = L.H / L.W > 1.5
        # red glow behind product
        glow = Image.new("L", (L.W, L.H), 0)
        gd = ImageDraw.Draw(glow)
        gy = L.H * (0.5 if tall else 0.52)
        gr = L.W * 0.42
        gd.ellipse((cx - gr, gy - gr, cx + gr, gy + gr), fill=int(150 * ease(t / 0.8)))
        glow = glow.filter(ImageFilter.GaussianBlur(120))
        im.paste(Image.new("RGB", (L.W, L.H), RED), (0, 0), glow)
        # product pop-in + float + slow zoom
        a = ease(t / 0.6)
        base_h = min(L.H * (0.5 if tall else 0.56), L.W * 0.86 * PRODUCT.height / PRODUCT.width)
        sc = (0.8 + 0.2 * a) * (1 + 0.05 * t / dur)
        ph = int(base_h * sc)
        pw = int(PRODUCT.width * ph / PRODUCT.height)
        prod = PRODUCT.resize((pw, ph), Image.LANCZOS)
        rot = 6 * (1 - a) + 1.2 * math.sin(t * 1.5)
        prod = prod.rotate(rot, resample=Image.BICUBIC, expand=True)
        alpha = prod.split()[3].point(lambda v: int(v * a))
        prod.putalpha(alpha)
        py = int(gy - prod.height / 2 + 8 * math.sin(t * 2.0))
        # shadow
        sh = Image.new("RGBA", prod.size, (0, 0, 0, 0))
        sh.putalpha(alpha.point(lambda v: int(v * 0.6)))
        sh = sh.filter(ImageFilter.GaussianBlur(25))
        im.paste(sh, (int(cx - prod.width / 2) + 10, py + 30), sh)
        im.paste(prod, (int(cx - prod.width / 2), py), prod)
        # light sweep across the product
        sweep_t = (t - 1.0) / 1.0
        if 0 < sweep_t < 1:
            band = Image.new("L", prod.size, 0)
            bd = ImageDraw.Draw(band)
            x = -prod.width * 0.4 + sweep_t * prod.width * 1.8
            bd.polygon([(x, 0), (x + 90, 0), (x - prod.height * 0.3 + 90, prod.height), (x - prod.height * 0.3, prod.height)], fill=110)
            band = band.filter(ImageFilter.GaussianBlur(20))
            band = Image.composite(band, Image.new("L", prod.size, 0), prod.split()[3])
            im.paste(Image.new("RGB", prod.size, (255, 255, 255)), (int(cx - prod.width / 2), py), band)
        # texts
        layer = Image.new("RGBA", (L.W, L.H), (0, 0, 0, 0))
        dl = ImageDraw.Draw(layer)
        ta = ease((t - 0.3) / 0.5)
        fsz = 76 if tall else 60
        ty = (L.H * 0.12 if tall else L.H * 0.06) + int(25 * (1 - ta))
        text_center(dl, cx, ty, self.PRODUCT_TXT[0], font(FONT_BLACK, fsz), WHITE + (int(255 * ta),))
        text_center(dl, cx, ty + fsz + 10, self.PRODUCT_TXT[1], font(FONT_BLACK, fsz), RED + (int(255 * ta),))
        ba = ease((t - 1.4) / 0.5)
        if ba > 0:
            bw, bh = max(700, dl.textlength(self.PRODUCT_TXT[2], font=font(FONT_BLACK, 44)) + 90), 96
            by = (L.H * 0.8 if tall else L.H * 0.84) + int(20 * (1 - ba))
            dl.rounded_rectangle((cx - bw / 2, by, cx + bw / 2, by + bh), radius=48, fill=RED + (int(255 * ba),))
            text_center(dl, cx, by + 22, self.PRODUCT_TXT[2], font(FONT_BLACK, 44), WHITE + (int(255 * ba),))
        im.paste(layer, (0, 0), layer)
        return im


STORY = [
    dict(kind="intro", dur=3.0),
    dict(kind="panel", src="p1", dur=3.4, cap=["DESPUÉS DE APRENDER,", "TOCA DEMOSTRAR"],
         path=[(0, 1.45, 0.62, 0.25), (0.35, 1.45, 0.62, 0.25), (0.75, 1.2, 0.42, 0.55), (1, 1.05, 0.5, 0.5)]),
    dict(kind="panel", src="p2", dur=3.6, cap=["CAPÍTULO 2:", "DISCIPLINA EN ACCIÓN"],
         path=[(0, 1.45, 0.55, 0.22), (0.38, 1.45, 0.55, 0.22), (0.78, 1.15, 0.42, 0.55), (1, 1.02, 0.5, 0.5)]),
    dict(kind="panel", src="p3", dur=4.6, cap=["NO SE HABLA,", "SE DEMUESTRA"],
         path=[(0, 1.45, 0.25, 0.28), (0.25, 1.45, 0.25, 0.28), (0.55, 1.45, 0.8, 0.25), (0.72, 1.45, 0.8, 0.25), (1, 1.02, 0.5, 0.5)]),
    dict(kind="panel", src="p4", dur=4.2, cap=["CADA GOLPE", "CUENTA"], shake=[0.5, 0.78],
         path=[(0, 1.5, 0.42, 0.3), (0.3, 1.5, 0.42, 0.3), (0.48, 1.35, 0.62, 0.45), (0.8, 1.3, 0.65, 0.45), (1, 1.02, 0.5, 0.5)]),
    dict(kind="panel", src="p5", dur=4.8, cap=["MENTE · CUERPO", "ESTRATEGIA"], shake=[0.08],
         path=[(0, 1.45, 0.3, 0.25), (0.25, 1.45, 0.3, 0.25), (0.55, 1.4, 0.78, 0.45), (0.72, 1.4, 0.78, 0.45), (1, 1.02, 0.5, 0.5)]),
    dict(kind="panel", src="p6", dur=4.8, cap=["CUERPO FUERTE,", "MENTE FUERTE"],
         path=[(0, 1.45, 0.22, 0.22), (0.25, 1.45, 0.22, 0.22), (0.55, 1.4, 0.6, 0.22), (0.72, 1.4, 0.6, 0.3), (1, 1.02, 0.5, 0.5)]),
    dict(kind="panel", src="p7", dur=4.8, cap=["DISCIPLINA HOY,", "UN MEJOR MAÑANA"], shake=[0.7],
         path=[(0, 1.45, 0.42, 0.2), (0.25, 1.45, 0.42, 0.2), (0.55, 1.4, 0.72, 0.25), (0.68, 1.4, 0.72, 0.25), (1, 1.05, 0.45, 0.55)]),
    dict(kind="panel", src="p8", dur=5.6, cap=["ESTO APENAS", "COMIENZA"],
         path=[(0, 1.4, 0.28, 0.3), (0.22, 1.4, 0.28, 0.3), (0.55, 1.4, 0.72, 0.3), (0.7, 1.4, 0.72, 0.3), (1, 1.0, 0.5, 0.5)]),
    dict(kind="product", dur=4.4),
    dict(kind="outro", dur=3.4),
]


def run(which="all"):
    jobs = {"reel": (1080, 1920), "feed": (1080, 1350)}
    for k, (w, h) in jobs.items():
        if which in (k, "all"):
            R.render(f"cap2_{k}", w, h, STORY, renderer=Cap2)


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else "all")
