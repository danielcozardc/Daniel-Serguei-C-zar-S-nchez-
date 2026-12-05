"""Capítulo 2 optimizado para Instagram: gancho en el primer segundo, espaldas HONOR·VALOR·RESPETO,
rashguard al final y música original sincronizada.

Usage: python3 render_cap2_ig.py [reel|feed|all]
"""
import subprocess
import sys
from pathlib import Path

import render as R
import render_cap2 as C2
import render_cap2_espalda as E  # patches the sunset panel backs

HERE = Path(__file__).parent

p4 = next(s for s in E.STORY if s.get("src") == "p4")
COLD_OPEN = dict(p4, dur=2.4, noenter=True, cap=["EL LOBO HA VUELTO", "CAPÍTULO 2"], shake=[0.12, 0.55],
                 path=[(0, 1.55, 0.62, 0.45), (0.5, 1.4, 0.6, 0.45), (1, 1.15, 0.5, 0.45)])
STORY = [COLD_OPEN, dict(kind="intro", dur=2.2)] + [s for s in E.STORY[1:]]


def bounds(segs):
    t, out = 0.0, []
    for s in segs:
        out.append((s, t))
        t += s["dur"]
    return out, t


def run(which="all"):
    marks, total = bounds(STORY)
    # impacts: end of cold open (drop), start of sunset panel, rashguard, outro
    hits = [STORY[0]["dur"]]
    for s, t0 in marks:
        if s.get("src") == "p8" or s["kind"] in ("product", "outro"):
            hits.append(t0)
    wav = HERE / "_tmp_music.wav"
    subprocess.run([sys.executable, str(HERE / "music.py"), str(wav), f"{total:.2f}"] + [f"{h:.2f}" for h in hits], check=True)
    for k, (w, h) in {"reel": (1080, 1920), "feed": (1080, 1350)}.items():
        if which in (k, "all"):
            R.render(f"cap2_ig_{k}", w, h, STORY, renderer=C2.Cap2)
            src = HERE / f"davai_cap2_ig_{k}.mp4"
            out = HERE / f"davai_cap2_ig_{k}_musica.mp4"
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(src), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)], check=True)
            src.unlink()
            print(out)
    wav.unlink()


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else "all")
