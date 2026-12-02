"""Episodio 4 · La derrota. El niño pelea contra un rival más fuerte, pierde, le pide ayuda a Davai y Davai le enseña honor.
Montado con las ilustraciones de los capítulos 1 y 2 (bocadillos reescritos) y carteles negros para el combate.

Usage: python3 render_ep4.py [reel|feed|all|preview]
"""
import subprocess
import sys
from pathlib import Path

import render as R
import render_cap2 as C2
import render_cap2_ig as IG
import render_cap3_teaser as T
import render_ep3 as E3

HERE = Path(__file__).parent
C1, C2IMG, B1 = E3.C1, E3.C2IMG, E3.B1

NEW = {
    "f0": (C2IMG, C2.PANELS["p4"], [], (176, 18, 322, 116, "Segundo torneo. Esta vez, el rival es más fuerte.")),
    "f1": (C2IMG, C2.PANELS["p3"], ["Ojo, guerrero. Es rápido y pega fuerte.", "Tranquilo. Lo tengo."], None),
    "f2": (C2IMG, C2.PANELS["p1"], ["He perdido, Davai… No sirvo para esto."], None),
    "f3": (C1, B1["p1"], ["Davai, ayúdame. Quiero aprender de verdad.", "Para eso estoy. Primero, lo más importante: el honor."], None),
    "f4": (C2IMG, C2.PANELS["p2"], ["Honor es felicitar al que te ganó y volver más fuerte."], None),
    "f8": (C2IMG, C2.PANELS["p7"], ["Voy a felicitar a Leo.", "Eso es honor, guerrero. Ahora, a entrenar."], None),
    "f5": (C1, B1["p2"], ["Guardia alta. Él veía venir tu golpe.", "¡Entendido! Otra vez."], None),
    "f6": (C2IMG, C2.PANELS["p5"], ["Cada día un poco más.", "Así se vuelve, guerrero."], None),
    "f7": (C2IMG, C2.PANELS["p8"], ["¿Crees que podré ganarle?", "Con honor y trabajo, estarás listo. Siempre juntos."], None),
}
E3.PANELS.update(NEW)
for k in NEW:
    E3.build_panel(k)


class Ep4(E3.Ep3):
    INTRO = ("C A P Í T U L O   4", "LA", "DERROTA")
    OUTRO = ("CAPÍTULO 5 · LA REVANCHA", "UN ESTILO DE VIDA", "COMENTA \"LOBO\" Y TE AVISO")
    PRODUCT_TXT = ("LA SUDADERA", "DEL HONOR", "COLECCIÓN DAVAI 2026")
    frame_card = T.Teaser.frame_card


P, LR, ONE = E3.P, E3.LR, E3.ONE
LOST = ["HA", "PERDIDO"]

STORY = [
    P("f0", 2.6, ["CAPÍTULO 4", "LA DERROTA"], [(0, 1.55, 0.62, 0.45), (0.5, 1.4, 0.6, 0.45), (1, 1.15, 0.5, 0.45)],
      shake=[0.12, 0.55], noenter=True),
    dict(kind="intro", dur=2.6),
    dict(kind="card", dur=2.4, lines=["SEGUNDO TORNEO", "UN RIVAL", "MÁS FUERTE"], red=[2], size=92),
    P("f1", 4.4, ["CONFIAR DEMASIADO", "TAMBIÉN ES UN ERROR"], LR(0.25, 0.25, 0.25, 0.82)),
    dict(kind="card", dur=2.0, lines=["ASALTO 1"], red=[0], size=130),
    dict(kind="card", dur=2.0, lines=["ASALTO 2", "VA POR DETRÁS"], red=[1], size=110),
    dict(kind="card", dur=2.4, lines=["ASALTO 3", "NO LLEGA"], red=[1], size=110),
    dict(kind="card", dur=2.8, lines=["LOS JUECES", "DECIDEN…"], red=[], size=100),
    dict(kind="card", dur=2.6, lines=LOST, red=[1], size=150),
    P("f2", 4.0, ["PERDER", "DUELE"], ONE(0.55, 0.22)),
    P("f3", 5.0, ["DAVAI,", "AYÚDAME"], LR(0.22, 0.25, 0.3, 0.78)),
    P("f4", 4.6, ["DAVAI TE ENSEÑA", "HONOR"], ONE(0.55, 0.22)),
    dict(kind="card", dur=3.0, lines=["HONOR", "NO ES GANAR.", "ES CÓMO PIERDES"], red=[0], size=96),
    P("f8", 4.8, ["ESO", "ES HONOR"], LR(0.2, 0.22, 0.4, 0.74), shake=[0.7]),
    P("f5", 4.4, ["VOLVER", "A EMPEZAR"], LR(0.3, 0.3, 0.22, 0.78), shake=[0.75]),
    P("f6", 4.4, ["CADA DÍA", "UN POCO MÁS"], LR(0.25, 0.42, 0.25, 0.8)),
    P("f7", 5.6, ["HONOR HOY,", "REVANCHA MAÑANA"], LR(0.3, 0.3, 0.28, 0.72)),
    dict(kind="product", dur=5.4),
    dict(kind="outro", dur=3.4),
]


def run(which="all"):
    if which == "preview":
        out = Path("/tmp/claude-0/prev4")
        out.mkdir(parents=True, exist_ok=True)
        for k in NEW:
            R.CROPS[k].resize((R.CROPS[k].width // 2, R.CROPS[k].height // 2)).save(out / f"{k}.png")
        return
    marks, total = IG.bounds(STORY)
    hits = [STORY[0]["dur"]] + [t0 for s, t0 in marks
                                if s.get("lines") == LOST or s.get("src") in ("f3", "f8") or s["kind"] in ("product", "outro")]
    wav = HERE / "_tmp_music_ep4.wav"
    subprocess.run([sys.executable, str(HERE / "music.py"), str(wav), f"{total:.2f}"] + [f"{h:.2f}" for h in hits], check=True)
    for k, (w, h) in {"reel": (1080, 1920), "feed": (1080, 1350)}.items():
        if which in (k, "all"):
            R.render(f"ep4_{k}", w, h, STORY, renderer=Ep4)
            src = HERE / f"davai_ep4_{k}.mp4"
            out = HERE / f"davai_ep4_la_derrota_{k}.mp4"
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(src), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)], check=True)
            src.unlink()
            print(out)
    wav.unlink()


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else "all")
