#!/usr/bin/env python3
"""Compose une video 16:9 en plein cadre, avec cartons de consigne.

Remplace le modele « trois bandes » (compose_wide.py) qui recadrait la capture
et l'etirait. Ici la capture 1920x1080 est utilisee telle quelle : aucun crop,
aucune deformation. Chaque scene est precedee d'un carton pleine page qui
rappelle la consigne envoyee a l'agent.

Usage :
    python3 compose_full.py <spec.json> <out.mp4>

Spec minimale :
{
  "title": "Video-3 — jonction au domaine",
  "card_duration": 3.2,
  "segments": [
    {"name": "etape1",
     "dir": "/vm-gold/frames-join2",
     "frames": [120, 380],
     "speed": 2,
     "card": {"label": "SCENE 2", "title": "Assistant domaine",
              "prompt": "> joindre cli-02 au domaine aiitops.local"}}
  ]
}

`speed` = nombre de frames source jouees par seconde de video (2 => x2).
"""
import json
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
BG = (13, 17, 23)
FG = (230, 237, 243)
ACC = (88, 166, 255)
MUT = (139, 148, 158)
PANEL = (22, 27, 34)

SANS = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
SANS_R = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
MONO_R = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'


def f(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


def wrap(draw, text, font, max_w):
    words, lines, cur = text.split(), [], ''
    for w in words:
        trial = (cur + ' ' + w).strip()
        if draw.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def make_card(card, out_png, index, total):
    im = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 6], fill=ACC)

    # label de section + compteur de scene
    d.text((120, 150), card.get('label', 'SCENE').upper(), font=f(MONO_R, 30), fill=ACC)
    d.text((W - 220, 150), '%d/%d' % (index, total), font=f(MONO_R, 30), fill=MUT)

    # titre
    d.text((120, 210), card.get('title', ''), font=f(SANS, 84), fill=FG)

    # bloc consigne
    prompt = card.get('prompt', '').strip()
    if prompt:
        pf = f(MONO_R, 40)
        lines = []
        for para in prompt.split('\n'):
            lines.extend(wrap(d, para, pf, W - 320))
        box_h = 56 * len(lines) + 90
        y0 = 400
        d.rounded_rectangle([120, y0, W - 120, y0 + box_h], radius=18,
                            outline=(48, 54, 61), width=2, fill=PANEL)
        d.text((160, y0 + 26), 'CONSIGNE', font=f(MONO_R, 24), fill=MUT)
        yy = y0 + 70
        for ln in lines:
            d.text((160, yy), ln, font=pf, fill=FG)
            yy += 56

    d.text((120, H - 90), 'hermes  ·  AI for IT & OPS', font=f(SANS_R, 28), fill=MUT)
    im.save(out_png)


def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)


def main():
    spec_path, out_mp4 = sys.argv[1], sys.argv[2]
    with open(spec_path) as fh:
        spec = json.load(fh)

    card_dur = float(spec.get('card_duration', 3.2))
    segs = spec['segments']
    tmp = tempfile.mkdtemp(prefix='compose_full_')
    parts = []

    for i, seg in enumerate(segs, 1):
        d = seg['dir']
        a, b = seg['frames']
        speed = float(seg.get('speed', 1))
        count = b - a + 1
        dur = count / speed

        if seg.get('card'):
            png = os.path.join(tmp, 'card_%02d.png' % i)
            make_card(seg['card'], png, i, len(segs))
            mp4 = os.path.join(tmp, 'card_%02d.mp4' % i)
            run(['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-i', png,
                 '-t', str(card_dur), '-r', '25', '-c:v', 'libx264',
                 '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', mp4])
            parts.append(mp4)

        mp4 = os.path.join(tmp, 'seg_%02d.mp4' % i)
        vf = seg.get('vf')  # optionnel, ex. crop 16:9 exact
        cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(speed),
               '-start_number', str(a), '-i', os.path.join(d, 'f_%04d.png'),
               '-t', '%.3f' % dur]
        if vf:
            cmd += ['-vf', vf]
        cmd += ['-r', '25', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20',
                '-pix_fmt', 'yuv420p', mp4]
        run(cmd)
        parts.append(mp4)

    lst = os.path.join(tmp, 'list.txt')
    with open(lst, 'w') as fh:
        for p in parts:
            fh.write("file '%s'\n" % p)
    run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0',
         '-i', lst, '-c', 'copy', '-movflags', '+faststart', out_mp4])

    total = subprocess.run(['ffprobe', '-v', 'error', '-show_entries',
                            'format=duration', '-of', 'csv=p=0', out_mp4],
                           capture_output=True, text=True).stdout.strip()
    print('ecrit: %s  (%ss)' % (out_mp4, total))
    print('temp: %s' % tmp)


if __name__ == '__main__':
    main()
