"""Cómic completo: Capítulo 1 + Capítulo 2 en un solo vídeo, y PDF con las páginas.

Usage: python3 render_full.py [reel|feed|pdf|all]
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

import render as R

C1_COMIC, C1_BOXES, C1_STORY = R.COMIC, dict(R.BOXES), R.STORY
import render_cap2 as C2  # noqa: E402  (switches R.COMIC/BOXES to chapter 2)

HERE = Path(__file__).parent
C2_COMIC, C2_BOXES = R.COMIC, dict(R.BOXES)

R.BOXES = {f"c1_{k}": v for k, v in C1_BOXES.items()}
R.BOXES.update({f"c2_{k}": v for k, v in C2_BOXES.items()})
R.BOXES["logo"] = C1_BOXES["logo"]
R.BOXES["title"] = C2_BOXES["title"]
R.SOURCES = {k: (C1_COMIC if k.startswith("c1_") or k == "logo" else C2_COMIC) for k in R.BOXES}
R.CROPS.clear()


def tag(segs, prefix):
    out = []
    for s in segs:
        s = dict(s)
        if "src" in s:
            s["src"] = prefix + s["src"]
        out.append(s)
    return out


class Full(C2.Cap2):
    frame_intro = R.Renderer.frame_intro

    def frame_chapter(self, seg, t, dur):
        return C2.Cap2.frame_intro(self, t, dur)


STORY = (
    tag(C1_STORY[:-1], "c1_")                       # intro + 7 panels of chapter 1
    + [dict(kind="chapter", dur=3.0)]               # "Capítulo 2 · Disciplina en acción"
    + tag(C2.STORY[1:], "c2_")                      # chapter 2 panels + rashguard + outro
)


def make_pdf():
    W, H = 1240, 1754  # A4 @150dpi
    font = R.font

    def page(img=None):
        p = Image.new("RGB", (W, H), (8, 8, 8))
        if img is not None:
            s = min((W - 80) / img.width, (H - 80) / img.height)
            im = img.resize((int(img.width * s), int(img.height * s)), Image.LANCZOS)
            p.paste(im, ((W - im.width) // 2, (H - im.height) // 2))
        return p

    cover = page()
    d = ImageDraw.Draw(cover)
    lg = R.logo_img(900)
    cover.paste(lg, ((W - lg.width) // 2, 380))
    R.text_center(d, W / 2, 1000, "PEQUEÑOS GUERREROS,", font(R.FONT_BLACK, 80), R.WHITE)
    R.text_center(d, W / 2, 1095, "GRANDES HISTORIAS", font(R.FONT_BLACK, 80), R.RED)
    d.rectangle((W / 2 - 300, 1215, W / 2 + 300, 1225), fill=R.RED)
    R.text_center(d, W / 2, 1270, "CAPÍTULO 1 · CAPÍTULO 2", font(R.FONT_BOLD, 44), (190, 190, 190))
    R.text_center(d, W / 2, H - 140, "HONOR · VALOR · RESPETO", font(R.FONT_BOLD, 40), R.WHITE)

    back = page()
    d = ImageDraw.Draw(back)
    R.text_center(d, W / 2, 140, "EL RASHGUARD", font(R.FONT_BLACK, 90), R.WHITE)
    R.text_center(d, W / 2, 245, "DE LOS GUERREROS", font(R.FONT_BLACK, 90), R.RED)
    prod = C2.PRODUCT
    s = min((W - 160) / prod.width, 1100 / prod.height)
    prod = prod.resize((int(prod.width * s), int(prod.height * s)), Image.LANCZOS)
    back.paste(prod, ((W - prod.width) // 2, 420), prod)
    R.text_center(d, W / 2, H - 200, "COLECCIÓN DAVAI 2026", font(R.FONT_BLACK, 56), R.WHITE)
    R.text_center(d, W / 2, H - 120, "EST. 2026 · UN ESTILO DE VIDA", font(R.FONT_BOLD, 36), (170, 170, 170))

    pages = [cover, page(C1_COMIC), page(C2_COMIC), back]
    out = HERE / "davai_comic_completo.pdf"
    pages[0].save(out, save_all=True, append_images=pages[1:], resolution=150)
    for i, p in enumerate(pages, 1):
        p.save(HERE / f"davai_comic_pag{i}.jpg", quality=92)
    print(out)


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    if which in ("pdf", "all"):
        make_pdf()
    for k, (w, h) in {"reel": (1080, 1920), "feed": (1080, 1350)}.items():
        if which in (k, "all"):
            R.render(f"comic_completo_{k}", w, h, STORY, renderer=Full)
