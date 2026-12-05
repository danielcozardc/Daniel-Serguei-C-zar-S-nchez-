"""Capítulo 2 con HONOR · VALOR · RESPETO en la espalda de los rashguards (viñeta del atardecer).

Usage: python3 render_cap2_espalda.py [reel|feed|all|preview]
"""
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageStat

import render as R
import render_cap2 as C2

PANEL = "p8"
OX, OY = C2.PANELS[PANEL][:2]
UP = R.UP

# backs in comic coordinates: V box to erase, text centre / width / top / bottom
BACKS = [
    dict(v=(633, 1119, 679, 1167), cx=656, w=54, top=1112, bot=1172),   # niño
    dict(v=(738, 1133, 780, 1173), cx=759, w=48, top=1126, bot=1180),   # lobo
]
LINES = [("HONOR", (210, 205, 198)), ("VALOR", (196, 36, 36)), ("RESPETO", (210, 205, 198))]


def to_up(x, y):
    return int((x - OX) * UP), int((y - OY) * UP)


def text_block(width, height):
    """Three stacked lines, condensed (squashed Inter Black), like the product print."""
    big = 4
    fnt = R.font(R.FONT_BLACK, 200)
    rows = []
    for word, col in LINES:
        bbox = fnt.getbbox(word)
        im = Image.new("RGBA", (bbox[2] - bbox[0] + 20, bbox[3] - bbox[1] + 20), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((10 - bbox[0], 10 - bbox[1]), word, font=fnt, fill=col + (255,))
        rows.append(im)
    gap = 0.22
    line_h = height / (len(rows) + gap * (len(rows) - 1))
    out = Image.new("RGBA", (width * big, int(height * big)), (0, 0, 0, 0))
    y = 0.0
    for im in rows:
        h = int(line_h * big)
        w = min(int(width * big), int(im.width * h / im.height * 0.78))  # squash = condensed look
        rim = im.resize((w, h), Image.LANCZOS)
        out.paste(rim, ((out.width - w) // 2, int(y)), rim)
        y += line_h * big * (1 + gap)
    return out.resize((width, int(height)), Image.LANCZOS)


def patch_panel():
    src = R.crop(PANEL).copy()
    for b in BACKS:
        x0, y0 = to_up(*b["v"][:2])
        x1, y1 = to_up(*b["v"][2:])
        pad = 14
        # shirt colour sampled just left and right of the V
        samples = [src.crop((x0 - 30, y0, x0 - 8, y1)), src.crop((x1 + 8, y0, x1 + 30, y1))]
        col = tuple(int(sum(ImageStat.Stat(s).median[i] for s in samples) / 2) for i in range(3))
        fill = Image.new("RGB", (x1 - x0 + 2 * pad, y1 - y0 + 2 * pad), col)
        # keep a little fabric texture: blurred copy of the surroundings, darkened
        hh = y1 - y0 + 2 * pad
        tex = src.crop((x0 - pad, y1 + pad, x1 + pad, y1 + pad + hh)).filter(ImageFilter.GaussianBlur(8))
        fill = Image.blend(fill, tex, 0.25)
        mask = Image.new("L", fill.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle((4, 4, fill.width - 4, fill.height - 4), radius=10, fill=255)
        mask = mask.filter(ImageFilter.GaussianBlur(4))
        src.paste(fill, (x0 - pad, y0 - pad), mask)
        # text
        tw = int(b["w"] * UP)
        tx0, ty0 = to_up(b["cx"] - b["w"] / 2, b["top"])
        th = int((b["bot"] - b["top"]) * UP)
        block = text_block(tw, th)
        # soften slightly so it sits in the illustration (print on fabric, backlit)
        block = block.filter(ImageFilter.GaussianBlur(0.8))
        a = block.split()[3].point(lambda v: int(v * 0.92))
        block.putalpha(a)
        src.paste(block, (tx0, ty0), block)
    R.CROPS[PANEL] = src
    return src


patch_panel()

STORY = [dict(s) for s in C2.STORY]
for s in STORY:
    if s.get("src") == PANEL:
        s["dur"] = 7.0
        s["cap"] = ["HONOR · VALOR", "RESPETO"]
        # read both bubbles, then push in on the backs
        s["path"] = [(0, 1.4, 0.28, 0.3), (0.16, 1.4, 0.28, 0.3), (0.42, 1.4, 0.72, 0.3), (0.55, 1.4, 0.72, 0.3),
                     (0.82, 1.9, 0.43, 0.62), (1, 2.0, 0.43, 0.62)]


def run(which="all"):
    if which == "preview":
        R.crop(PANEL).save("/tmp/claude-0/prev/p8_espalda.png")
        return
    for k, (w, h) in {"reel": (1080, 1920), "feed": (1080, 1350)}.items():
        if which in (k, "all"):
            R.render(f"cap2_espalda_{k}", w, h, STORY, renderer=C2.Cap2)


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else "all")
