#!/usr/bin/env python3
"""Planche de contacts d'une prise : 6 frames reparties, etiquetees, en 3x2."""
import glob
import sys

from PIL import Image, ImageDraw, ImageFont

DOSSIER = sys.argv[1] if len(sys.argv) > 1 else "/tmp/cli02frames"
SORTIE = sys.argv[2] if len(sys.argv) > 2 else "/tmp/planche.png"
FRAC = [0.10, 0.25, 0.40, 0.55, 0.70, 0.90]
TUILE_W, TUILE_H = 640, 360
POLICE = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

frames = sorted(glob.glob(f"{DOSSIER}/f*.png"))
n = len(frames)
print("frames :", n)

cols, rows = 3, 2
planche = Image.new("RGB", (cols * TUILE_W, rows * TUILE_H), (13, 17, 23))
d = ImageDraw.Draw(planche)
font = ImageFont.truetype(POLICE, 22)
for i, frac in enumerate(FRAC):
    idx = min(n - 1, int(frac * n))
    img = Image.open(frames[idx]).convert("RGB").resize((TUILE_W, TUILE_H), Image.LANCZOS)
    x, y = (i % cols) * TUILE_W, (i // cols) * TUILE_H
    planche.paste(img, (x, y))
    cartouche = f"{frames[idx].split('/')[-1]}  ({int(frac*100)} %)"
    d.rectangle([x, y, x + 250, y + 28], fill=(13, 17, 23))
    d.text((x + 8, y + 4), cartouche, font=font, fill=(230, 237, 243))
planche.save(SORTIE)
print("planche :", SORTIE, planche.size)
