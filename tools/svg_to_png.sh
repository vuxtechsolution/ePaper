#!/usr/bin/env bash
# Export every SVG in a folder to PNG (for Substack/LinkedIn, which don't take SVG).
# Uses headless Firefox, so no extra packages are needed.
# Usage: tools/svg_to_png.sh docs/hardware/images
set -euo pipefail
dir="${1:?usage: $0 <folder-with-svgs>}"
profile="$(mktemp -d)"
trap 'rm -rf "$profile"' EXIT
for svg in "$dir"/*.svg; do
  w=$(grep -o 'width="[0-9]*"' "$svg" | head -1 | tr -dc 0-9)
  h=$(grep -o 'height="[0-9]*"' "$svg" | head -1 | tr -dc 0-9)
  png="${svg%.svg}.png"
  firefox --headless --profile "$profile" --window-size="$w,$h" \
    --screenshot "$(realpath "$png")" "file://$(realpath "$svg")" >/dev/null 2>&1
  echo "wrote $png"
done
