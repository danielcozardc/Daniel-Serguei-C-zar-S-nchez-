"""Une los 10 capítulos (Reels 9:16) en un solo vídeo: davai_saga_temporada1.mp4."""
import subprocess
from pathlib import Path

HERE = Path(__file__).parent
CAPS = ["davai_reel.mp4", "davai_cap2_ig_reel_musica.mp4", "davai_ep3_primer_combate_reel.mp4", "davai_ep4_la_derrota_reel.mp4",
        "davai_cap5_la_revancha_reel.mp4", "davai_cap6_el_nuevo_companero_reel.mp4", "davai_cap7_la_lesion_reel.mp4",
        "davai_cap8_el_campeonato_reel.mp4", "davai_cap9_el_maestro_reel.mp4", "davai_cap10_un_estilo_de_vida_reel.mp4"]

args, parts = [], []
for i, c in enumerate(CAPS):
    args += ["-i", str(HERE / c)]
    parts.append(f"[{i}:v]scale=1080:1920,setsar=1,fps=30,format=yuv420p[v{i}];"
                 f"[{i}:a]aformat=sample_rates=44100:channel_layouts=stereo[a{i}];")
graph = "".join(parts) + "".join(f"[v{i}][a{i}]" for i in range(len(CAPS))) + f"concat=n={len(CAPS)}:v=1:a=1[v][a]"
out = HERE / "davai_saga_temporada1.mp4"
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *args, "-filter_complex", graph, "-map", "[v]", "-map", "[a]",
                "-c:v", "libx264", "-crf", "23", "-preset", "medium", "-c:a", "aac", "-b:a", "160k",
                "-movflags", "+faststart", str(out)], check=True)
print(out)
