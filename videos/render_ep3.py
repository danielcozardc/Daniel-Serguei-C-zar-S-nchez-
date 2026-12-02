"""Episodio 3 · El primer combate. Montado con las ilustraciones de los capítulos 1 y 2:
se borran los bocadillos originales y se escriben los diálogos nuevos del combate.

Usage: python3 render_ep3.py [reel|feed|all|preview]
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

import render as R
import render_cap2 as C2
import render_cap2_espalda as E  # noqa: F401  (HONOR·VALOR·RESPETO on the sunset backs, key "p8")
import render_cap2_ig as IG
import bubbles
import render_cap2_navidad_sudadera as S
from render import RED, WHITE, ease, font, text_center, FONT_BLACK, FONT_BOLD

HERE = Path(__file__).parent
BUBBLE_FONT = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
INK = (25, 25, 25)

C1 = Image.open(HERE / "src" / "comic.png").convert("RGB")
C2IMG = C2.comic
B1 = {"p1": (272, 0, 706, 323), "p2": (708, 0, 1254, 323), "p3": (0, 327, 671, 613), "p4": (673, 327, 1254, 613),
      "p5": (138, 615, 671, 906), "p6": (674, 615, 1254, 906), "p7": (0, 908, 1254, 1125)}

# key: (chapter image, box, new bubble texts left->right, optional caption box (x0,y0,x1,y1,text) in panel px)
PANELS = {
    "e0": (C2IMG, C2.PANELS["p4"], [], (176, 18, 322, 116, "Primer asalto. Todo lo entrenado, aquí.")),
    "e1": (C2IMG, C2.PANELS["p1"], ["Davai… ¿y si pierdo?"], None),
    "e2": (C2IMG, C2.PANELS["p2"], ["Valor no es no tener miedo. Es subir al ring con él."], None),
    "e3": (C2IMG, C2.PANELS["p3"], ["¿Nervioso, guerrero?", "Me tiemblan las manos."], None),
    "e4": (C1, B1["p2"], ["Eso es que estás listo. Guardia alta y respira.", "¡Vamos allá!"], None),
    "e5": (C2IMG, C2.PANELS["p5"], ["¡Arriba! El golpe más difícil es el que aguantas.", "¡No me rindo!"], None),
    "e6": (C1, B1["p3"], ["¡Ahora! ¡Directo!", "¡DAVAI!"], None),
    "e7": (C2IMG, C2.PANELS["p7"], ["¡Lo conseguí, Davai!", "Lo sabía, guerrero. Has ganado con honor."], None),
    "e8": (C2IMG, C2.PANELS["p8"], ["¿Y ahora qué, Davai?", "A por el siguiente. Siempre juntos."], None),
}


def fit_text(draw, text, w, h, max_size=None):
    """Greedy word wrap with the largest font size that fits in w x h."""
    size = max_size or int(h / 2)
    while size > 10:
        f = font(BUBBLE_FONT, size)
        words, lines, cur = text.split(), [], ""
        for wd in words:
            t = (cur + " " + wd).strip()
            if draw.textlength(t, font=f) <= w:
                cur = t
            else:
                if cur:
                    lines.append(cur)
                cur = wd
        lines.append(cur)
        lh = size * 1.18
        if len(lines) * lh <= h and all(draw.textlength(l, font=f) <= w for l in lines):
            return f, lines, lh
        size -= 2
    return font(BUBBLE_FONT, 10), [text], 12


def draw_block(img, box, text, max_size=None):
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = box
    f, lines, lh = fit_text(d, text, x1 - x0, y1 - y0, max_size)
    ty = y0 + ((y1 - y0) - len(lines) * lh) / 2
    for i, l in enumerate(lines):
        w = d.textlength(l, font=f)
        d.text((x0 + (x1 - x0 - w) / 2, ty + i * lh), l, font=f, fill=INK)


def build_panel(key):
    img, box, texts, capbox = PANELS[key]
    R.BOXES[key] = box
    R.SOURCES[key] = img
    R.CROPS.pop(key, None)
    up = R.crop(key).copy() if not (box == C2.PANELS["p8"] and img is C2IMG) else R.CROPS["p8"].copy()
    U = R.UP
    p1x = img.crop(box)
    found = bubbles.detect(p1x)
    if len(found) != len(texts):
        raise SystemExit(f"{key}: {len(found)} bocadillos detectados, {len(texts)} textos")
    for (bb, comp), text in zip(found, texts):
        m = bubbles.filled(comp, bb).filter(ImageFilter.MinFilter(3))
        m_up = m.resize((m.width * U, m.height * U), Image.BILINEAR).point(lambda v: 255 if v > 128 else 0)
        up.paste((255, 255, 255), (bb[0] * U, bb[1] * U), m_up)
        # inscribed text area (bubbles are ellipse-like)
        bw, bh = (bb[2] - bb[0]) * U, (bb[3] - bb[1]) * U
        ix, iy = bw * 0.13, bh * 0.18
        draw_block(up, (bb[0] * U + ix, bb[1] * U + iy, bb[2] * U - ix, bb[3] * U - iy), text, max_size=int(15 * U))
    if capbox:
        x0, y0, x1, y1, text = capbox
        d = ImageDraw.Draw(up)
        d.rectangle((x0 * U, y0 * U, x1 * U, y1 * U), fill=(250, 248, 240), outline=INK, width=U * 2)
        draw_block(up, (x0 * U + 16, y0 * U + 12, x1 * U - 16, y1 * U - 12), text, max_size=int(14 * U))
    R.CROPS[key] = up
    return up


for k in PANELS:
    build_panel(k)


class Ep3(C2.Cap2):
    OUTRO = ("CAPÍTULO 4 · MUY PRONTO", "UN ESTILO DE VIDA", "COMENTA \"LOBO\" Y TE AVISO")
    PRODUCT_TXT = ("LA SUDADERA", "DEL PRIMER COMBATE", "COLECCIÓN DAVAI 2026")
    INTRO = ("C A P Í T U L O   3", "EL PRIMER", "COMBATE")

    def frame_product(self, seg, t, dur):
        """Hoodie turning from front (red V) to back (HONOR · VALOR · RESPETO)."""
        t1, t2 = 1.9, 2.5
        if t < t1:
            img = S.canvas(S.FRONT, 1)
        elif t < (t1 + t2) / 2:
            img = S.canvas(S.FRONT, 1 - ease((t - t1) / ((t2 - t1) / 2)))
        elif t < t2:
            img = S.canvas(S.BACK, ease((t - (t1 + t2) / 2) / ((t2 - t1) / 2)))
        else:
            img = S.canvas(S.BACK, 1)
        old = C2.PRODUCT
        C2.PRODUCT = img
        try:
            return super().frame_product(seg, t, dur)
        finally:
            C2.PRODUCT = old

    def frame_intro(self, t, dur):
        L = self.L
        im = Image.new("RGB", (L.W, L.H), (8, 8, 8))
        cx, cy = L.W / 2, L.H / 2
        s = 0.85 + 0.15 * ease(t / 0.7)
        lg = R.logo_img(int(min(L.W - 160, 700) * s)).convert("RGBA")
        lg.putalpha(int(255 * ease(t / 0.5)))
        im.paste(lg, (int(cx - lg.width / 2), int(cy - lg.height - 120)), lg)
        layer = Image.new("RGBA", (L.W, L.H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        a = ease((t - 0.5) / 0.4)
        if a > 0:
            text_center(d, cx, cy - 70, self.INTRO[0], font(FONT_BLACK, 64), WHITE + (int(255 * a),))
            lw = int(L.W * 0.62 * ease((t - 0.7) / 0.4))
            d.rectangle((cx - lw / 2, cy + 22, cx + lw / 2, cy + 32), fill=RED + (int(255 * a),))
        b = ease((t - 0.9) / 0.35)
        if b > 0:
            sc = 1 + 0.35 * (1 - b)
            f = font(FONT_BLACK, int(104 * sc))
            text_center(d, cx, cy + 60 - 50 * (sc - 1), self.INTRO[1], f, WHITE + (int(255 * b),))
            text_center(d, cx, cy + 175 - 50 * (sc - 1), self.INTRO[2], f, RED + (int(255 * b),))
        c = ease((t - 1.5) / 0.4)
        if c > 0:
            f = font(FONT_BOLD, 40)
            text_center(d, cx, cy + 340, "MÁS QUE UN DEPORTE", f, WHITE + (int(255 * c),))
            text_center(d, cx, cy + 396, "UNA MEJOR VERSIÓN DE TI", f, RED + (int(255 * c),))
        im.paste(layer, (0, 0), layer)
        return im


def P(key, dur, cap, path, shake=None, **kw):
    d = dict(kind="panel", src=key, dur=dur, cap=cap, path=path, **kw)
    if shake:
        d["shake"] = shake
    return d


# camera: read left bubble, then right bubble, then pull back
LR = lambda ly, ry, lx=0.28, rx=0.74: [(0, 1.45, lx, ly), (0.22, 1.45, lx, ly), (0.52, 1.42, rx, ry), (0.7, 1.42, rx, ry), (1, 1.02, 0.5, 0.5)]
ONE = lambda x, y: [(0, 1.45, x, y), (0.4, 1.45, x, y), (0.8, 1.15, 0.45, 0.5), (1, 1.02, 0.5, 0.5)]

STORY = [
    P("e0", 2.4, ["CAPÍTULO 3", "EL PRIMER COMBATE"], [(0, 1.55, 0.62, 0.45), (0.5, 1.4, 0.6, 0.45), (1, 1.15, 0.5, 0.45)],
      shake=[0.12, 0.55], noenter=True),
    dict(kind="intro", dur=2.6),
    P("e1", 3.6, ["PRIMER", "TORNEO"], ONE(0.55, 0.22)),
    P("e2", 4.2, ["VALOR NO ES", "NO TENER MIEDO"], ONE(0.55, 0.22)),
    P("e3", 4.4, ["ANTES DEL COMBATE,", "TIEMBLAN LAS MANOS"], LR(0.25, 0.25, 0.25, 0.82)),
    P("e4", 4.6, ["GUARDIA ALTA,", "MENTE FRÍA"], LR(0.3, 0.3, 0.22, 0.78), shake=[0.75]),
    P("e5", 4.8, ["EL GOLPE MÁS DIFÍCIL", "ES EL QUE AGUANTAS"], LR(0.25, 0.42, 0.25, 0.8), shake=[0.05]),
    P("e6", 4.2, ["Y TE LEVANTAS.", "¡DAVAI!"], LR(0.3, 0.3, 0.38, 0.85), shake=[0.55, 0.8]),
    P("e7", 4.8, ["HAS GANADO", "CON HONOR"], LR(0.2, 0.22, 0.4, 0.74), shake=[0.7]),
    P("e8", 6.0, ["ESTO SOLO", "ACABA DE EMPEZAR"], LR(0.3, 0.3, 0.28, 0.72)),
    dict(kind="product", dur=5.4),
    dict(kind="outro", dur=3.4),
]


def remux_xmas():
    """Same video, Christmas soundtrack (sleigh bells + Carol of the Bells) instead of the plain beat."""
    marks, total = IG.bounds(STORY)
    hits = [STORY[0]["dur"]] + [t0 for s, t0 in marks if s.get("src") in ("e6", "e8") or s["kind"] in ("product", "outro")]
    wav = HERE / "_tmp_music_ep3_xmas.wav"
    subprocess.run([sys.executable, str(HERE / "music.py"), str(wav), f"{total:.2f}"] + [f"{h:.2f}" for h in hits] + ["--xmas"], check=True)
    for k in ("reel", "feed"):
        src = HERE / f"davai_ep3_primer_combate_{k}.mp4"
        out = HERE / f"davai_ep3_primer_combate_{k}_navidad.mp4"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(src), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)], check=True)
        print(out)
    wav.unlink()


def run(which="all"):
    if which == "xmas":
        return remux_xmas()
    if which == "preview":
        for k in PANELS:
            R.CROPS[k].resize((R.CROPS[k].width // 2, R.CROPS[k].height // 2)).save(f"/tmp/claude-0/prev/{k}.png")
        return
    marks, total = IG.bounds(STORY)
    hits = [STORY[0]["dur"]] + [t0 for s, t0 in marks if s.get("src") in ("e6", "e8") or s["kind"] in ("product", "outro")]
    wav = HERE / "_tmp_music_ep3.wav"
    subprocess.run([sys.executable, str(HERE / "music.py"), str(wav), f"{total:.2f}"] + [f"{h:.2f}" for h in hits], check=True)
    for k, (w, h) in {"reel": (1080, 1920), "feed": (1080, 1350)}.items():
        if which in (k, "all"):
            R.render(f"ep3_{k}", w, h, STORY, renderer=Ep3)
            src = HERE / f"davai_ep3_{k}.mp4"
            out = HERE / f"davai_ep3_primer_combate_{k}.mp4"
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(src), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)], check=True)
            src.unlink()
            print(out)
    wav.unlink()


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else "all")
