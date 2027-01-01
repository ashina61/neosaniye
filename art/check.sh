#!/usr/bin/env bash
set -euo pipefail
actual=$(ffprobe -v error -select_streams v:0 -count_frames \
  -show_entries stream=width,height,nb_read_frames -of csv=p=0 "$1")
if [[ "$actual" != "1080,1920,$2" ]]; then
  echo "Beklenen 1080,1920,$2; alınan $actual" >&2
  exit 1
fi
ffmpeg -v error -xerror -i "$1" -f null -
