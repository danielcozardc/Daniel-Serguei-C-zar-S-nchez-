"""Presentación del equipo DAVAI con los pósters: SERGIO (el aprendiz), DAVAI (el mentor)
y las tres palabras HONOR · VALOR · RESPETO (pósters H, V y R).

Usage: python3 render_presentacion.py [reel|feed|all|stills]
Salida: davai_presentacion_{reel,feed}_sin_musica.mp4 y davai_presentacion_{reel,feed}.mp4 (con música)
"""
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import render as R
import render_cap2_ig as IG
import render_cap3_teaser as T
from render import RED, WHITE, ease, font, text_center, FONT_BLACK, FONT_BOLD

HERE = Path(__file__).parent
POSTER = {k: Image.open(HERE / "src_pres" / f"{k}.png").convert("RGB") for k in ("sergio", "davai", "honor", "valor", "respeto")}


class Presentacion(T.Teaser):
    OUTRO = ("CONOCE A SERGIO Y A DAVAI", "UN ESTILO DE VIDA", "SÍGUENOS · ACTIVA NOTIS")

    def poster_frame(self, key, t, dur, zoom=0.06, fy=0.5):
        """Whole poster fitted to the frame (nothing cropped), slow push-in, blurred copy behind."""
        L = self.L
        ck = ("pbg", key)
        if ck not in self.bgs:
            p = POSTER[key]
            s = max(L.W / p.width, L.H / p.height)
            bg = p.resize((int(p.width * s) + 1, int(p.height * s) + 1)).crop((0, 0, L.W, L.H))
            bg = Image.blend(bg.filter(ImageFilter.GaussianBlur(40)), Image.new("RGB", (L.W, L.H), (0, 0, 0)), 0.55)
            fit = min(L.W / p.width, L.H / p.height)
            self.bgs[ck] = (bg, p.resize((int(p.width * fit * (1 + zoom)), int(p.height * fit * (1 + zoom))), Image.LANCZOS), fit)
        bg, big, fit = self.bgs[ck]
        im = bg.copy()
        z = 1 + zoom * ease(t / dur)                      # 1 -> 1+zoom
        w, h = int(POSTER[key].width * fit * z), int(POSTER[key].height * fit * z)
        pim = big.resize((w, h), Image.BILINEAR) if z < 1 + zoom - 1e-3 else big
        x, y = (L.W - w) // 2, int((L.H - h) * fy)
        if w > L.W or h > L.H:                            # crop the part that falls off the frame
            cx0, cy0 = max(0, -x), max(0, -y)
            pim = pim.crop((cx0, cy0, cx0 + min(w, L.W), cy0 + min(h, L.H)))
            x, y = max(x, 0), max(y, 0)
        im.paste(pim, (x, y))
        return im

    def frame_poster(self, seg, t, dur):
        return self.poster_frame(seg["key"], t, dur, zoom=0.05)

    def frame_value(self, seg, t, dur):
        """H / V / R posters: the word punches in over the dark bottom, with its meaning."""
        L = self.L
        im = self.poster_frame(seg["key"], t, dur, zoom=0.08)
        grad = np.clip((np.linspace(0, 1, L.H) - 0.55) / 0.3, 0, 1) * 200
        shade = Image.fromarray(np.repeat(grad[:, None], L.W, 1).astype(np.uint8))
        im = Image.composite(Image.new("RGB", im.size, (0, 0, 0)), im, shade)
        layer = Image.new("RGBA", (L.W, L.H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        a = ease((t - 0.35) / 0.3)
        if a > 0:
            s = 1 + 0.45 * (1 - a)
            size = 170 if L.H / L.W > 1.5 else 140
            f = font(FONT_BLACK, int(size * s))
            col = RED if seg.get("red") else WHITE
            y = L.H * 0.70 - size * (s - 1) / 2
            text_center(d, L.W / 2, y, seg["word"], f, col + (int(255 * a),))
            d.rectangle((L.W * 0.3, L.H * 0.70 + size + 20, L.W * 0.7, L.H * 0.70 + size + 30), fill=RED + (int(255 * a),))
        b = ease((t - 1.0) / 0.4)
        if b > 0:
            size = 170 if L.H / L.W > 1.5 else 140
            text_center(d, L.W / 2, L.H * 0.70 + size + 60, seg["sub"], font(FONT_BOLD, 52), (235, 235, 235, int(255 * b)))
        im.paste(layer, (0, 0), layer)
        if t < 0.3:                                        # light flash as the word lands
            im = Image.blend(im, Image.new("RGB", im.size, (255, 255, 255)), 0.0)
        return im


STORY = [
    dict(kind="card", dur=2.4, lines=["CONOCE", "AL EQUIPO", "DAVAI"], red=[2], size=110),
    dict(kind="poster", key="sergio", dur=5.2),
    dict(kind="poster", key="davai", dur=5.2),
    dict(kind="card", dur=2.4, lines=["Y SUS TRES", "PALABRAS"], red=[1], size=110),
    dict(kind="value", key="honor", word="HONOR", sub="Tender la mano al que cae.", dur=4.2),
    dict(kind="value", key="valor", word="VALOR", sub="Seguir subiendo aunque cueste.", red=True, dur=4.2),
    dict(kind="value", key="respeto", word="RESPETO", sub="Saludar al rival. Siempre.", dur=4.2),
    dict(kind="card", dur=2.8, lines=["NO ES SOLO", "UN DEPORTE.", "ES UN ESTILO", "DE VIDA."], red=[3], size=92),
    dict(kind="outro", dur=3.4),
]


def run(which="all"):
    marks, total = IG.bounds(STORY)
    if which == "stills":
        out = Path("/tmp/claude-0/pres")
        out.mkdir(parents=True, exist_ok=True)
        for W, H, tag in ((1080, 1920, "r"), (1080, 1350, "f")):
            r = Presentacion(R.Layout(W, H), STORY)
            for i, (s, t0) in enumerate(marks):
                r.frame(t0 + s["dur"] * 0.7).resize((W // 3, H // 3)).save(out / f"{tag}{i:02d}_{s['kind']}.jpg", quality=85)
        return
    hits = [t0 for s, t0 in marks if s["kind"] in ("poster", "outro")] + [t0 + 0.35 for s, t0 in marks if s["kind"] == "value"]
    wav = HERE / "_tmp_music_pres.wav"
    subprocess.run([sys.executable, str(HERE / "music.py"), str(wav), f"{total:.2f}"] + [f"{h:.2f}" for h in sorted(hits)], check=True)
    for k, (w, h) in {"reel": (1080, 1920), "feed": (1080, 1350)}.items():
        if which in (k, "all"):
            R.render(f"pres_{k}", w, h, STORY, renderer=Presentacion)
            src = HERE / f"davai_pres_{k}.mp4"
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(src), "-map", "0:v", "-c:v", "copy", "-an",
                            "-movflags", "+faststart", str(HERE / f"davai_presentacion_{k}_sin_musica.mp4")], check=True)
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(src), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                            str(HERE / f"davai_presentacion_{k}.mp4")], check=True)
            src.unlink()
            print(k, "ok")
    wav.unlink()


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else "all")
