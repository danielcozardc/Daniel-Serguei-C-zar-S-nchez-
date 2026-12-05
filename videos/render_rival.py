"""El rival de Davai: SOMBRA, el lobo negro. Tráiler del cara a cara en el ring.
SOMBRA sale del mismo dibujo de Davai (cap. 2, viñeta 2) convertido en silueta oscura con ojos rojos:
su reflejo oscuro, el lobo que pelea sin honor.

Usage: python3 render_rival.py [reel|feed|all|stills]
"""
import random
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import render as R
import render_cap2 as C2
import render_cap2_ig as IG
import render_cap3_teaser as T
import bubbles
from render import RED, WHITE, ease, font, text_center, FONT_BLACK, FONT_BOLD

HERE = Path(__file__).parent
UP = 3


def clean_panel():
    src = C2.comic.crop(C2.PANELS["p2"]).convert("RGB")
    for bb, comp in bubbles.detect(src):
        m = bubbles.filled(comp, bb).filter(ImageFilter.MaxFilter(9))
        src.paste((16, 16, 20), (bb[0], bb[1]), m)
    return src


def to_sombra(src):
    """Dark silhouette: everything near black, cold rim light on the fur, glowing red eyes."""
    a = np.asarray(src).astype(float) / 255
    hsv = np.asarray(src.convert("HSV")).astype(float) / 255
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    H, W = v.shape
    yy, xx = np.mgrid[0:H, 0:W]
    out = a * 0.10
    rim = np.clip((v - 0.62) / 0.38, 0, 1) * (s < 0.35)
    torso = (yy > 195) & (xx < 215)          # sleeves say HONOR · VALOR · RESPETO: Sombra has none
    rim = rim * np.where(torso, 0.12, 1.0)
    out += np.stack([rim * 0.55, rim * 0.62, rim * 0.85], -1)
    eye = (h > 0.50) & (h < 0.68) & (s > 0.22) & (v > 0.2) & (xx > 35) & (xx < 95) & (yy > 135) & (yy < 185)
    e = np.asarray(Image.fromarray((eye * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))).astype(float) / 255
    glow = np.asarray(Image.fromarray((e * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(7))).astype(float) / 255
    out += np.stack([glow * 1.7, glow * 0.12, glow * 0.06], -1)
    out = out * (1 - e[..., None]) + np.stack([np.ones_like(v), 0.15 + 0 * v, 0.1 + 0 * v], -1) * e[..., None]
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))


def wolf_mask(b):
    """Cut the wolf out of the dark gym: bright pixels connected to the chest, holes filled, soft edge."""
    v = np.asarray(b.convert("L")).astype(float) / 255
    H, W = v.shape
    yy, xx = np.mgrid[0:H, 0:W]
    m = (v > 0.20) & ~((xx > 0.66 * W) & (yy < 0.80 * H)) & (yy > 0.15 * H) & (xx > 4) & (xx < W - 4) \
        & ~((xx < 0.13 * W) & (yy > 0.62 * H) & (yy < 0.88 * H))
    mi = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7))
    y0, y1, x0, x1 = int(0.45 * H), int(0.60 * H), int(0.10 * W), int(0.30 * W)
    iy, ix = np.unravel_index(np.argmax(v[y0:y1, x0:x1]), (y1 - y0, x1 - x0))  # seed on the bright face fur
    ImageDraw.floodfill(mi, (int(x0 + ix), int(y0 + iy)), 200)          # keep the wolf's connected region only
    mi = mi.point(lambda p: 255 if p == 200 else 0)
    pad = Image.new("L", (W + 2, H + 1), 0)
    pad.paste(mi, (1, 1))
    ImageDraw.floodfill(pad, (0, 0), 128)                                 # exterior from top/left/right
    mask = np.asarray(pad)[1:, 1:-1] != 128
    return Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(1.5))


BASE = clean_panel()
# Davai faces left (as drawn); Sombra is mirrored so they face each other (and no mirrored wall text shows on Davai)
DAVAI = BASE.resize((BASE.width * UP, BASE.height * UP), Image.LANCZOS)
SOMBRA = to_sombra(BASE).transpose(Image.FLIP_LEFT_RIGHT).resize((BASE.width * UP, BASE.height * UP), Image.LANCZOS) \
    .filter(ImageFilter.GaussianBlur(1.6))
EYE = (1 - 62 / BASE.width, 160 / BASE.height)   # Sombra's eye, relative (mirrored)
_M = wolf_mask(BASE)
MASKS = {id(DAVAI): _M.resize(DAVAI.size, Image.LANCZOS),
         id(SOMBRA): _M.transpose(Image.FLIP_LEFT_RIGHT).resize(SOMBRA.size, Image.LANCZOS)}


def feather(size, cx=0.5):
    w, h = size
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).ellipse((w * (cx - 0.40), h * 0.12, w * (cx + 0.40), h * 1.5), fill=255)
    return m.filter(ImageFilter.GaussianBlur(int(min(w, h) * 0.09)))


_ring = {}


def ring_bg(W, H, light=1.0):
    key = (W, H)
    if key not in _ring:
        im = Image.new("RGB", (W, H), (6, 6, 8))
        d = ImageDraw.Draw(im, "RGBA")
        rnd = random.Random(7)
        # crowd bokeh
        for _ in range(140):
            x, y, r = rnd.uniform(0, W), rnd.uniform(H * 0.08, H * 0.46), rnd.uniform(3, 14)
            c = rnd.choice([(255, 210, 160), (255, 255, 255), (214, 30, 36)])
            d.ellipse((x - r, y - r, x + r, y + r), fill=c + (rnd.randint(25, 80),))
        im = im.filter(ImageFilter.GaussianBlur(3))
        d = ImageDraw.Draw(im, "RGBA")
        # canvas floor
        fy = int(H * 0.62)
        d.polygon([(-W * 0.3, H), (W * 1.3, H), (W * 0.92, fy), (W * 0.08, fy)], fill=(34, 34, 40, 255))
        lg = R.logo_img(int(W * 0.7)).convert("RGBA")
        lg = lg.resize((lg.width, int(lg.height * 0.45)))
        lg.putalpha(lg.getchannel("A").point(lambda v: v * 0.16))
        im.paste(lg, (int(W / 2 - lg.width / 2), int(H * 0.80)), lg)
        # corner posts and back ropes
        d = ImageDraw.Draw(im, "RGBA")
        for x in (W * 0.08, W * 0.92):
            d.rectangle((x - 9, H * 0.40, x + 9, fy + 6), fill=(70, 70, 76, 255))
        for i, (yy, c) in enumerate([(0.44, RED), (0.50, WHITE), (0.56, RED)]):
            y = H * yy
            d.line([(W * 0.08, y), (W * 0.5, y + 10), (W * 0.92, y)], fill=c + (200,), width=9, joint="curve")
        # spotlight
        spot = Image.new("L", (W, H), 0)
        ImageDraw.Draw(spot).polygon([(W * 0.42, 0), (W * 0.58, 0), (W * 1.05, H), (-W * 0.05, H)], fill=60)
        spot = spot.filter(ImageFilter.GaussianBlur(60))
        im = Image.composite(Image.new("RGB", (W, H), (255, 240, 220)), im, spot)
        _ring[key] = im
    im = _ring[key]
    if light < 1:
        im = Image.blend(Image.new("RGB", im.size, (4, 4, 6)), im, light)
    return im


def put(im, char, cx, bottom, width, alpha=1.0):
    c = char.resize((int(width), int(width * char.height / char.width)), Image.LANCZOS)
    m = MASKS[id(char)].resize(c.size, Image.LANCZOS)
    if alpha < 1:
        m = m.point(lambda v: int(v * alpha))
    im.paste(c, (int(cx - c.width / 2), int(bottom - c.height)), m)


class Rival(T.Teaser):
    OUTRO = ("TEMPORADA 2 · MUY PRONTO", "EL LOBO NEGRO HA LLEGADO", "COMENTA \"LOBO\" Y TE AVISO")

    def texts(self, im, t, lines, y, size=96, red=(), delay=0.0):
        L = self.L
        layer = Image.new("RGBA", (L.W, L.H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        for i, line in enumerate(lines):
            a = ease((t - delay - i * 0.45) / 0.3)
            if a <= 0:
                continue
            s = 1 + 0.35 * (1 - a)
            f = font(FONT_BLACK, int(size * s))
            col = RED if i in red else WHITE
            text_center(d, L.W / 2, y + i * (size + 18) - size * (s - 1) / 2, line, f, col + (int(255 * a),))
        im.paste(layer, (0, 0), layer)

    def frame_eyes(self, seg, t, dur):
        L = self.L
        z = 3.0 - 0.9 * ease(t / dur)
        sw, sh = SOMBRA.size
        cw, ch = sw / z, sw / z * L.H / L.W
        cx, cy = EYE[0] * sw, EYE[1] * sh
        x0, y0 = min(max(cx - cw / 2, 0), sw - cw), min(max(cy - ch * 0.45, 0), max(sh - ch, 0))
        im = SOMBRA.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((L.W, L.H), Image.LANCZOS)
        flick = 1.0 if t > 1.2 else (0.0 if t < 0.5 else (1.0 if int(t * 12) % 3 else 0.3))
        im = Image.blend(Image.new("RGB", im.size, 0), im, flick * ease(t / 0.6))
        self.texts(im, t, ["ALGUIEN HA SUBIDO", "AL RING…"], L.H * 0.12, 74, delay=0.9)
        return im

    def frame_reveal(self, seg, t, dur):
        L = self.L
        pulse = 0.55 + 0.25 * abs(np.sin(t * 3.2))
        im = ring_bg(L.W, L.H, pulse).copy()
        red = Image.new("RGB", im.size, (120, 0, 0))
        im = Image.blend(im, red, 0.12 * pulse)
        w = L.W * (1.15 - 0.15 * ease(t / dur))
        put(im, SOMBRA, L.W * 0.45, L.H + 30, w, ease(t / 0.5))
        self.texts(im, t, ["SE LLAMA", "SOMBRA"], L.H * 0.08, 110, red=[1], delay=0.4)
        im.paste(self.footer, (0, 0), self.footer)
        return im

    def frame_tape(self, seg, t, dur):
        L = self.L
        im = Image.new("RGB", (L.W, L.H), (8, 8, 8))
        layer = Image.new("RGBA", (L.W, L.H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        top = L.H * 0.22
        cols = [(L.W * 0.27, "DAVAI", WHITE, ["HONOR", "VALOR", "RESPETO"]),
                (L.W * 0.73, "SOMBRA", RED, ["FUERZA", "RABIA", "SIN REGLAS"])]
        for k, (cx, name, col, rows) in enumerate(cols):
            a = ease((t - 0.1 - k * 0.3) / 0.35)
            if a > 0:
                text_center(d, cx, top, name, font(FONT_BLACK, 92), col + (int(255 * a),))
                d.rectangle((cx - 170, top + 120, cx + 170, top + 128), fill=col + (int(255 * a),))
            for i, r in enumerate(rows):
                b = ease((t - 0.8 - i * 0.45 - k * 0.2) / 0.3)
                if b > 0:
                    text_center(d, cx, top + 180 + i * 110, r, font(FONT_BOLD, 58), (220, 220, 220, int(255 * b)))
        v = ease((t - 0.5) / 0.3)
        if v > 0:
            text_center(d, L.W / 2, top + 260, "VS", font(FONT_BLACK, int(120 * (1 + 0.4 * (1 - v)))), RED + (int(255 * v),))
        c = ease((t - 2.6) / 0.4)
        if c > 0:
            text_center(d, L.W / 2, top + 600, "MISMA FUERZA. DISTINTO CORAZÓN.", font(FONT_BOLD, 44), WHITE + (int(255 * c),))
        im.paste(layer, (0, 0), layer)
        im.paste(self.footer, (0, 0), self.footer)
        return im

    def frame_entry(self, seg, t, dur):
        L = self.L
        im = ring_bg(L.W, L.H, 0.6 + 0.4 * ease(t / 0.8)).copy()
        x = L.W * 1.5 - (L.W * 0.95) * ease(t / 0.9)
        put(im, DAVAI, x, L.H + 30, L.W * 1.05, ease(t / 0.4))
        self.texts(im, t, ["PERO EN ESTE RING", "MANDA EL HONOR"], L.H * 0.08, 88, red=[1], delay=0.7)
        im.paste(self.footer, (0, 0), self.footer)
        return im

    def frame_faceoff(self, seg, t, dur):
        L = self.L
        im = ring_bg(L.W, L.H).copy()
        w = L.W * 0.86
        e = ease(t / 0.8)
        put(im, SOMBRA, -L.W * 0.45 + (L.W * 0.57) * e, L.H + 30, w)   # nose to nose in the middle
        put(im, DAVAI, L.W * 1.45 - (L.W * 0.57) * e, L.H + 30, w)
        hit = 1.0
        if t > 1.1:
            k = t - 1.1
            if k < 0.25:
                im = Image.blend(im, Image.new("RGB", im.size, (255, 255, 255)), 0.6 * (1 - k / 0.25))
            sh = int(18 * max(0, 1 - k / 0.4) * (1 if int(k * 40) % 2 else -1))
            im = im.transform(im.size, Image.AFFINE, (1, 0, sh, 0, 1, 0))
            layer = Image.new("RGBA", (L.W, L.H), (0, 0, 0, 0))
            d = ImageDraw.Draw(layer)
            v = ease(k / 0.25)
            text_center(d, L.W / 2, L.H * 0.36, "VS", font(FONT_BLACK, int(230 * (1 + 0.5 * (1 - v)))), RED + (int(255 * v),))
            im.paste(layer, (0, 0), layer)
        self.texts(im, t, ["DAVAI", "VS SOMBRA"], L.H * 0.07, 104, red=[1], delay=1.8)
        im.paste(self.footer, (0, 0), self.footer)
        return im


STORY = [
    dict(kind="eyes", dur=3.4),
    dict(kind="reveal", dur=3.8),
    dict(kind="card", dur=3.0, lines=["SOMBRA", "EL LOBO NEGRO"], red=[1], size=110, sub="Fuerte, rápido… y sin honor."),
    dict(kind="tape", dur=4.6),
    dict(kind="entry", dur=3.8),
    dict(kind="faceoff", dur=5.2),
    dict(kind="card", dur=2.8, lines=["TEMPORADA 2", "EL LOBO NEGRO"], red=[1], size=104, sub="Muy pronto en DAVAI"),
    dict(kind="outro", dur=3.4),
]


def run(which="all"):
    if which == "stills":
        out = Path("/tmp/claude-0/rival")
        L = R.Layout(1080, 1920)
        r = Rival(L, STORY)
        for name, T0 in [("eyes", 2.5), ("reveal", 6.0), ("tape", 13.5), ("entry", 17.5), ("faceoff", 22.5)]:
            r.frame(T0).resize((540, 960)).save(out / f"{name}.jpg", quality=85)
        return
    marks, total = IG.bounds(STORY)
    hits = [t0 for s, t0 in marks if s["kind"] in ("reveal", "entry", "outro")] + \
           [t0 + 1.1 for s, t0 in marks if s["kind"] == "faceoff"]
    wav = HERE / "_tmp_music_rival.wav"
    subprocess.run([sys.executable, str(HERE / "music.py"), str(wav), f"{total:.2f}"] + [f"{h:.2f}" for h in sorted(hits)], check=True)
    for k, (w, h) in {"reel": (1080, 1920), "feed": (1080, 1350)}.items():
        if which in (k, "all"):
            R.render(f"rival_{k}", w, h, STORY, renderer=Rival)
            src = HERE / f"davai_rival_{k}.mp4"
            out = HERE / f"davai_vs_sombra_{k}.mp4"
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(src), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)], check=True)
            src.unlink()
            print(out)
    wav.unlink()


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else "all")
