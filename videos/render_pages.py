"""Páginas de cómic de los capítulos 3 a 10 y vídeos que recorren sus viñetas.
Los carteles negros pasan a ser viñetas de narración dentro de la página.

Usage: python3 render_pages.py CAPS [page|reel|feed|all]     (CAPS = 3..10, "all" o lista "3,5")
Salida: davai_pagina_capN.jpg y davai_capN_viñetas_{reel,feed}.mp4
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

import render as R
import render_cap2_ig as IG
import render_ep3 as E3
import render_ep4 as E4
import render_saga as SG
from render import RED, WHITE, ease, font, FONT_BLACK, FONT_BOLD

HERE = Path(__file__).parent
U = R.UP
PAGE_W = 1024 * U
GUT = 6 * U
BRUSH = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"

META = {3: ("El primer combate", "VALOR"), 4: ("La derrota", "HONOR")}
META.update({n: (c["title"], c["value"]) for n, c in SG.CHAPTERS.items()})


def chapter(n):
    """(story, renderer class) with every segment that shows art."""
    if n == 3:
        return [dict(s) for s in E3.STORY], E3.Ep3
    if n == 4:
        return [dict(s) for s in E4.STORY], E4.Ep4
    story, cls = SG.build(n)
    return story, cls


# ---------- narration panels (replace the black cards) ----------
def card_panel(key, lines, red, prev_key):
    w, h = 512, 300
    if prev_key and prev_key in R.CROPS:
        base = R.CROPS[prev_key]
        s = max(w * U / base.width, h * U / base.height)
        bg = base.resize((int(base.width * s) + 1, int(base.height * s) + 1)).crop((0, 0, w * U, h * U))
        bg = Image.blend(bg.filter(ImageFilter.GaussianBlur(14 * U)), Image.new("RGB", bg.size, (6, 6, 8)), 0.72)
    else:
        bg = Image.new("RGB", (w * U, h * U), (10, 10, 12))
    d = ImageDraw.Draw(bg)
    size = 70 * U if len(lines) == 1 else 52 * U if len(lines) == 2 else 42 * U if len(lines) == 3 else 34 * U
    while size > 16 * U and max(d.textlength(l, font=font(BRUSH, size)) for l in lines) > (w - 60) * U:
        size -= 2 * U
    f = font(BRUSH, size)
    lh = size * 1.12
    y = (h * U - len(lines) * lh) / 2 - 6 * U
    for i, l in enumerate(lines):
        tw = d.textlength(l, font=f)
        d.text(((w * U - tw) / 2, y + i * lh), l, font=f, fill=RED if i in red else WHITE)
    # red brush underline
    by = y + len(lines) * lh + 10 * U
    d.polygon([(w * U * 0.28, by + 6 * U), (w * U * 0.72, by), (w * U * 0.71, by + 9 * U), (w * U * 0.3, by + 14 * U)], fill=RED)
    R.CROPS[key] = bg
    R.SOURCES[key] = bg.resize((w, h))
    R.BOXES[key] = (0, 0, w, h)
    return key


def convert(n, story):
    """Cards -> narration panels; returns new story and ordered page panel keys."""
    out, keys, prev = [], [], None
    for i, s in enumerate(story):
        if s["kind"] == "card":
            key = card_panel(f"card{n}_{i}", s["lines"], s.get("red", []), prev)
            seg = dict(kind="panel", src=key, dur=s["dur"] + 0.4, cap=[], path=[(0, 1.18, 0.5, 0.5), (1, 1.0, 0.5, 0.5)])
            for k in ("hit", "shake"):
                if k in s:
                    seg[k] = s[k]
            if s.get("lines") == E4.LOST:
                seg["hit"] = True
            out.append(seg)
            keys.append(key)
        else:
            out.append(s)
            if s["kind"] == "panel":
                keys.append(s["src"])
                prev = s["src"]
    return out, keys


# ---------- page ----------
def header(n, w):
    title, value = META[n]
    h = int(w * 0.30)
    im = Image.new("RGB", (w, h), (10, 10, 12))
    d = ImageDraw.Draw(im)
    lg = R.logo_img(int(w * 0.36))
    im.paste(lg, (int(w * 0.05), int(h * 0.5 - lg.height / 2)))
    x = int(w * 0.46)
    d.text((x, h * 0.14), f"CAPÍTULO {n}", font=font(FONT_BLACK, int(h * 0.15)), fill=WHITE)
    f = font(FONT_BLACK, int(h * 0.20))
    while d.textlength(title.upper(), font=f) > w * 0.51:
        f = font(FONT_BLACK, f.size - 4)
    d.text((x, h * 0.36), title.upper(), font=f, fill=RED)
    d.rectangle((x, h * 0.64, x + w * 0.42, h * 0.64 + 6 * U), fill=RED)
    d.text((x, h * 0.72), f"EL VALOR DE HOY: {value}", font=font(FONT_BOLD, int(h * 0.085)), fill=(200, 200, 200))
    return im


def footer(cls, w):
    h = int(w * 0.16)
    im = Image.new("RGB", (w, h), (10, 10, 12))
    d = ImageDraw.Draw(im)
    lg = R.logo_img(int(w * 0.26))
    im.paste(lg, (int(w * 0.04), int(h * 0.5 - lg.height / 2)))
    f = font(FONT_BLACK, int(h * 0.20))
    x = w * 0.36
    for part, c in (("HONOR · ", WHITE), ("VALOR", RED), (" · RESPETO", WHITE)):
        d.text((x, h * 0.20), part, font=f, fill=c)
        x += d.textlength(part, font=f)
    d.text((w * 0.36, h * 0.56), cls.OUTRO[0], font=font(FONT_BOLD, int(h * 0.15)), fill=(190, 190, 190))
    return im


def build_page(n, keys, cls):
    imgs = [R.CROPS[k] for k in keys]
    rows, cur = [], []
    for im in imgs:
        wide = im.width / im.height > 2.2
        if wide:
            if cur:
                rows.append(cur)
                cur = []
            rows.append([im])
            continue
        cur.append(im)
        if len(cur) == 2:
            rows.append(cur)
            cur = []
    if cur:
        rows.append(cur)
    inner = PAGE_W - 2 * GUT
    head, foot = header(n, inner), footer(cls, inner)
    laid = []
    for row in rows:
        aspects = [im.width / im.height for im in row]
        rh = int((inner - GUT * (len(row) - 1)) / sum(aspects))
        if len(row) == 1 and aspects[0] < 1.3:          # lone narrow panel: keep it from getting huge
            rh = int(inner * 0.62 / aspects[0]) if aspects[0] > 0.9 else int(inner * 0.55 / aspects[0])
        laid.append((row, aspects, rh))
    H = GUT + head.height + GUT + sum(rh + GUT for _, _, rh in laid) + foot.height + GUT
    page = Image.new("RGB", (PAGE_W, H), (245, 245, 245))
    y = GUT
    page.paste(head, (GUT, y))
    y += head.height + GUT
    for row, aspects, rh in laid:
        widths = [int(rh * a) for a in aspects]
        total = sum(widths) + GUT * (len(row) - 1)
        x = GUT + (inner - total) // 2
        for im, wdt in zip(row, widths):
            page.paste(im.resize((wdt, rh), Image.LANCZOS), (x, y))
            x += wdt + GUT
        y += rh + GUT
    page.paste(foot, (GUT, y))
    return page


# ---------- video ----------
PAGES = {}


def make_renderer(base):
    class Paged(base):
        def frame_page(self, seg, t, dur):
            L = self.L
            page = PAGES[seg["n"]]
            pw = L.W - 2 * L.margin
            sc = pw / page.width
            ph = int(page.height * sc)
            key = (seg["n"], pw)
            if key not in self.bgs:
                self.bgs[key] = page.resize((pw, ph), Image.LANCZOS)
            pg = self.bgs[key]
            im = Image.new("RGB", (L.W, L.H), (8, 8, 8))
            view = L.footer_y - 40 - 60
            travel = max(0, ph - view)
            y = 60 - travel * ease(max(0, t - 0.4) / (dur - 0.8))
            lim = view + 60                                   # keep the page above the footer
            vis = pg.crop((0, max(0, -int(y)), pw, min(ph, lim - int(y))))
            im.paste(vis, (L.margin, max(0, int(y))))
            im.paste(self.footer, (0, 0), self.footer)
            return im
    return Paged


def run(n, which):
    story, cls = chapter(n)
    story, keys = convert(n, story)
    page = build_page(n, keys, cls)
    PAGES[n] = page
    out_page = HERE / f"davai_pagina_cap{n}.jpg"
    page.resize((page.width // 2, page.height // 2), Image.LANCZOS).save(out_page, quality=90)
    print(out_page, page.size)
    if which == "page":
        return
    # page overview right after the intro
    at = next(i for i, s in enumerate(story) if s["kind"] == "intro") + 1
    story.insert(at, dict(kind="page", n=n, dur=6.0))
    marks, total = IG.bounds(story)
    hits = []
    for s, t0 in marks:
        if s.get("noenter"):
            hits.append(t0 + s["dur"])
        elif s.get("hit") or s["kind"] in ("product", "outro") or s.get("src") in ("e6", "e8", "f3", "f8"):
            hits.append(t0)
    wav = HERE / f"_tmp_music_pag{n}.wav"
    subprocess.run([sys.executable, str(HERE / "music.py"), str(wav), f"{total:.2f}"] + [f"{h:.2f}" for h in sorted(set(hits))], check=True)
    Paged = make_renderer(cls)
    for k, (w, h) in {"reel": (1080, 1920), "feed": (1080, 1350)}.items():
        if which in (k, "all"):
            R.render(f"pag{n}_{k}", w, h, story, renderer=Paged)
            src = HERE / f"davai_pag{n}_{k}.mp4"
            out = HERE / f"davai_cap{n}_viñetas_{k}.mp4"
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(src), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)], check=True)
            src.unlink()
            print(out)
    wav.unlink()


if __name__ == "__main__":
    caps = range(3, 11) if sys.argv[1] == "all" else [int(c) for c in sys.argv[1].split(",")]
    for c in caps:
        run(c, sys.argv[2] if len(sys.argv) > 2 else "all")
