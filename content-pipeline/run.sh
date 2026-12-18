#!/bin/bash
# run.sh — one command: live tour URL -> folder of post-ready Instagram reels.
#
#   ./run.sh <tour-url> [out-root] [--handle @yourhandle]
#   ./run.sh tours.txt  [out-root]           # every URL in the file (one per line, # comments ok)
#
# Output: <out-root>/<slug>/reels/*.mp4  (1080x1920, silent, watermarked)
#         <out-root>/<slug>/captions.md
#         <out-root>/<slug>/qa/*.png      (hook / middle / CTA frames for a quick check)
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
SRC="$1"; OUT="${2:-$HERE/output}"; shift; [ $# -gt 0 ] && shift
EXTRA=("$@")

one() {
  url="$1"
  slug=$(echo "$url" | sed -E 's#https?://##; s#/+$##; s#.*/##; s#[^A-Za-z0-9_-]+#-#g')
  [ -z "$slug" ] && slug=tour
  dir="$OUT/$slug"
  echo "=== $slug  ($url)"
  if [ ! -f "$dir/capture/manifest.json" ]; then
    node "$HERE/scripts/capture_any.js" "$url" "$dir/capture" --max-rooms "${MAX_ROOMS:-8}"
  else
    echo "capture exists, reusing (delete $dir/capture to re-record)"
  fi
  python3 "$HERE/scripts/make_pack.py" "$dir/capture" "$dir" "${EXTRA[@]}"
  mkdir -p "$dir/reels" "$dir/qa"
  for e in "$dir"/edls/*.json; do
    n=$(basename "$e" .json)
    python3 "$HERE/scripts/render_short.py" "$e" "$dir/reels/${slug}_$n.mp4"
    d=$(ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 "$dir/reels/${slug}_$n.mp4")
    for t in 1.2 $(python3 -c "print(round($d/2,2))") $(python3 -c "print(round($d-0.8,2))"); do
      ffmpeg -y -v error -ss "$t" -i "$dir/reels/${slug}_$n.mp4" -frames:v 1 -vf scale=360:-2 "$dir/qa/${n}_$t.png"
    done
  done
  echo "reels ready: $dir/reels"
}

render_dir() {  # render every EDL in $1/edls into $1/reels, with QA frames
  d="$1"; mkdir -p "$d/reels" "$d/qa"
  for e in "$d"/edls/*.json; do
    n=$(basename "$e" .json); python3 "$HERE/scripts/render_short.py" "$e" "$d/reels/$n.mp4"
  done
}

if [ -f "$SRC" ]; then
  urls=$(grep -vE '^\s*(#|$)' "$SRC")
  for u in $urls; do one "$u"; done
  # cross-tour showcase reels (portfolio, A-vs-B, how-it-works) from everything just captured
  caps=(); for u in $urls; do s=$(echo "$u" | sed -E 's#https?://##; s#/+$##; s#.*/##; s#[^A-Za-z0-9_-]+#-#g'); caps+=("$OUT/$s/capture"); done
  python3 "$HERE/scripts/make_showcase.py" "$OUT/_showcase" "${caps[@]}" ${FEATURE:+--feature "$FEATURE"}
  render_dir "$OUT/_showcase"
else
  one "$SRC"
fi
