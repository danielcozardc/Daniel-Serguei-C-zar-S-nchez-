"""Capítulo 2 · Navidad, con la sudadera DAVAI como regalo final (gira de delante a detrás).

Usage: python3 render_cap2_navidad_sudadera.py [reel|feed|all]
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageFilter

import render as R
import render_cap2 as C2
import render_cap2_ig as IG
import render_cap2_navidad as N
from render import ease

HERE = Path(__file__).parent


def cut(im, thr=110):
    """Flood the studio background (incl. its soft shadows) from every border pixel."""
    from PIL import ImageDraw
    g = im.convert("L").point(lambda v: 255 if v > thr else 0)
    w, h = g.size
    for x in range(0, w, 4):
        for y in (0, h - 1):
            if g.getpixel((x, y)) == 255:
                ImageDraw.floodfill(g, (x, y), 128)
    for y in range(0, h, 4):
        for x in (0, w - 1):
            if g.getpixel((x, y)) == 255:
                ImageDraw.floodfill(g, (x, y), 128)
    o = im.convert("RGBA")
    o.putalpha(g.point(lambda v: 0 if v == 128 else 255))
    a = o.split()[3].filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(1.2))
    o.putalpha(a)
    return o.crop(a.getbbox())


_sud = Image.open(HERE / "src2" / "sudadera.jpg").convert("RGB")
FRONT = cut(_sud.crop((0, 0, 388, 368)))
BACK = cut(_sud.crop((432, 0, 801, 368)))
CW = max(FRONT.width, BACK.width)
CH = max(FRONT.height, BACK.height)


def canvas(img, sx):
    """Image squashed horizontally by sx (0..1), centred on a fixed-size transparent canvas."""
    w = max(2, int(img.width * sx))
    sq = img.resize((w, img.height), Image.LANCZOS)
    c = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    c.alpha_composite(sq, ((CW - w) // 2, (CH - img.height) // 2))
    return c


class NavidadSudadera(N.Navidad):
    PRODUCT_TXT = ("EL REGALO", "DE UN GUERRERO", "COLECCIÓN DAVAI 2026")

    def frame_product(self, seg, t, dur):
        t1, t2 = 1.9, 2.5  # turn from front to back
        if t < t1:
            img = canvas(FRONT, 1)
        elif t < (t1 + t2) / 2:
            img = canvas(FRONT, 1 - ease((t - t1) / ((t2 - t1) / 2)))
        elif t < t2:
            img = canvas(BACK, ease((t - (t1 + t2) / 2) / ((t2 - t1) / 2)))
        else:
            img = canvas(BACK, 1)
        old = C2.PRODUCT
        C2.PRODUCT = img
        try:
            return super().frame_product(seg, t, dur)
        finally:
            C2.PRODUCT = old


STORY = [dict(s) for s in N.STORY]
for s in STORY:
    if s["kind"] == "product":
        s["dur"] = 5.4


def run(which="all"):
    marks, total = IG.bounds(STORY)
    hits = [STORY[0]["dur"]] + [t0 for s, t0 in marks if s.get("src") == "p8" or s["kind"] in ("product", "outro")]
    wav = HERE / "_tmp_music_xmas2.wav"
    subprocess.run([sys.executable, str(HERE / "music.py"), str(wav), f"{total:.2f}"] + [f"{h:.2f}" for h in hits] + ["--xmas"], check=True)
    for k, (w, h) in {"reel": (1080, 1920), "feed": (1080, 1350)}.items():
        if which in (k, "all"):
            R.render(f"cap2_navidad_sudadera_{k}", w, h, STORY, renderer=NavidadSudadera)
            src = HERE / f"davai_cap2_navidad_sudadera_{k}.mp4"
            out = HERE / f"davai_cap2_navidad_sudadera_{k}_musica.mp4"
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(src), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)], check=True)
            src.unlink()
            print(out)
    wav.unlink()


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else "all")
