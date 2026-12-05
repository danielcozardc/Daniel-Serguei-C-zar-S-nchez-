"""Presentación del equipo DAVAI con los pósters: SERGIO (el aprendiz), DAVAI (el mentor)
y las tres palabras HONOR · VALOR · RESPETO (pósters H, V y R).

Usage: python3 render_presentacion.py [reel|feed|all|stills|v2|v2-reel|v2-feed|v2-stills]
v2 = con tu clip de "Próximamente" al principio y el banner del catálogo al final (davai_presentacion_completa_*).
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
POSTER = {k: Image.open(HERE / "src_pres" / f"{k}.png").convert("RGB")
          for k in ("sergio", "davai", "honor", "valor", "respeto", "catalogo")}
CLIP = HERE / "src_pres" / "proximamente.mov"
CLIP_DUR = 9.8
FRAMES = Path("/tmp/claude-0/pres_clip")


def clip_frames(W, H):
    """Decode the user's intro clip once per output size (cover-cropped, 30 fps)."""
    d = FRAMES / f"{W}x{H}"
    if not (d / "done").exists():
        d.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(CLIP), "-vf",
                        f"fps={R.FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}", "-q:v", "2",
                        str(d / "%04d.jpg")], check=True)
        (d / "done").touch()
    return sorted(d.glob("*.jpg"))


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

    def frame_clip(self, seg, t, dur):
        L = self.L
        if "clip" not in self.bgs:
            self.bgs["clip"] = clip_frames(L.W, L.H)
        fr = self.bgs["clip"]
        return Image.open(fr[min(int(t * R.FPS), len(fr) - 1)]).convert("RGB")

    def frame_banner(self, seg, t, dur):
        """Landscape catalogue banner: shown whole, slow push-in, red CTA pulses below."""
        L = self.L
        tall = L.H / L.W > 1.5
        if tall:       # vertical: banner big, panning from Sergio and Davai to the slogan
            im = self.poster_frame("catalogo", 0, dur, zoom=0.0)
            if "banner_big" not in self.bgs:
                p = POSTER["catalogo"]
                h = int(L.H * 0.56)
                self.bgs["banner_big"] = p.resize((int(p.width * h / p.height), h), Image.LANCZOS)
            big = self.bgs["banner_big"]
            x = int((big.width - L.W) * ease(min(1, max(0, t - 0.4) / (dur - 1.4))))
            im.paste(big.crop((x, 0, x + L.W, big.height)), (0, int(L.H * 0.25)))
        else:
            im = self.poster_frame("catalogo", t, dur, zoom=0.04, fy=0.42)
        layer = Image.new("RGBA", (L.W, L.H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        y = L.H * (0.12 if tall else 0.05)
        a = ease((t - 0.3) / 0.4)
        if a > 0:
            text_center(d, L.W / 2, y, "ROPA Y MATERIAL", font(FONT_BLACK, 84 if tall else 64), WHITE + (int(255 * a),))
            text_center(d, L.W / 2, y + (100 if tall else 76), "PARA BOXEO Y FITNESS", font(FONT_BLACK, 84 if tall else 64),
                        RED + (int(255 * a),))
        b = ease((t - 1.2) / 0.4)
        if b > 0:
            pulse = 1 + 0.04 * np.sin(max(0, t - 1.6) * 6)
            bw, bh = 720 * pulse, 112 * pulse
            cy = L.H * (0.875 if tall else 0.86)
            d.rounded_rectangle((L.W / 2 - bw / 2, cy - bh / 2, L.W / 2 + bw / 2, cy + bh / 2), radius=56, fill=RED + (int(255 * b),))
            text_center(d, L.W / 2, cy - 30, "LINK EN BIO", font(FONT_BLACK, 54), WHITE + (int(255 * b),))
            if tall:
                text_center(d, L.W / 2, cy + bh / 2 + 30, "davaicombatsports.com", font(FONT_BOLD, 42), (220, 220, 220, int(255 * b)))
        im.paste(layer, (0, 0), layer)
        return im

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


STORY2 = [dict(kind="clip", dur=CLIP_DUR)] + STORY[:-1] + [dict(kind="banner", dur=5.6), dict(kind="outro", dur=3.4)]


def run(which="all"):
    global STORY
    name = "presentacion"
    if which.startswith("v2"):                       # v2, v2-stills: with the user's intro clip and the catalogue banner
        STORY, name = STORY2, "presentacion_completa"
        which = which[3:] or "all"
    marks, total = IG.bounds(STORY)
    if which == "stills":
        out = Path(f"/tmp/claude-0/{name}")
        out.mkdir(parents=True, exist_ok=True)
        for W, H, tag in ((1080, 1920, "r"), (1080, 1350, "f")):
            r = Presentacion(R.Layout(W, H), STORY)
            for i, (s, t0) in enumerate(marks):
                r.frame(t0 + s["dur"] * 0.7).resize((W // 3, H // 3)).save(out / f"{tag}{i:02d}_{s['kind']}.jpg", quality=85)
        return
    hits = [t0 for s, t0 in marks if s["kind"] in ("poster", "banner", "outro")] + [t0 + 0.35 for s, t0 in marks if s["kind"] == "value"]
    wav = HERE / f"_tmp_music_{name}.wav"
    subprocess.run([sys.executable, str(HERE / "music.py"), str(wav), f"{total:.2f}"] + [f"{h:.2f}" for h in sorted(hits)], check=True)
    for k, (w, h) in {"reel": (1080, 1920), "feed": (1080, 1350)}.items():
        if which in (k, "all"):
            R.render(f"{name}_tmp_{k}", w, h, STORY, renderer=Presentacion)
            src = HERE / f"davai_{name}_tmp_{k}.mp4"
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(src), "-map", "0:v", "-c:v", "copy", "-an",
                            "-movflags", "+faststart", str(HERE / f"davai_{name}_{k}_sin_musica.mp4")], check=True)
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(src), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                            str(HERE / f"davai_{name}_{k}.mp4")], check=True)
            src.unlink()
            print(k, "ok")
    wav.unlink()


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else "all")
