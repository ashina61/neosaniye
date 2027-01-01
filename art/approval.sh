#!/usr/bin/env bash
set -euo pipefail
files=("$1"/*_1080x1920.mp4)
[[ ${#files[@]} == 1 && -f ${files[0]} ]] || exit 1
hash=$(sha256sum < "${files[0]}" | cut -d' ' -f1)
echo "Video SHA256 $hash"
if [[ "$2" != none ]]; then
  [[ "$2" == youtube && "${3:-}" == "$hash" ]] || {
    echo 'Yalnızca onaylanan sürüm YouTube’a gönderilebilir.' >&2
    exit 1
  }
fi
