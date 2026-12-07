#!/usr/bin/env python3
"""Compresseur de temps morts pour la chaîne de montage des chapitres.

Travaille sur une séquence de frames composées (f_0001.png … à `fps` images/s)
et remplace les plages où rien ne change à l'écran par un maintien court.

  analyze <frames_dir> [options]          # tableau transition par transition
  build   <frames_dir> <out_dir> [options]

Options (les valeurs de la spec servent de défaut, la ligne de commande gagne) :
  --spec=PATH        spec JSON de la scène ; lit  {"deadtime": {...}} et layout
  --fps=2            cadence des frames composées
  --speed=1.0        facteur setpts de l'encodage : une frame dure speed/fps s
  --thr=0.0004       part de pixels qui doivent bouger pour dire « ça change »
  --min_run=3.0      durée réelle (s) à partir de laquelle une plage est compressée
  --hold=2.5         maintien réel (s) d'une plage compressée
  --hold_empty=1.2   maintien réel (s) quand l'écran tenu est vide (prompt seul)
  --empty_ink=1.0    seuil d'« écran vide » : % de pixels clairs dans la bande VM
  --final_hold=5.0   maintien réel (s) de la plage finale (état de fin de scène)

Les durées sont en secondes RÉELLES (après `setpts`), pas en secondes de frames :
à speed 0.9 une frame dure 0.45 s et un maintien de 5 s fait 11 frames.

Métrique : frames réduites en 480x270 gris, part de pixels dont l'écart dépasse
PIX_DELTA. Ignore le curseur clignotant (0,019 % mesuré) et attrape le texte.
« Écran vide » se mesure sur la bande VM de la frame composée (layout.prompt_h /
layout.vm_h de la spec) : console nue = 0,33 % de pixels clairs, commande tapée
2,6 %, sortie pleine 5-7 %, fenêtre MMC 99 %.
"""
import sys, os, glob, json, shutil
import numpy as np
from PIL import Image

PIX_DELTA = 24
SMALL = (480, 270)
INK_LEVEL = 110          # luminance au-delà de laquelle un pixel est « du texte »
DEFAULT_BAND = (236, 898)  # prompt_h=236, vm_h=662 dans une frame 1920x1080


def load_small(path):
    with Image.open(path) as im:
        return np.asarray(im.convert("L").resize(SMALL, Image.LANCZOS), dtype=np.int16)


def band_ink(path, band):
    """Part (%) de pixels clairs dans la bande VM : mesure de « l'encre » à l'écran."""
    y0, y1 = band
    with Image.open(path) as im:
        a = np.asarray(im.convert("L"), dtype=np.uint8)
    y0, y1 = max(0, y0), min(a.shape[0], y1)
    if y1 <= y0:
        return 100.0
    return float((a[y0:y1] > INK_LEVEL).mean()) * 100


def transitions(frames):
    """changed[i] = part de pixels qui ont bougé entre frames[i] et frames[i+1]."""
    small = [load_small(f) for f in frames]
    changed, mean = [], []
    for a, b in zip(small, small[1:]):
        d = np.abs(a - b)
        changed.append(float((d > PIX_DELTA).mean()))
        mean.append(float(d.mean()))
    return changed, mean


def static_runs(changed, thr):
    """Plages de transitions consécutives figées : (index de départ, nb de transitions)."""
    out, i, n = [], 0, len(changed)
    while i < n:
        if changed[i] < thr:
            j = i
            while j < n and changed[j] < thr:
                j += 1
            out.append((i, j - i))
            i = j
        else:
            i += 1
    return out


def opts(argv, spec):
    dt = (spec or {}).get("deadtime") or {}
    o: dict = {
        "fps": float(argv.get("fps", 2)),
        "speed": float(argv.get("speed", 1.0)),
        "thr": float(argv.get("thr", 0.0004)),
        "min_run": float(argv.get("min_run", dt.get("min_run_s", 3.0))),
        "hold": float(argv.get("hold", dt.get("hold_s", 2.5))),
        "hold_empty": float(argv.get("hold_empty", dt.get("hold_empty_s", 1.2))),
        "empty_ink": float(argv.get("empty_ink", dt.get("empty_ink_pct", 1.0))),
        "final_hold": float(argv.get("final_hold", dt.get("final_hold_s", 5.0))),
    }
    layout = (spec or {}).get("layout") or {}
    if "prompt_h" in layout and "vm_h" in layout:
        o["band"] = (int(layout["prompt_h"]), int(layout["prompt_h"]) + int(layout["vm_h"]))
    else:
        o["band"] = DEFAULT_BAND
    o["frame_s"] = o["speed"] / o["fps"]        # durée réelle d'une frame
    return o


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    mode, frames_dir = sys.argv[1], sys.argv[2]
    argv = dict(a.lstrip("-").split("=", 1) for a in sys.argv[3:] if "=" in a)
    spec = None
    if "spec" in argv:
        with open(argv["spec"]) as f:
            spec = json.load(f)
    o = opts(argv, spec)
    fps, frame_s = o["fps"], o["frame_s"]

    frames = sorted(glob.glob(os.path.join(frames_dir, "f_*.png")))
    if not frames:
        sys.exit(f"aucune frame dans {frames_dir}")
    changed, mean = transitions(frames)
    rr = static_runs(changed, o["thr"])
    n = len(frames)
    dur_src = n * frame_s

    if mode == "analyze":
        print(f"{n} frames @ {fps} fps, speed {o['speed']} -> {dur_src:.1f} s")
        print(f"seuil {o['thr']*100:.3f} % | min_run {o['min_run']} s | hold {o['hold']} s "
              f"| final {o['final_hold']} s\n")
        print(" idx -> idx+1   bougé%   écart   verdict")
        for i, c in enumerate(changed):
            print(f" {i+1:4d} -> {i+2:4d}  {c*100:7.3f}  {mean[i]:5.2f}   "
                  f"{'figé' if c < o['thr'] else ''}")
        print("\nplages figées :")
        for start, nst in rr:
            dur = nst * frame_s
            print(f"  frames {start+1:4d}..{start+1+nst:4d}  {dur:5.1f} s"
                  f"{'  <-- compressée' if dur >= o['min_run'] else ''}")
        return

    if mode != "build" or len(sys.argv) < 4:
        sys.exit("usage: deadtime.py build <frames_dir> <out_dir> [--k=v]")
    out_dir = sys.argv[3]

    plan, runs_report, i, saved = [], [], 0, 0.0
    hold_f = max(1, round(o["hold"] / frame_s))
    hold_e = max(1, round(o["hold_empty"] / frame_s))
    final_f = max(1, round(o["final_hold"] / frame_s))
    while i < n:
        hit = next((r for r in rr if r[0] == i), None)
        if hit and hit[1] * frame_s >= o["min_run"]:
            start, nst = hit
            last = start + nst
            ink = band_ink(frames[last], o["band"])
            if last == n - 1:
                keep, kind = final_f, "final"
            elif ink < o["empty_ink"]:
                keep, kind = hold_e, "empty"
            else:
                keep, kind = hold_f, "text"
            plan.append((last, keep))            # on tient la DERNIÈRE frame du run :
                                                 # l'état de fin de scène reste identique au livré
            saved += ((nst + 1) - keep) * frame_s
            runs_report.append({
                "frame": last + 1, "run_s": round((nst + 1) * frame_s, 2),
                "ink_pct": round(ink, 2), "kind": kind, "keep_s": round(keep * frame_s, 2),
            })
            i = last + 1 if last < n else n      # la dernière frame du run est identique
            continue
        plan.append((i, 1))
        i += 1

    os.makedirs(out_dir, exist_ok=True)
    for old in glob.glob(os.path.join(out_dir, "f_*.png")):
        os.remove(old)
    k = 0
    for src, reps in plan:
        for _ in range(max(1, reps)):
            k += 1
            shutil.copyfile(frames[src], os.path.join(out_dir, f"f_{k:04d}.png"))

    print(json.dumps({
        "frames_dir": frames_dir, "out_dir": out_dir,
        "opts": {key: o[key] for key in ("fps", "speed", "thr", "min_run", "hold",
                                         "hold_empty", "empty_ink", "final_hold")},
        "band": list(o["band"]),
        "source_frames": n, "out_frames": k,
        "source_s": round(dur_src, 2), "out_s": round(k * frame_s, 2),
        "saved_s": round(saved, 2), "kept_pct": round(100 * k / n, 1),
        "runs": runs_report,
        "plan": plan,
    }, indent=1))
    print(f"\n{n} -> {k} frames : {dur_src:.1f} s -> {k*frame_s:.1f} s "
          f"(-{saved:.1f} s, {100*saved/dur_src:.0f} %)")


if __name__ == "__main__":
    main()
