"""Saga DAVAI · capítulos 5 a 10, montados con las ilustraciones de los capítulos 1 y 2
(bocadillos reescritos) y carteles negros. Cada capítulo sale con música.

Usage: python3 render_saga.py CAP [reel|feed|all|preview]     (CAP = 5..10)
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

import render as R
import render_cap2 as C2
import render_cap2_ig as IG
import render_cap3_teaser as T
import render_ep3 as E3
from render import font, FONT_BLACK

HERE = Path(__file__).parent
C1, C2IMG, B1, LR, ONE = E3.C1, E3.C2IMG, E3.B1, E3.LR, E3.ONE

# panel name -> (image, box, camera path). Bubble order is left -> right:
#   C1p1 niño, lobo | C1p2 lobo, niño | C1p3 lobo, niño | C1p4 lobo, niño | C1p5 niño, lobo | C1p6 niño, lobo | C1p7 niño, lobo
#   C2p1 niño | C2p2 lobo | C2p3 lobo, niño | C2p4 (sin bocadillos, recuadro) | C2p5 lobo, niño | C2p6..p8 niño, lobo
ART = {
    "C1p1": (C1, B1["p1"], LR(0.22, 0.25, 0.3, 0.78)),
    "C1p2": (C1, B1["p2"], LR(0.3, 0.3, 0.22, 0.78)),
    "C1p3": (C1, B1["p3"], LR(0.3, 0.3, 0.38, 0.85)),
    "C1p4": (C1, B1["p4"], LR(0.2, 0.6, 0.25, 0.85)),
    "C1p5": (C1, B1["p5"], LR(0.2, 0.3, 0.2, 0.7)),
    "C1p6": (C1, B1["p6"], LR(0.15, 0.15, 0.3, 0.8)),
    "C1p7": (C1, B1["p7"], LR(0.25, 0.3, 0.3, 0.62)),
    "C2p1": (C2IMG, C2.PANELS["p1"], ONE(0.55, 0.22)),
    "C2p2": (C2IMG, C2.PANELS["p2"], ONE(0.55, 0.22)),
    "C2p3": (C2IMG, C2.PANELS["p3"], LR(0.25, 0.25, 0.25, 0.82)),
    "C2p4": (C2IMG, C2.PANELS["p4"], [(0, 1.55, 0.62, 0.45), (0.5, 1.4, 0.6, 0.45), (1, 1.15, 0.5, 0.45)]),
    "C2p5": (C2IMG, C2.PANELS["p5"], LR(0.25, 0.42, 0.25, 0.8)),
    "C2p6": (C2IMG, C2.PANELS["p6"], LR(0.2, 0.2, 0.2, 0.68)),
    "C2p7": (C2IMG, C2.PANELS["p7"], LR(0.2, 0.22, 0.4, 0.74)),
    "C2p8": (C2IMG, C2.PANELS["p8"], LR(0.3, 0.3, 0.28, 0.72)),
}

# Each chapter: intro (3 strings), product line, outro, and beats:
#   ("cold", caption box text, [cap1, cap2])       opening on the punch (C2p4)
#   ("p", art, [bubble texts], [cap1, cap2], opts)  panel
#   ("card", [lines], red_indexes, opts)            black card
#   opts: hit=True puts a music impact there, shake=[...]
CHAPTERS = {
    5: dict(
        title="La revancha", value="RESPETO",
        intro=("C A P Í T U L O   5", "LA", "REVANCHA"),
        product="DE LA REVANCHA", outro="CAPÍTULO 6 · EL NUEVO COMPAÑERO",
        beats=[
            ("cold", "Revancha. Mismo rival. Otro guerrero.", ["CAPÍTULO 5", "LA REVANCHA"]),
            ("card", ["LEO", "OTRA VEZ"], [1], {}),
            ("p", "C2p3", ["Hoy no buscas venganza. Buscas tu mejor versión.", "Lo tengo claro."], ["NO ES VENGANZA.", "ES SUPERACIÓN."], {}),
            ("card", ["ESTA VEZ", "VE VENIR", "CADA GOLPE"], [2], {}),
            ("p", "C1p3", ["¡Ahora! ¡Lo que entrenamos!", "¡DAVAI!"], ["¡AHORA!", "¡DAVAI!"], {"shake": [0.55, 0.8]}),
            ("card", ["GANA", "POR PUNTOS"], [1], {"hit": True}),
            ("p", "C2p7", ["Gracias, Davai. Y a Leo.", "Respeto, guerrero: el rival te hace mejor."], ["RESPETO", "AL RIVAL"], {"shake": [0.7]}),
            ("card", ["RESPETO ES", "DAR LAS GRACIAS", "AL QUE TE HIZO", "MEJOR"], [0], {}),
        ]),
    6: dict(
        title="El nuevo compañero", value="FAMILIA",
        intro=("C A P Í T U L O   6", "EL NUEVO", "COMPAÑERO"),
        product="DE LA FAMILIA", outro="CAPÍTULO 7 · LA LESIÓN",
        beats=[
            ("cold", "Un lunes cualquiera, alguien nuevo llega al gimnasio.", ["CAPÍTULO 6", "EL NUEVO COMPAÑERO"]),
            ("card", ["¿LEO", "EN NUESTRO", "GIMNASIO?"], [0], {"hit": True}),
            ("p", "C1p1", ["¿Leo quiere entrenar con nosotros?", "En DAVAI todos somos familia."], ["EL RIVAL", "LLAMA A LA PUERTA"], {}),
            ("p", "C1p6", ["Bienvenido, Leo. Te enseño la guardia.", "Así se hace equipo, guerrero."], ["DE RIVALES", "A COMPAÑEROS"], {}),
            ("p", "C2p5", ["Juntos sois más fuertes.", "¡Leo me enseña a esquivar!"], ["UNO ENSEÑA,", "EL OTRO APRENDE"], {}),
            ("card", ["SOLO", "VAS RÁPIDO.", "JUNTOS,", "LLEGAS LEJOS."], [3], {}),
            ("p", "C2p8", ["¿Ahora somos tres, Davai?", "Una familia. Siempre juntos."], ["LA FAMILIA", "CRECE"], {"hit": True}),
        ]),
    7: dict(
        title="La lesión", value="PACIENCIA",
        intro=("C A P Í T U L O   7", "LA", "LESIÓN"),
        product="DE LOS QUE VUELVEN", outro="CAPÍTULO 8 · EL CAMPEONATO",
        beats=[
            ("cold", "Un mal golpe. Un dolor en la muñeca.", ["CAPÍTULO 7", "LA LESIÓN"]),
            ("card", ["CRAC."], [0], {"hit": True}),
            ("p", "C2p1", ["¿Y si no puedo volver a entrenar?"], ["MIEDO", "A PARAR"], {}),
            ("p", "C2p2", ["Un guerrero también sabe esperar. Descansa y cúrate."], ["SABER", "ESPERAR"], {}),
            ("p", "C1p5", ["¿Y mientras qué hago?", "Cuida tu cuerpo, entrena tu mente y estudia el combate."], ["ENTRENAR", "LA MENTE"], {}),
            ("card", ["SEMANA 1", "SEMANA 2", "SEMANA 3"], [2], {}),
            ("p", "C2p6", ["¡Ya no me duele!", "Paso a paso, guerrero."], ["VOLVER", "PASO A PASO"], {"hit": True}),
            ("card", ["LA PACIENCIA", "TAMBIÉN", "SE ENTRENA"], [0], {}),
        ]),
    8: dict(
        title="El campeonato", value="MENTE",
        intro=("C A P Í T U L O   8", "EL", "CAMPEONATO"),
        product="DEL CAMPEÓN", outro="CAPÍTULO 9 · EL MAESTRO",
        beats=[
            ("cold", "Campeonato regional. Ocho rivales. Un trofeo.", ["CAPÍTULO 8", "EL CAMPEONATO"]),
            ("card", ["CAMPEONATO", "REGIONAL"], [1], {}),
            ("p", "C2p3", ["La presión es un privilegio.", "¡Pues a disfrutar!"], ["LA PRESIÓN", "ES UN PRIVILEGIO"], {}),
            ("card", ["CUARTOS: GANA", "SEMIFINAL: GANA", "FINAL…"], [2], {}),
            ("p", "C1p4", ["Mente fría, corazón caliente.", "Respiro… y confío."], ["MENTE FRÍA,", "CORAZÓN CALIENTE"], {}),
            ("p", "C1p3", ["¡Último asalto! ¡Ahora!", "¡DAVAI!"], ["ÚLTIMO", "ASALTO"], {"shake": [0.55, 0.8]}),
            ("card", ["¡CAMPEÓN!"], [0], {"hit": True}),
            ("p", "C2p7", ["El trofeo es de los dos, Davai.", "El trofeo es tuyo. El camino, de los dos."], ["CAMPEÓN", "REGIONAL"], {"shake": [0.7]}),
        ]),
    9: dict(
        title="El maestro", value="HUMILDAD",
        intro=("C A P Í T U L O   9", "EL", "MAESTRO"),
        product="DEL MAESTRO", outro="CAPÍTULO 10 · EL FINAL",
        beats=[
            ("cold", "Un niño nuevo mira el saco desde la puerta, con miedo.", ["CAPÍTULO 9", "EL MAESTRO"]),
            ("card", ["UN NIÑO NUEVO", "TIENE MIEDO"], [1], {}),
            ("p", "C2p1", ["Se parece a mí el primer día…"], ["COMO YO", "EL PRIMER DÍA"], {}),
            ("p", "C2p2", ["Ahora te toca a ti enseñar, guerrero."], ["TE TOCA", "ENSEÑAR"], {"hit": True}),
            ("p", "C1p2", ["Enséñale lo que yo te enseñé.", "¡La disciplina primero! Como tú."], ["LO QUE APRENDES", "SE COMPARTE"], {}),
            ("card", ["EL CAMPEÓN", "NO ES EL QUE", "MÁS GANA.", "ES EL QUE", "MÁS ENSEÑA."], [3, 4], {}),
            ("p", "C1p6", ["Tranquilo, pequeño. Yo también tenía miedo.", "Ya eres un maestro, guerrero."], ["UN GUERRERO", "QUE ENSEÑA"], {}),
            ("p", "C2p8", ["¿Así empezaste tú conmigo?", "Así empieza todo. Siempre juntos."], ["ASÍ EMPIEZA", "TODO"], {"hit": True}),
        ]),
    10: dict(
        title="Un estilo de vida", value="HONOR · VALOR · RESPETO",
        intro=("C A P Í T U L O   10", "UN ESTILO", "DE VIDA"),
        product="DE UN ESTILO DE VIDA", outro=("FIN DE LA PRIMERA TEMPORADA", "UN ESTILO DE VIDA", "COMENTA \"LOBO\" SI QUIERES MÁS"),
        beats=[
            ("cold", "Último capítulo. El primer día de todo lo demás.", ["CAPÍTULO 10", "EL FINAL"]),
            ("card", ["DISCIPLINA.", "VALOR.", "HONOR."], [1], {}),
            ("card", ["RESPETO.", "FAMILIA.", "PACIENCIA."], [0], {}),
            ("p", "C1p1", ["Al final, ¿qué es Davai?", "Más que pelear: una forma de vida."], ["¿QUÉ ES", "DAVAI?"], {"hit": True}),
            ("p", "C1p6", ["Gracias por todo, Davai.", "Gracias a ti, guerrero. Ahora guías tú."], ["GRACIAS,", "DAVAI"], {}),
            ("p", "C2p7", ["Honor, valor y respeto.", "Para siempre, guerrero."], ["HONOR · VALOR", "· RESPETO"], {"shake": [0.7]}),
            ("p", "C1p7", ["¿Siempre estarás conmigo, Davai?", "Siempre, guerrero."], ["PEQUEÑOS GUERREROS,", "GRANDES HISTORIAS"], {}),
            ("card", ["FIN"], [0], {"hit": True}),
        ]),
}

CARD_W = 940


def card_size(lines, size):
    d = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    while size > 50 and max(d.textlength(l, font=font(FONT_BLACK, size)) for l in lines) > CARD_W:
        size -= 4
    return size


def build(n):
    ch = CHAPTERS[n]
    story = []
    for i, b in enumerate(ch["beats"]):
        key = f"s{n}_{i}"
        if b[0] == "cold":
            img, box, path = ART["C2p4"]
            E3.PANELS[key] = (img, box, [], (176, 18, 322, 116, b[1]))
            E3.build_panel(key)
            story += [dict(kind="panel", src=key, dur=2.6, cap=b[2], path=path, shake=[0.12, 0.55], noenter=True, hit=True),
                      dict(kind="intro", dur=2.6)]
        elif b[0] == "p":
            _, art, texts, cap, opts = b
            img, box, path = ART[art]
            E3.PANELS[key] = (img, box, texts, None)
            E3.build_panel(key)
            dur = 4.0 + 0.012 * sum(len(t) for t in texts)
            story.append(dict(kind="panel", src=key, dur=round(min(dur, 5.6), 1), cap=cap, path=path, **opts))
        else:
            _, lines, red, opts = b
            size = card_size(lines, 150 if len(lines) == 1 else 110 if len(lines) == 2 else 96 if len(lines) == 3 else 84)
            story.append(dict(kind="card", dur=round(1.6 + 0.45 * len(lines), 1), lines=lines, red=red, size=size, **opts))
    story += [dict(kind="product", dur=5.4, hit=True), dict(kind="outro", dur=3.4, hit=True)]

    class Chapter(E3.Ep3):
        INTRO = ch["intro"]
        OUTRO = ch["outro"] if isinstance(ch["outro"], tuple) else (ch["outro"] + " · MUY PRONTO" if n < 10 else ch["outro"],
                                                                    "UN ESTILO DE VIDA", "COMENTA \"LOBO\" Y TE AVISO")
        PRODUCT_TXT = ("LA SUDADERA", ch["product"], "COLECCIÓN DAVAI 2026")
        frame_card = T.Teaser.frame_card

    return story, Chapter


def run(n, which="all"):
    story, Chapter = build(n)
    if which == "preview":
        out = Path(f"/tmp/claude-0/saga/{n}")
        out.mkdir(parents=True, exist_ok=True)
        ims = [R.CROPS[s["src"]] for s in story if s["kind"] == "panel" and not s.get("noenter")]
        ims = [im.resize((700, int(700 * im.height / im.width))) for im in ims]
        sheet = Image.new("RGB", (700, sum(im.height for im in ims)))
        y = 0
        for im in ims:
            sheet.paste(im, (0, y))
            y += im.height
        sheet.save(out / "sheet.jpg", quality=80)
        print(out / "sheet.jpg", sum(s["dur"] for s in story))
        return
    marks, total = IG.bounds(story)
    hits = [t0 + (s["dur"] if s.get("noenter") else 0) for s, t0 in marks if s.get("hit")]
    wav = HERE / f"_tmp_music_saga{n}.wav"
    subprocess.run([sys.executable, str(HERE / "music.py"), str(wav), f"{total:.2f}"] + [f"{h:.2f}" for h in hits], check=True)
    slug = CHAPTERS[n]["title"].lower().replace(" ", "_").replace("ó", "o").replace("ñ", "n")
    for k, (w, h) in {"reel": (1080, 1920), "feed": (1080, 1350)}.items():
        if which in (k, "all"):
            R.render(f"saga{n}_{k}", w, h, story, renderer=Chapter)
            src = HERE / f"davai_saga{n}_{k}.mp4"
            out = HERE / f"davai_cap{n}_{slug}_{k}.mp4"
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(src), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)], check=True)
            src.unlink()
            print(out)
    wav.unlink()


if __name__ == "__main__":
    caps = range(5, 11) if sys.argv[1] == "all" else [int(c) for c in sys.argv[1].split(",")]
    for c in caps:
        run(c, sys.argv[2] if len(sys.argv) > 2 else "all")
