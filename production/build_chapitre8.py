"""Chapitre Video-8 : carton de titre + les 7 scènes, séparées par des cartons de transition.

Chaque scène est normalisée (25 i/s, yuv420p, H.264 crf 20) avant concaténation,
parce qu'elles viennent de deux chaînes de montage différentes.

Sortie : production/renders/Video-8/e8-chapitre-complet.mp4
Les minutages imprimés servent de base à la voix off du README.
"""
import os
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageFont

BASE = "/home/hermes/ai-for-it-ops-demos/production/renders/Video-8"
TMP = tempfile.mkdtemp(prefix="chap8-")
POLICE = "/home/hermes/lip-reader-fr/.venv/lib/python3.14/site-packages/matplotlib/mpl-data/fonts/ttf/DejaVuSans.ttf"
FFMPEG = "/home/hermes/.hermes/tools/ffmpeg-9.0.1-linux-x64/bin/ffmpeg"
FFPROBE = "/home/hermes/.hermes/tools/ffmpeg-9.0.1-linux-x64/bin/ffprobe"

W, H = 1920, 1080
BG = (16, 18, 22)
FG = (235, 238, 242)
MUTED = (150, 158, 170)
ACCENT = (255, 138, 0)

# (fichier, titre du carton de transition, sous-titre)
SCENES = [
    ("e8-scene1-preuves-manuelles.mp4", "1 · Les preuves, à la main",
     "Certificat, chaîne, urlfetch · console de l'autorité · conteneurs de l'annuaire"),
    ("e8-scene2-claude-code.mp4", "2 · Claude Code",
     "Trois agents, la même consigne — et le premier appel qui échoue"),
    ("e8-scene3-vibe.mp4", "3 · Mistral Vibe",
     "Même demande, autre modèle : la liste des délivrés passe"),
    ("e8-scene4-antigravity.mp4", "4 · Antigravity",
     "Le double saut NTLM nommé par l'agent lui-même"),
    ("e8-scene5-claude-credssp.mp4", "5 · Le même appel, en CredSSP",
     "La délégation d'identité débloque la lecture des modèles"),
    ("e8-scene6-agy-v4.mp4", "6 · Fabriquer les modèles V4",
     "Quatre AiItOps_* créés, publiés, vérifiés"),
    ("e8-scene7-vibe-hardening.mp4", "7 · Durcir",
     "Onze modèles V1/V2 dépubliés, cinq V4 conservés"),
]


def carte(titre, sous_titre, chemin, taille_titre=76):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    y0 = H // 2 - 130
    d.rectangle([0, y0 + 26, 220, y0 + 46], fill=ACCENT)
    d.text((260, y0), titre, font=ImageFont.truetype(POLICE, taille_titre), fill=FG)
    y = H // 2 + 10
    for ligne in sous_titre.split("\n"):
        d.text((260, y), ligne, font=ImageFont.truetype(POLICE, 38), fill=MUTED)
        y += 52
    img.save(chemin)


def carte_video(titre, sous_titre, duree, sortie, taille=76):
    png = os.path.join(TMP, os.path.basename(sortie) + ".png")
    carte(titre, sous_titre, png, taille)
    subprocess.run([FFMPEG, "-y", "-loop", "1", "-t", str(duree), "-i", png,
                    "-vf", f"fade=t=in:st=0:d=0.4,fade=t=out:st={duree - 0.4}:d=0.4,format=yuv420p",
                    "-r", "25", "-c:v", "libx264", "-preset", "medium", "-crf", "20", sortie],
                   check=True, capture_output=True)


def normaliser(source, sortie):
    subprocess.run([FFMPEG, "-y", "-i", source, "-vf", "fps=25,format=yuv420p",
                    "-r", "25", "-c:v", "libx264", "-preset", "medium", "-crf", "20", sortie],
                   check=True, capture_output=True)


def duree(p):
    return float(subprocess.run([FFPROBE, "-v", "error", "-show_entries", "format=duration",
                                 "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip())


pieces = []

carte_video("Épisode 8", "La PKI, à la main puis par l'agent\nAutorité à deux niveaux · windows-mcp · trois agents", 6,
            f"{TMP}/p00.mp4", taille=84)
pieces.append(f"{TMP}/p00.mp4")

plan = [("titre", "Episode 8 — carton de titre", 6.0)]
for i, (fichier, titre, sous) in enumerate(SCENES, start=1):
    src = os.path.join(BASE, fichier)
    if not os.path.exists(src):
        raise SystemExit(f"manque : {src}")
    norm = f"{TMP}/sc{i}.mp4"
    normaliser(src, norm)
    pieces.append(norm)
    plan.append((f"scene {i}", os.path.basename(fichier), duree(norm)))
    if i < len(SCENES):
        c = f"{TMP}/tr{i}.mp4"
        carte_video(titre, sous, 3, c)
        pieces.append(c)
        plan.append((f"carton {i}", titre, 3.0))

carte_video("Fin de l'épisode 8", "7 scènes · un MCP · aucun clic dans une console\nLa PKI est décrite, fabriquée, durcie par les agents", 6,
            f"{TMP}/p99.mp4", taille=72)
pieces.append(f"{TMP}/p99.mp4")

liste = os.path.join(TMP, "liste.txt")
with open(liste, "w") as f:
    for p in pieces:
        f.write(f"file '{p}'\n")

sortie = os.path.join(BASE, "e8-chapitre-complet.mp4")
subprocess.run([FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", liste, "-c", "copy",
                "-movflags", "+faststart", sortie], check=True, capture_output=True)

# minutage cumulé
def tc(s):
    return f"{int(s // 60)}:{int(s % 60):02d}"

t = 0.0
print("\nminutage du chapitre :")
for nom, detail, d in plan:
    print(f"  {tc(t):>6}  {nom:<12} {d:6.1f} s   {detail}")
    t += d
print(f"  {tc(t):>6}  fin          {duree(sortie):6.1f} s   ({duree(sortie) / 60:.1f} min)")
print(f"\necrit: {sortie} ({os.path.getsize(sortie) / 1e6:.1f} Mo)")