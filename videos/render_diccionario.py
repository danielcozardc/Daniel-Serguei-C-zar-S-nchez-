"""Diccionario DAVAI: el clip de IA del usuario (saludo, la V, levantar al rival) con la definición
de RESPETO, VALOR y HONOR en el boxeo encima. Se quita la pantalla final de CapCut; la V y el HONOR van a cámara lenta
para que dé tiempo a leer.

Usage: python3 render_diccionario.py [reel|feed|all|stills]
Salida: davai_diccionario_{reel,feed}_sin_musica.mp4 y davai_diccionario_{reel,feed}.mp4 (con música)
"""
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import render as R
import render_cap2_ig as IG
import render_cap3_teaser as T
from render import RED, WHITE, ease, font, text_center, FONT_BLACK, FONT_BOLD

HERE = Path(__file__).parent
CLIP = HERE / "src_pres" / "diccionario.mov"
FRAMES = Path("/tmp/claude-0/dicc_clip")
# (start, end, speed) of each scene in the source; speed < 1 = slow motion
SCENES = {"respeto": (0.0, 5.25, 1.0), "valor": (5.32, 7.92, 0.55), "honor": (7.98, 9.93, 0.5)}
WORDS = {
    "respeto": ("RESPETO", "/res·ˈpe·to/ · sustantivo masculino",
                "Saludar al rival, escuchar al entrenador y no humillar nunca al que pierde.", False),
    "valor": ("VALOR", "/ba·ˈlor/ · sustantivo masculino",
              "Subir al ring aunque tiemblen las piernas y levantarse después de caer.", True),
    "honor": ("HONOR", "/o·ˈnor/ · sustantivo masculino",
              "Pelear limpio y tender la mano al rival, ganes o pierdas.", False),
}


def scene_dur(k):
    a, b, sp = SCENES[k]
    return (b - a) / sp


def frames(k, W, H):
    d = FRAMES / f"{k}_{W}x{H}"
    if not (d / "done").exists():
        d.mkdir(parents=True, exist_ok=True)
        a, b, sp = SCENES[k]
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{a}", "-to", f"{b}", "-i", str(CLIP), "-vf",
                        f"setpts=PTS/{sp},fps={R.FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}",
                        "-q:v", "2", str(d / "%04d.jpg")], check=True)
        (d / "done").touch()
    return sorted(d.glob("*.jpg"))


def wrap(d, text, f, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) > maxw and cur:
            lines.append(cur)
            cur = w
        else:
            cur = t
    return lines + [cur]


class Diccionario(T.Teaser):
    OUTRO = ("DICCIONARIO DAVAI", "TRES PALABRAS. UN ESTILO DE VIDA.", "¿CUÁL TE DEFINE? COMENTA 👇".replace(" 👇", ""))

    def frame_word(self, seg, t, dur):
        L = self.L
        k = seg["key"]
        ck = ("dicc", k)
        if ck not in self.bgs:
            self.bgs[ck] = frames(k, L.W, L.H)
        fr = self.bgs[ck]
        im = Image.open(fr[min(int(t * R.FPS), len(fr) - 1)]).convert("RGB")
        tall = L.H / L.W > 1.5
        top = 0.56 if tall else 0.50
        grad = np.clip((np.linspace(0, 1, L.H) - (top - 0.08)) / 0.16, 0, 1) * 215
        im = Image.composite(Image.new("RGB", im.size, (0, 0, 0)),
                             im, Image.fromarray(np.repeat(grad[:, None], L.W, 1).astype(np.uint8)))
        word, phon, deff, red = WORDS[k]
        layer = Image.new("RGBA", (L.W, L.H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        # small tag on top
        a0 = ease(t / 0.4)
        tag = font(FONT_BLACK, 40)
        tw = d.textlength("DICCIONARIO DAVAI", font=tag)
        ty = L.H * (0.06 if tall else 0.04)
        d.rectangle((L.W / 2 - tw / 2 - 26, ty - 14, L.W / 2 + tw / 2 + 26, ty + 62), outline=RED + (int(255 * a0),), width=4)
        text_center(d, L.W / 2, ty, "DICCIONARIO DAVAI", tag, WHITE + (int(255 * a0),))
        x0 = 70
        y = L.H * top
        a = ease((t - 0.25) / 0.3)
        if a > 0:
            size = 150 if tall else 120
            s = 1 + 0.3 * (1 - a)
            d.text((x0, y - size * (s - 1) / 2), word, font=font(FONT_BLACK, int(size * s)), fill=(RED if red else WHITE) + (int(255 * a),))
            y += size + 22
        else:
            y += (150 if tall else 120) + 22
        b = ease((t - 0.7) / 0.35)
        if b > 0:
            d.text((x0 + 4, y), phon, font=font(FONT_BOLD, 40), fill=(170, 170, 170, int(255 * b)))
        y += 74
        c = ease((t - 1.2) / 0.4)
        if c > 0:
            d.rectangle((x0, y, x0 + 120, y + 8), fill=RED + (int(255 * c),))
            y += 30
            d.text((x0, y), "EN EL BOXEO:", font=font(FONT_BLACK, 46), fill=RED + (int(255 * c),))
            y += 66
            f = font(FONT_BOLD, 50 if tall else 44)
            for i, line in enumerate(wrap(d, deff, f, L.W - 2 * x0)):
                ci = ease((t - 1.45 - i * 0.25) / 0.35)
                if ci > 0:
                    d.text((x0, y), line, font=f, fill=WHITE + (int(255 * ci),))
                y += 66 if tall else 58
        im.paste(layer, (0, 0), layer)
        return im


STORY = [
    dict(kind="word", key="respeto", dur=scene_dur("respeto")),
    dict(kind="word", key="valor", dur=scene_dur("valor")),
    dict(kind="word", key="honor", dur=scene_dur("honor")),
    dict(kind="card", dur=3.2, lines=["HONOR · VALOR", "· RESPETO"], red=[], size=96, sub="No es solo boxeo. Es un estilo de vida."),
    dict(kind="outro", dur=3.4),
]


def run(which="all"):
    marks, total = IG.bounds(STORY)
    if which == "stills":
        out = Path("/tmp/claude-0/dicc")
        out.mkdir(parents=True, exist_ok=True)
        for W, H, tag in ((1080, 1920, "r"), (1080, 1350, "f")):
            r = Diccionario(R.Layout(W, H), STORY)
            for i, (s, t0) in enumerate(marks):
                r.frame(t0 + s["dur"] * 0.8).resize((W // 3, H // 3)).save(out / f"{tag}{i}_{s['kind']}.jpg", quality=85)
        return
    hits = [t0 + 0.25 for s, t0 in marks if s["kind"] == "word"] + [t0 for s, t0 in marks if s["kind"] == "outro"]
    wav = HERE / "_tmp_music_dicc.wav"
    subprocess.run([sys.executable, str(HERE / "music.py"), str(wav), f"{total:.2f}"] + [f"{h:.2f}" for h in sorted(hits)], check=True)
    for k, (w, h) in {"reel": (1080, 1920), "feed": (1080, 1350)}.items():
        if which in (k, "all"):
            R.render(f"dicc_tmp_{k}", w, h, STORY, renderer=Diccionario)
            src = HERE / f"davai_dicc_tmp_{k}.mp4"
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(src), "-map", "0:v", "-c:v", "libx264", "-crf", "21",
                            "-pix_fmt", "yuv420p", "-an", "-movflags", "+faststart", str(HERE / f"davai_diccionario_{k}_sin_musica.mp4")],
                           check=True)
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(HERE / f"davai_diccionario_{k}_sin_musica.mp4"), "-i", str(wav),
                            "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                            "-movflags", "+faststart", str(HERE / f"davai_diccionario_{k}.mp4")], check=True)
            src.unlink()
            print(k, "ok")
    wav.unlink()


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else "all")
