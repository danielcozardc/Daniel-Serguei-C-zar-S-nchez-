"""Temporada 2 · Davai vs Sombra · El combate. Segundo combate en el ring y gana DAVAI:
Sombra ataca con rabia, Davai no pierde la cabeza, contraataca y gana. Al final le tiende la pata.

Usage: python3 render_sombra_combate.py [reel|feed|all|stills]
Salida: davai_vs_sombra_combate_{reel,feed}_sin_musica.mp4 y davai_vs_sombra_combate_{reel,feed}.mp4 (con música)
"""
import random
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import render as R
import render_cap2_ig as IG
import render_rival as RV
from render import RED, WHITE, ease, font, text_center, FONT_BLACK, FONT_BOLD

HERE = Path(__file__).parent
DAVAI, SOMBRA, MASKS = RV.DAVAI, RV.SOMBRA, RV.MASKS
BLUE = (90, 170, 255)


def putr(im, char, cx, bottom, width, angle=0.0, alpha=1.0):
    """Like RV.put but can tilt the character (knock-back)."""
    c = char.resize((int(width), int(width * char.height / char.width)), Image.LANCZOS)
    m = MASKS[id(char)].resize(c.size, Image.LANCZOS)
    if alpha < 1:
        m = m.point(lambda v: int(v * alpha))
    if angle:
        c = c.rotate(angle, resample=Image.BICUBIC, expand=True)
        m = m.rotate(angle, resample=Image.BICUBIC, expand=True)
    im.paste(c, (int(cx - c.width / 2), int(bottom - c.height)), m)


def flash(im, k, col=(255, 255, 255), strength=0.65, length=0.22):
    if 0 <= k < length:
        im = Image.blend(im, Image.new("RGB", im.size, col), strength * (1 - k / length))
    return im


def shake(im, k, amp=22, length=0.4):
    if 0 <= k < length:
        sh = int(amp * (1 - k / length) * (1 if int(k * 40) % 2 else -1))
        im = im.transform(im.size, Image.AFFINE, (1, 0, sh, 0, 1, 0))
    return im


def burst(im, cx, cy, k, r=260, col=WHITE):
    """Comic impact star."""
    if not 0 <= k < 0.45:
        return
    a = 1 - k / 0.45
    s = 0.6 + 0.6 * ease(k / 0.15)
    d = ImageDraw.Draw(im, "RGBA")
    rnd = random.Random(int(cx + cy))
    pts = []
    for i in range(24):
        ang = i / 24 * 2 * np.pi
        rr = r * s * (1.0 if i % 2 == 0 else rnd.uniform(0.35, 0.55))
        pts.append((cx + rr * np.cos(ang), cy + rr * np.sin(ang)))
    d.polygon(pts, fill=col + (int(200 * a),))


class Combate(RV.Rival):
    OUTRO = ("TEMPORADA 2 · CAPÍTULO 3 · EL PERDÓN", "DAVAI GANA CON HONOR", "COMENTA \"LOBO\" Y TE AVISO")

    def frame_bell(self, seg, t, dur):
        L = self.L
        im = RV.ring_bg(L.W, L.H, 0.45).copy()
        layer = Image.new("RGBA", (L.W, L.H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        v = ease(t / 0.25)
        s = 1 + 0.5 * (1 - v)
        text_center(d, L.W / 2, L.H * 0.36, seg["round"], font(FONT_BLACK, int(150 * s)), WHITE + (int(255 * v),))
        d.rectangle((L.W * 0.3, L.H * 0.36 + 190, L.W * 0.7, L.H * 0.36 + 200), fill=RED + (int(255 * v),))
        if seg.get("sub"):
            c = ease((t - 0.6) / 0.35)
            if c > 0:
                text_center(d, L.W / 2, L.H * 0.36 + 240, seg["sub"], font(FONT_BOLD, 56), (220, 220, 220, int(255 * c)))
        im.paste(layer, (0, 0), layer)
        im = flash(im, t, strength=0.5)
        im = shake(im, t, 14, 0.3)
        im.paste(self.footer, (0, 0), self.footer)
        return im

    def frame_attack(self, seg, t, dur):
        """Sombra lunges three times; Davai holds his guard and steps back."""
        L = self.L
        im = RV.ring_bg(L.W, L.H, 0.85).copy()
        im = Image.blend(im, Image.new("RGB", im.size, (120, 0, 0)), 0.10 + 0.06 * abs(np.sin(t * 6)))
        w = L.W * 0.86
        hits = [0.7, 1.5, 2.3]
        lunge = sum(max(0, 1 - abs(t - h) / 0.22) for h in hits)
        back = 0.06 * L.W * min(1, t / dur * 1.3)
        putr(im, DAVAI, L.W * 0.88 + back + 22 * lunge, L.H + 30, w, angle=-3 * lunge)
        putr(im, SOMBRA, L.W * 0.12 + 150 * lunge, L.H + 30, w, angle=-6 * lunge)
        k = min((t - h for h in hits if t >= h), default=-1)
        burst(im, L.W * 0.58, L.H * 0.55, k, 220, (255, 60, 50))
        im = shake(im, k, 24, 0.35)
        self.texts(im, t, ["SOMBRA ATACA", "CON RABIA"], L.H * 0.08, 96, red=[1], delay=0.2)
        im.paste(self.footer, (0, 0), self.footer)
        return im

    def frame_calm(self, seg, t, dur):
        """Close-up of Davai: breathes, eyes on the rival. Cold blue light, slow push-in."""
        L = self.L
        z = 1.6 + 0.5 * ease(t / dur)
        sw, sh = DAVAI.size
        cw = sw / z
        ch = cw * L.H / L.W
        if ch > sh:
            ch = sh
            cw = ch * L.W / L.H
        cx, cy = 0.27 * sw, 0.52 * sh                  # Davai's face in the panel
        x0 = min(max(cx - cw / 2, 0), sw - cw)
        y0 = min(max(cy - ch / 2, 0), sh - ch)
        im = DAVAI.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((L.W, L.H), Image.LANCZOS)
        im = Image.blend(im, Image.new("RGB", im.size, (10, 30, 70)), 0.22)
        dark = Image.new("RGB", im.size, (0, 0, 0))
        grad = np.clip(1 - np.linspace(0, 1, L.H) / 0.38, 0, 1) * 170      # soft dark fade behind the title
        mask = Image.fromarray(np.repeat(grad[:, None], L.W, 1).astype(np.uint8))
        im = Image.composite(dark, im, mask)
        self.texts(im, t, seg["lines"], L.H * 0.07, 88, red=[1], delay=0.3)
        im.paste(self.footer, (0, 0), self.footer)
        return im

    def frame_counter(self, seg, t, dur):
        """Davai steps in: one clean combination, Sombra flies back and falls."""
        L = self.L
        im = RV.ring_bg(L.W, L.H).copy()
        w = L.W * 0.86
        h1, h2 = 0.8, 1.4
        step = ease((t - 0.3) / 0.5)
        knock = ease((t - h2) / 0.6)
        jab = max(0, 1 - abs(t - h1) / 0.18) + max(0, 1 - abs(t - h2) / 0.2)
        putr(im, SOMBRA, L.W * 0.12 - L.W * 0.55 * knock, L.H + 30 + 260 * knock, w, angle=30 * knock, alpha=1 - 0.3 * knock)
        putr(im, DAVAI, L.W * 0.95 - L.W * 0.25 * step - 90 * jab, L.H + 30, w, angle=4 * jab)
        k = min((t - h for h in (h1, h2) if t >= h), default=-1)
        burst(im, L.W * 0.42, L.H * 0.52, k, 300 if t >= h2 else 200, (255, 245, 210))
        im = flash(im, t - h2, strength=0.75, length=0.25)
        im = shake(im, k, 30, 0.45)
        self.texts(im, t, ["¡AHORA!", "¡DAVAI!"], L.H * 0.08, 120, red=[1], delay=0.6)
        im.paste(self.footer, (0, 0), self.footer)
        return im

    def frame_win(self, seg, t, dur):
        """Davai alone in the light, confetti, 'GANA DAVAI'."""
        L = self.L
        im = RV.ring_bg(L.W, L.H).copy()
        putr(im, DAVAI, L.W * 0.62, L.H + 30, L.W * (1.0 + 0.06 * ease(t / dur)))
        d = ImageDraw.Draw(im, "RGBA")
        rnd = random.Random(3)
        for _ in range(110):
            x0, sp, ph = rnd.uniform(0, L.W), rnd.uniform(260, 520), rnd.uniform(0, 3)
            y = (rnd.uniform(-L.H, 0) + sp * t) % (L.H * 1.1) - 40
            x = x0 + 30 * np.sin(t * 3 + ph)
            c = rnd.choice([RED, WHITE, (255, 210, 120)])
            s = rnd.uniform(8, 16)
            d.rectangle((x, y, x + s, y + s * 0.55), fill=c + (230,))
        im = flash(im, t, strength=0.6, length=0.3)
        self.texts(im, t, ["¡GANA", "DAVAI!"], L.H * 0.08, 150, red=[1], delay=0.15)
        im.paste(self.footer, (0, 0), self.footer)
        return im

    def frame_paw(self, seg, t, dur):
        """Sombra on one knee, Davai offers his paw; Sombra's red eyes soften."""
        L = self.L
        im = RV.ring_bg(L.W, L.H, 0.9).copy()
        w = L.W * 0.86
        rise = ease((t - 2.2) / 1.0)
        putr(im, SOMBRA, L.W * 0.16, L.H + 30 + 220 * (1 - rise), w, angle=8 * (1 - rise))
        putr(im, DAVAI, L.W * 0.86, L.H + 30, w)
        self.texts(im, t, ["BUEN COMBATE,", "SOMBRA"], L.H * 0.08, 84, red=[1], delay=0.3)
        c = ease((t - 2.6) / 0.5)
        if c > 0:
            layer = Image.new("RGBA", (L.W, L.H), (0, 0, 0, 0))
            dd = ImageDraw.Draw(layer)
            text_center(dd, L.W / 2, L.H * 0.08 + 230, "Davai le tiende la pata.", font(FONT_BOLD, 50), (230, 230, 230, int(255 * c)))
            im.paste(layer, (0, 0), layer)
        im.paste(self.footer, (0, 0), self.footer)
        return im


STORY = [
    dict(kind="faceoff", dur=4.4),
    dict(kind="card", dur=3.0, lines=["DAVAI VS SOMBRA", "EL COMBATE"], red=[1], size=96, sub="Temporada 2 · Capítulo 2"),
    dict(kind="bell", dur=2.0, round="ASALTO 1"),
    dict(kind="attack", dur=3.4),
    dict(kind="calm", dur=3.8, lines=["DAVAI NO PIERDE", "LA CABEZA"]),
    dict(kind="bell", dur=2.2, round="ASALTO 2", sub="Sombra se cansa. Davai respira."),
    dict(kind="calm", dur=3.4, lines=["GUARDIA ALTA.", "ESPERA SU MOMENTO"]),
    dict(kind="bell", dur=1.8, round="ASALTO 3"),
    dict(kind="counter", dur=3.4),
    dict(kind="win", dur=3.8),
    dict(kind="paw", dur=4.6),
    dict(kind="card", dur=3.6, lines=["LA RABIA PELEA.", "EL HONOR GANA."], red=[1], size=88,
         sub="Ganar no es ser más fuerte: es no perder la cabeza."),
    dict(kind="outro", dur=3.4),
]


def run(which="all"):
    if which == "stills":
        out = Path("/tmp/claude-0/combate")
        out.mkdir(parents=True, exist_ok=True)
        marks, total = IG.bounds(STORY)
        L = R.Layout(1080, 1920)
        r = Combate(L, STORY)
        for i, (s, t0) in enumerate(marks):
            r.frame(t0 + s["dur"] * 0.7).resize((360, 640)).save(out / f"{i:02d}_{s['kind']}.jpg", quality=85)
        return
    marks, total = IG.bounds(STORY)
    hits = [t0 for s, t0 in marks if s["kind"] in ("bell", "win", "outro")] + \
           [t0 + 1.1 for s, t0 in marks if s["kind"] == "faceoff"] + [t0 + 1.4 for s, t0 in marks if s["kind"] == "counter"]
    wav = HERE / "_tmp_music_combate.wav"
    subprocess.run([sys.executable, str(HERE / "music.py"), str(wav), f"{total:.2f}"] + [f"{h:.2f}" for h in sorted(hits)], check=True)
    for k, (w, h) in {"reel": (1080, 1920), "feed": (1080, 1350)}.items():
        if which in (k, "all"):
            R.render(f"combate_{k}", w, h, STORY, renderer=Combate)
            src = HERE / f"davai_combate_{k}.mp4"
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(src), "-map", "0:v", "-c:v", "copy", "-an",
                            "-movflags", "+faststart", str(HERE / f"davai_vs_sombra_combate_{k}_sin_musica.mp4")], check=True)
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(src), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                            str(HERE / f"davai_vs_sombra_combate_{k}.mp4")], check=True)
            src.unlink()
            print(k, "ok")
    wav.unlink()


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else "all")
