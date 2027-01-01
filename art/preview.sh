#!/usr/bin/env bash
set -euo pipefail
src=$(realpath "${1:?sahne klasörü}")
out=${2:?çıktı klasörü}
mkdir -p "$out"
out=$(realpath "$out")
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export XDG_CONFIG_HOME="$tmp" XDG_CACHE_HOME="$tmp"
inkscape "$src/plate.svg" -o "$tmp/plate.png"
blender -b --factory-startup -t 4 --python-exit-code 1 -P "$src/model.py" \
  --python-expr "import bpy,sys; bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1])" \
  -o "$tmp/####" -F PNG -a -- "$tmp/model.blend"
ffmpeg -v error -y -loop 1 -framerate 24 -i "$tmp/plate.png" -framerate 24 -start_number 1 -i "$tmp/%04d.png" \
  -filter_complex '[1:v]scale=1080:1080[fg];[0:v][fg]overlay=0:420:eof_action=endall' \
  -c:v libx264 -threads 4 -pix_fmt yuv420p -movflags +faststart "$tmp/preview.mp4"
bash "$(dirname "$0")/check.sh" "$tmp/preview.mp4" "$(find "$tmp" -name '[0-9]*.png' | wc -l)"
mv "$tmp/model.blend" "$tmp/preview.mp4" "$tmp/plate.png" "$out/"
