"""Detect white speech bubbles in a comic panel and replace their text."""
from PIL import Image, ImageDraw, ImageFilter, ImageChops


def detect(panel, min_area=900, thr=228):
    """Return list of (bbox, mask) for white bubble regions in a panel (PIL RGB, 1x)."""
    g = panel.convert("L").point(lambda v: 255 if v >= thr else 0)
    w, h = g.size
    work = g.copy()
    found = []
    label = 1
    for y in range(0, h, 3):
        for x in range(0, w, 3):
            if work.getpixel((x, y)) == 255:
                ImageDraw.floodfill(work, (x, y), 100)
                comp = work.point(lambda v: 255 if v == 100 else 0)
                work = ImageChops.lighter(work.point(lambda v: 0 if v == 100 else v), comp.point(lambda v: 50 if v else 0))
                bb = comp.getbbox()
                area = sum(1 for v in comp.crop(bb).getdata() if v)
                bw, bh = bb[2] - bb[0], bb[3] - bb[1]
                if area >= min_area and bw > 40 and bh > 25 and area / (bw * bh) > 0.45:
                    found.append((bb, comp))
    found.sort(key=lambda b: (b[0][0], b[0][1]))
    return found


def filled(comp, bb):
    """Bubble mask with its holes (the text) filled."""
    sub = comp.crop(bb)
    inv = sub.point(lambda v: 0 if v else 255)
    pad = Image.new("L", (sub.width + 2, sub.height + 2), 255)
    pad.paste(inv, (1, 1))
    ImageDraw.floodfill(pad, (0, 0), 128)
    outside = pad.crop((1, 1, sub.width + 1, sub.height + 1)).point(lambda v: 255 if v == 128 else 0)
    return outside.point(lambda v: 0 if v else 255)  # bubble + holes
