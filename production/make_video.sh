#!/usr/bin/env bash
# Compose une video 16:9 (1920x1080, format YouTube standard) depuis un dossier de frames VNC + une spec JSON.
#   ./make_video.sh <spec.json> <frames_dir> <out.mp4> [speed]
# speed : facteur de compression temporelle (0.42 = ~100 s -> ~42 s)
set -euo pipefail
SPEC="${1:?spec.json}"
FRAMES="${2:?frames_dir}"
OUT="${3:?output.mp4}"
SPEED="${4:-0.42}"
COMPOSE_DIR="$(dirname "$OUT")/compose_$(basename "${OUT%.mp4}")"
PY="${PY:-$HOME/.hermes/cache/scratch/vmrec-venv/bin/python}"

mkdir -p "$COMPOSE_DIR"
"$PY" "$(dirname "$0")/compose_wide.py" "$SPEC" "$FRAMES" "$COMPOSE_DIR"

# Temps morts : si la spec porte un bloc "deadtime", compresser les plages figées
# avant l'encodage. Sans ce bloc, comportement inchangé (rendus déjà livrés rejouables).
ENCODE_DIR="$COMPOSE_DIR"
if jq -e 'has("deadtime")' "$SPEC" >/dev/null 2>&1; then
  ENCODE_DIR="${COMPOSE_DIR}_dead"
  "$PY" "$(dirname "$0")/deadtime.py" build "$COMPOSE_DIR" "$ENCODE_DIR" \
    --spec="$SPEC" --fps=2 --speed="$SPEED"
fi

ffmpeg -y -framerate 2 -i "$ENCODE_DIR/f_%04d.png" \
  -vf "setpts=${SPEED}*PTS,fps=30" \
  -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p -movflags +faststart \
  "$OUT"

echo "OK -> $OUT"
ffprobe -v error -show_entries format=duration,size \
  -show_entries stream=width,height -of default=noprint_wrappers=1 "$OUT"
