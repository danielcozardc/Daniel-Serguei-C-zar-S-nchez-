"""Render DAVAI comic videos (Reel 9:16, Feed 4:5, Teaser 9:16) from src/comic.png.

Usage: python3 render.py [reel|feed|teaser|all]
"""
import math
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).parent
SRC = ROOT / "src" / "comic.png"
OUT = ROOT
FPS = 30
XF = 0.35  # crossfade seconds

FONT_BLACK = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
FONT_BOLD = "/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf"
RED = (214, 30, 36)
WHITE = (245, 245, 245)

COMIC = Image.open(SRC).convert("RGB")
BOXES = {
    "logo": (8, 12, 264, 165),
    "header": (0, 0, 268, 323),
    "p1": (272, 0, 706, 323),
    "p2": (708, 0, 1254, 323),
    "p3": (0, 327, 671, 613),
    "p4": (673, 327, 1254, 613),
    "p5": (138, 615, 671, 906),
    "p6": (674, 615, 1254, 906),
    "p7": (0, 908, 1254, 1125),
    "foot": (0, 1125, 1254, 1254),
}
UP = 3  # pre-upscale factor for smoother sub-pixel crops
CROPS = {}
SOURCES = {}  # optional per-box source image (for multi-chapter videos)


def src_img(name):
    return SOURCES.get(name, COMIC)


def crop(name):
    if name not in CROPS:
        im = src_img(name).crop(BOXES[name])
        CROPS[name] = im.resize((im.width * UP, im.height * UP), Image.LANCZOS)
    return CROPS[name]


def font(path, size):
    return ImageFont.truetype(path, size)


def camera(path, u):
    for (t0, z0, x0, y0), (t1, z1, x1, y1) in zip(path, path[1:]):
        if u <= t1:
            k = ease((u - t0) / (t1 - t0)) if t1 > t0 else 1
            return z0 + (z1 - z0) * k, x0 + (x1 - x0) * k, y0 + (y1 - y0) * k
    return path[-1][1:]


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


# ---------- segment definitions ----------
# kind "panel": src, caption, dur, zoom (start, end) and focus (fx0,fy0)->(fx1,fy1) in 0..1
# path: camera keyframes (time_frac, zoom, fx, fy) in source fractions; shake: time_frac of impact
STORY = [
    dict(kind="intro", dur=2.6),
    dict(kind="panel", src="p1", dur=4.8, cap=["MÁS QUE PELEAR,", "UNA FORMA DE VIDA"],
         path=[(0, 1.45, 0.28, 0.32), (0.18, 1.45, 0.28, 0.32), (0.5, 1.45, 0.72, 0.32), (0.68, 1.45, 0.72, 0.32), (1, 1.02, 0.5, 0.5)]),
    dict(kind="panel", src="p2", dur=4.8, cap=["PEQUEÑOS PASOS,", "GRANDES GUERREROS"], shake=[0.62],
         path=[(0, 1.45, 0.3, 0.35), (0.2, 1.45, 0.3, 0.35), (0.5, 1.4, 0.8, 0.35), (0.6, 1.4, 0.78, 0.4), (1, 1.02, 0.5, 0.5)]),
    dict(kind="panel", src="p3", dur=4.8, cap=["ENTRENA. APRENDE.", "SUPÉRATE."], shake=[0.35, 0.7],
         path=[(0, 1.4, 0.38, 0.3), (0.2, 1.4, 0.38, 0.3), (0.5, 1.4, 0.75, 0.32), (0.65, 1.4, 0.72, 0.35), (1, 1.02, 0.5, 0.5)]),
    dict(kind="panel", src="p4", dur=4.8, cap=["MENTE · CUERPO", "ESTRATEGIA"], shake=[0.15],
         path=[(0, 1.45, 0.3, 0.3), (0.22, 1.45, 0.3, 0.3), (0.55, 1.4, 0.82, 0.5), (0.7, 1.4, 0.82, 0.5), (1, 1.02, 0.5, 0.5)]),
    dict(kind="panel", src="p5", dur=4.8, cap=["SALUD · EQUILIBRIO", "CONSTANCIA"],
         path=[(0, 1.45, 0.25, 0.3), (0.2, 1.45, 0.25, 0.3), (0.5, 1.4, 0.68, 0.32), (0.68, 1.4, 0.68, 0.32), (1, 1.02, 0.5, 0.5)]),
    dict(kind="panel", src="p6", dur=4.8, cap=["DISCIPLINA HOY,", "UN MEJOR MAÑANA"], shake=[0.72],
         path=[(0, 1.45, 0.38, 0.3), (0.2, 1.45, 0.38, 0.3), (0.5, 1.4, 0.78, 0.3), (0.65, 1.4, 0.78, 0.3), (1, 1.05, 0.5, 0.55)]),
    dict(kind="panel", src="p7", dur=6.0, cap=["PEQUEÑOS GUERREROS,", "GRANDES HISTORIAS"], wide=True,
         path=[(0, 1.0, 0.3, 0.5), (0.15, 1.0, 0.3, 0.5), (0.6, 1.0, 0.61, 0.5), (1, 1.0, 0.61, 0.5)]),
    dict(kind="outro", dur=3.4),
]
TEASER = [STORY[0], STORY[2], STORY[4], STORY[7], STORY[8]]


class Layout:
    def __init__(self, W, H):
        self.W, self.H = W, H
        tall = H / W > 1.5
        self.margin = 40
        self.logo_w = 460 if tall else 340
        self.logo_y = 120 if tall else 50
        self.panel_top = 420 if tall else 260
        self.max_panel_h = 900 if tall else 720
        self.cap_size = 74 if tall else 60
        self.footer_y = H - (150 if tall else 80)


def text_center(draw, cx, y, text, fnt, fill, spacing=0):
    w = draw.textlength(text, font=fnt)
    draw.text((cx - w / 2, y), text, font=fnt, fill=fill)
    return w


def footer_layer(L):
    layer = Image.new("RGBA", (L.W, L.H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    f = font(FONT_BOLD, 34)
    parts = [("HONOR", WHITE), ("  ·  ", WHITE), ("VALOR", RED), ("  ·  ", WHITE), ("RESPETO", WHITE)]
    total = sum(d.textlength(p, font=f) for p, _ in parts)
    x = (L.W - total) / 2
    for p, c in parts:
        d.text((x, L.footer_y), p, font=f, fill=c)
        x += d.textlength(p, font=f)
    return layer


def logo_img(width):
    lg = crop("logo")
    h = int(lg.height * width / lg.width)
    return lg.resize((width, h), Image.LANCZOS)


def make_bg(L, src):
    im = src_img(src).crop(BOXES[src])
    s = max(L.W / im.width, L.H / im.height)
    im = im.resize((int(im.width * s) + 2, int(im.height * s) + 2), Image.BILINEAR)
    x = (im.width - L.W) // 2
    y = (im.height - L.H) // 2
    im = im.crop((x, y, x + L.W, y + L.H)).filter(ImageFilter.GaussianBlur(40))
    dark = Image.new("RGB", (L.W, L.H), (0, 0, 0))
    im = Image.blend(im, dark, 0.62)
    # vignette
    vig = Image.new("L", (L.W, L.H), 0)
    vd = ImageDraw.Draw(vig)
    vd.ellipse((-L.W * 0.4, -L.H * 0.2, L.W * 1.4, L.H * 1.2), fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(160))
    return Image.composite(im, dark, vig)


class Renderer:
    OUTRO = ("UN ESTILO DE VIDA", "EST. 2026", "SÍGUENOS · ACTIVA NOTIS")

    def __init__(self, L, segs):
        self.L = L
        self.segs = segs
        self.footer = footer_layer(L)
        self.logo = logo_img(L.logo_w)
        self.bgs = {}
        self.capfont = font(FONT_BLACK, L.cap_size)

    def bg(self, src):
        if src not in self.bgs:
            self.bgs[src] = make_bg(self.L, src)
        return self.bgs[src]

    # ---- segment frames ----
    def frame_intro(self, t, dur):
        L = self.L
        im = Image.new("RGB", (L.W, L.H), (8, 8, 8))
        # red slash
        d = ImageDraw.Draw(im)
        p = ease(t / 0.6)
        cx, cy = L.W / 2, L.H / 2
        lw = int(L.W * 0.7 * p)
        d.rectangle((cx - lw / 2, cy + 165, cx + lw / 2, cy + 175), fill=RED)
        # logo zoom-in
        s = 0.8 + 0.2 * ease(t / 0.8) + 0.03 * (t / dur)
        lw2 = int(min(L.W - 120, 720) * s)
        lg = logo_img(lw2)
        a = ease(t / 0.5)
        lg_rgba = lg.convert("RGBA")
        lg_rgba.putalpha(int(255 * a))
        im.paste(lg_rgba, (int(cx - lg.width / 2), int(cy - lg.height / 2 - 110)), lg_rgba)
        # tagline
        a2 = ease((t - 0.7) / 0.5)
        if a2 > 0:
            layer = Image.new("RGBA", (L.W, L.H), (0, 0, 0, 0))
            dl = ImageDraw.Draw(layer)
            f = font(FONT_BLACK, 58)
            off = int(30 * (1 - a2))
            text_center(dl, cx, cy + 215 + off, "MÁS QUE UN DEPORTE,", f, WHITE + (int(255 * a2),))
            text_center(dl, cx, cy + 285 + off, "UNA MEJOR VERSIÓN DE TI", f, RED + (int(255 * a2),))
            im.paste(layer, (0, 0), layer)
        return im

    def frame_outro(self, t, dur):
        L = self.L
        im = Image.new("RGB", (L.W, L.H), (8, 8, 8))
        cx, cy = L.W / 2, L.H / 2
        a = ease(t / 0.5)
        s = 1.0 + 0.04 * (t / dur)
        lg = logo_img(int(min(L.W - 120, 760) * s)).convert("RGBA")
        lg.putalpha(int(255 * a))
        im.paste(lg, (int(cx - lg.width / 2), int(cy - lg.height - 60)), lg)
        layer = Image.new("RGBA", (L.W, L.H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        a2 = ease((t - 0.4) / 0.5)
        f1 = font(FONT_BLACK, 66)
        f2 = font(FONT_BOLD, 40)
        text_center(d, cx, cy + 20, self.OUTRO[0], f1, WHITE + (int(255 * a2),))
        text_center(d, cx, cy + 110, self.OUTRO[1], f2, (170, 170, 170, int(255 * a2)))
        a3 = ease((t - 1.0) / 0.5)
        if a3 > 0:
            bf = font(FONT_BLACK, 44)
            bw, bh = max(640, d.textlength(self.OUTRO[2], font=bf) + 90), 96
            y0 = cy + 230 + int(20 * (1 - a3))
            d.rounded_rectangle((cx - bw / 2, y0, cx + bw / 2, y0 + bh), radius=48, fill=RED + (int(255 * a3),))
            text_center(d, cx, y0 + 22, self.OUTRO[2], bf, WHITE + (int(255 * a3),))
        im.paste(layer, (0, 0), layer)
        im.paste(self.footer, (0, 0), self.footer)
        return im

    def frame_panel(self, seg, t, dur):
        L = self.L
        im = self.bg(seg["src"]).copy()
        src = crop(seg["src"])
        sw, sh = src.size
        # panel frame size
        pw = L.W - 2 * L.margin
        if seg.get("wide"):
            ph = int(pw * 0.5)
        else:
            ph = int(pw * sh / sw)
            if ph > L.max_panel_h:
                ph = L.max_panel_h
        aspect = pw / ph
        z, fx, fy = camera(seg["path"], t / dur)
        # impact: zoom pulse + shake
        sx = sy = 0.0
        for st in seg.get("shake", []):
            dt = t - st * dur
            if 0 <= dt < 0.4:
                k = (1 - dt / 0.4) ** 2
                z *= 1 + 0.07 * k
                sx += 22 * k * math.sin(dt * 90)
                sy += 14 * k * math.cos(dt * 77)
        # crop box with aspect of frame, as large as possible / z
        if sw / sh > aspect:
            ch = sh / z
            cw = ch * aspect
        else:
            cw = sw / z
            ch = cw / aspect
        x0 = min(max(fx * sw - cw / 2, 0), sw - cw)
        y0 = min(max(fy * sh - ch / 2, 0), sh - ch)
        panel = src.resize((pw, ph), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))
        # entrance: slide in from alternating side with tilt; idle float
        idx = self.segs.index(seg)
        side = -1 if idx % 2 else 1
        a = 1.0 if seg.get("noenter") else ease(t / 0.55)
        float_y = 7 * math.sin(t * 2.2)
        rot = side * 7 * (1 - a) + 0.8 * math.sin(t * 1.6 + idx)
        py = L.panel_top + float_y
        if not seg.get("wide"):
            py += max(0, (L.max_panel_h - ph) // 2)
        px = L.margin + side * L.W * 0.9 * (1 - a) + sx
        py += sy
        card = Image.new("RGBA", (pw + 8, ph + 8), WHITE + (255,))
        card.paste(panel, (4, 4))
        card = card.rotate(rot, resample=Image.BICUBIC, expand=True)
        cx0 = px + (pw + 8) / 2 - card.width / 2 - 4
        cy0 = py + (ph + 8) / 2 - card.height / 2 - 4
        shadow = Image.new("RGBA", (card.width + 60, card.height + 60), (0, 0, 0, 0))
        shadow.paste((0, 0, 0, 170), (30, 40), card.split()[3].point(lambda v: 255 if v else 0))
        shadow = shadow.filter(ImageFilter.GaussianBlur(18))
        im.paste(shadow, (int(cx0) - 30, int(cy0) - 30), shadow)
        im.paste(card, (int(cx0), int(cy0)), card)
        py = int(L.panel_top) + (max(0, (L.max_panel_h - ph) // 2) if not seg.get("wide") else 0)
        # logo top
        im.paste(self.logo, ((L.W - self.logo.width) // 2, L.logo_y), self.logo.convert("RGBA"))
        # caption
        layer = Image.new("RGBA", (L.W, L.H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        ca = 1.0 if seg.get("noenter") else ease((t - 0.35) / 0.45)
        if ca > 0:
            cy = (py + ph + 70 if not seg.get("wide") else L.panel_top + int(pw * 0.5) + 90) + int(30 * (1 - ca))
            if L.H / L.W <= 1.5:
                cy = min(cy, L.footer_y - 2 * (L.cap_size + 14) - 50)
            lh = L.cap_size + 14
            for i, line in enumerate(seg["cap"]):
                col = WHITE if i == 0 else RED
                text_center(d, L.W / 2, cy + i * lh, line, self.capfont, col + (int(255 * ca),))
            # underline
            uw = int(260 * ease((t - 0.6) / 0.4))
            if uw > 0:
                uy = cy + len(seg["cap"]) * lh + 18
                d.rectangle((L.W / 2 - uw, uy, L.W / 2 + uw, uy + 8), fill=RED + (int(255 * ca),))
        im.paste(layer, (0, 0), layer)
        im.paste(self.footer, (0, 0), self.footer)
        return im

    def seg_frame(self, i, t):
        seg = self.segs[i]
        dur = seg["dur"]
        if seg["kind"] == "intro":
            return self.frame_intro(t, dur)
        if seg["kind"] == "outro":
            return self.frame_outro(t, dur)
        if seg["kind"] != "panel":
            return getattr(self, "frame_" + seg["kind"])(seg, t, dur)
        return self.frame_panel(seg, t, dur)

    def total(self):
        return sum(s["dur"] for s in self.segs)

    def frame(self, T):
        start = 0.0
        for i, seg in enumerate(self.segs):
            end = start + seg["dur"]
            if T < end or i == len(self.segs) - 1:
                t = T - start
                cur = self.seg_frame(i, t)
                if i + 1 < len(self.segs) and end - T < XF:
                    nxt = self.seg_frame(i + 1, 0.0 + (XF - (end - T)) * 0.0)
                    cur = Image.blend(cur, nxt, 1 - (end - T) / XF)
                # final fade to black
                if i == len(self.segs) - 1 and seg["dur"] - t < 0.4:
                    cur = Image.blend(cur, Image.new("RGB", cur.size, 0), 1 - (seg["dur"] - t) / 0.4)
                return cur
            start = end


def render(name, W, H, segs, renderer=None):
    L = Layout(W, H)
    R = (renderer or Renderer)(L, segs)
    n = int(R.total() * FPS)
    out = OUT / f"davai_{name}.mp4"
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
        "-shortest", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(out),
    ]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for k in range(n):
        p.stdin.write(R.frame(k / FPS).tobytes())
    p.stdin.close()
    p.wait()
    # poster frame
    R.frame(R.segs[0]["dur"] + 2.0).save(OUT / f"davai_{name}_portada.jpg", quality=92)
    print(out, f"{R.total():.1f}s")


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    jobs = {
        "reel": (1080, 1920, STORY),
        "feed": (1080, 1350, STORY),
        "teaser": (1080, 1920, TEASER),
    }
    for k, (w, h, s) in jobs.items():
        if which in (k, "all"):
            render(k, w, h, s)
