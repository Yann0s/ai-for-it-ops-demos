"""Scene 1 de Video-8 : les preuves manuelles, en plein cadre.

Sources (deja en 1920x1080) : episode-8-1-rushes.mp4 (certificat + urlfetch),
seq4-console-ca-complet.mp4 (console de l'autorite), seq5-adsi-editor.mp4
(conteneurs de l'annuaire). Les deux sequences console sont accelerees 2x :
ce sont des manipulations d'interface, pas des raisonnements.

Sortie : Video-8/e8-scene1-preuves-manuelles.mp4
"""
import os
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageFont

RUSH = "/home/hermes/ai-for-it-ops-docs/production/episode-08/rushes"
OUT_DIR = "/home/hermes/ai-for-it-ops-demos/production/renders/Video-8"
TMP = tempfile.mkdtemp(prefix="scene1-")
POLICE = "/home/hermes/lip-reader-fr/.venv/lib/python3.14/site-packages/matplotlib/mpl-data/fonts/ttf/DejaVuSans.ttf"
FFMPEG = "/home/hermes/.hermes/tools/ffmpeg-9.0.1-linux-x64/bin/ffmpeg"
FFPROBE = "/home/hermes/.hermes/tools/ffmpeg-9.0.1-linux-x64/bin/ffprobe"

W, H = 1920, 1080
BG = (16, 18, 22)
FG = (235, 238, 242)
MUTED = (150, 158, 170)
ACCENT = (255, 138, 0)


def carte(titre, sous_titre, chemin):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    y0 = H // 2 - 130
    d.rectangle([0, y0 + 26, 220, y0 + 46], fill=ACCENT)
    d.text((260, y0), titre, font=ImageFont.truetype(POLICE, 76), fill=FG)
    y = H // 2 + 10
    for ligne in sous_titre.split("\n"):
        d.text((260, y), ligne, font=ImageFont.truetype(POLICE, 38), fill=MUTED)
        y += 52
    img.save(chemin)


def carte_video(titre, sous_titre, duree, sortie):
    png = os.path.join(TMP, os.path.basename(sortie) + ".png")
    carte(titre, sous_titre, png)
    subprocess.run([FFMPEG, "-y", "-loop", "1", "-t", str(duree), "-i", png,
                    "-vf", f"fade=t=in:st=0:d=0.5,fade=t=out:st={duree - 0.5}:d=0.5,format=yuv420p",
                    "-r", "25", "-c:v", "libx264", "-preset", "medium", "-crf", "20", sortie],
                   check=True, capture_output=True)


def normaliser(source, sortie, vitesse=1.0):
    """Rend la sequence compatible concat (25 i/s, yuv420p), avec acceleration optionnelle."""
    vf = ["fps=25", "format=yuv420p"]
    if vitesse != 1.0:
        vf.append(f"setpts=PTS/{vitesse}")
    subprocess.run([FFMPEG, "-y", "-i", source, "-vf", ",".join(vf),
                    "-r", "25", "-c:v", "libx264", "-preset", "medium", "-crf", "20", sortie],
                   check=True, capture_output=True)


pieces = []


def ajoute(p):
    pieces.append(p)


carte_video("Scène 1", "Les preuves, à la main\nMême parcours que l'agent fera ensuite — sans agent", 5,
            f"{TMP}/p00.mp4"); ajoute(f"{TMP}/p00.mp4")

carte_video("1 · Le certificat", "Général, chemin de certification, extensions, urlfetch", 4,
            f"{TMP}/p10.mp4"); ajoute(f"{TMP}/p10.mp4")
normaliser(f"{RUSH}/episode-8-1-rushes.mp4", f"{TMP}/p11.mp4"); ajoute(f"{TMP}/p11.mp4")

carte_video("2 · La console de l'autorité", "certsrv sur SRV-DC, connectée à pki.aiitops.local\nModèles, demandes en attente, certificats délivrés", 4,
            f"{TMP}/p20.mp4"); ajoute(f"{TMP}/p20.mp4")
normaliser(f"{RUSH}/seq4-console-ca-complet.mp4", f"{TMP}/p21.mp4", vitesse=2.0); ajoute(f"{TMP}/p21.mp4")

carte_video("3 · L'annuaire", "Public Key Services, partition Configuration\nAIA, CDP, autorités, NTAuthCertificates", 4,
            f"{TMP}/p30.mp4"); ajoute(f"{TMP}/p30.mp4")
normaliser(f"{RUSH}/seq5-adsi-editor.mp4", f"{TMP}/p31.mp4", vitesse=2.0); ajoute(f"{TMP}/p31.mp4")

carte_video("Les trois agents, mêmes preuves", "Claude Code · Mistral Vibe · Antigravity\navec windows-mcp sur le lab", 5,
            f"{TMP}/p99.mp4"); ajoute(f"{TMP}/p99.mp4")

liste = os.path.join(TMP, "liste.txt")
with open(liste, "w") as f:
    for p in pieces:
        f.write(f"file '{p}'\n")

sortie = os.path.join(OUT_DIR, "e8-scene1-preuves-manuelles.mp4")
subprocess.run([FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", liste, "-c", "copy",
                "-movflags", "+faststart", sortie], check=True, capture_output=True)

d = subprocess.run([FFPROBE, "-v", "error", "-show_entries",
                    "format=duration", "-of", "csv=p=0", sortie],
                   capture_output=True, text=True).stdout.strip()
print(f"ecrit: {sortie} ({d} s, {os.path.getsize(sortie) / 1e6:.1f} Mo)")