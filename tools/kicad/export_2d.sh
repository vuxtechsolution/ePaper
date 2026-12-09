#!/usr/bin/env bash
# Export 2D documents from the KiCad project into docs/hardware/:
#   epaper-devkit-schematic.pdf     schematic (print/share)
#   epaper-devkit-pcb.pdf           PCB layers, one page per side
#   images/11-kicad-schematic.png   schematic image for posts
#   images/12-pcb-top.png           2D layout, top (copper + silkscreen)
#   images/13-pcb-bottom.png        2D layout, bottom (mirrored, as seen from below)
# Needs KiCad 9 (kicad-cli) and Firefox (headless, for SVG -> PNG).
set -euo pipefail
cd "$(dirname "$0")/../.."
k=hardware/kicad
d=docs/hardware
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

kicad-cli sch export pdf -o "$d/epaper-devkit-schematic.pdf" "$k/epaper-devkit.kicad_sch" >/dev/null
echo "wrote $d/epaper-devkit-schematic.pdf"

kicad-cli pcb export pdf --mode-multipage --layers F.Cu,F.Silkscreen,B.Cu,B.Silkscreen \
  --common-layers Edge.Cuts -o "$tmp/pcbpdf" "$k/epaper-devkit.kicad_pcb" >/dev/null
mv "$tmp"/pcbpdf/*.pdf "$d/epaper-devkit-pcb.pdf"
echo "wrote $d/epaper-devkit-pcb.pdf"

# SVG -> PNG with headless Firefox at a fixed pixel width
shot() { # svg, png, width_px, height_px
  printf '<html><body style="margin:0;background:#fff"><img src="%s" style="width:%spx;height:%spx;display:block"></body></html>' \
    "$1" "$3" "$4" > "$tmp/view.html"
  firefox --headless --profile "$tmp/ff" --window-size="$3,$4" --screenshot "$PWD/$2" "file://$tmp/view.html" >/dev/null 2>&1
  echo "wrote $2"
}
mkdir -p "$tmp/ff"

kicad-cli sch export svg -o "$tmp/sch" "$k/epaper-devkit.kicad_sch" >/dev/null
shot "$tmp/sch/epaper-devkit.svg" "$d/images/11-kicad-schematic.png" 3000 2121

board() { # name, layers, extra
  kicad-cli pcb export svg --mode-single --layers "$2" --exclude-drawing-sheet --page-size-mode 2 \
    --drill-shape-opt 2 ${3:-} -o "$tmp/$1.svg" "$k/epaper-devkit.kicad_pcb" >/dev/null
  # keep the board's aspect ratio (SVG size is in mm)
  read -r w h < <(grep -o 'width="[0-9.]*mm" height="[0-9.]*mm"' "$tmp/$1.svg" | head -1 | tr -dc '0-9. \n' | awk '{print $1, $2}')
  local px=4800
  shot "$tmp/$1.svg" "$d/images/$1.png" "$px" "$(awk -v w="$w" -v h="$h" -v p="$px" 'BEGIN{printf "%d", p*h/w}')"
  # the page also covers the off-board panel footprint: crop to the board + margin
  python3 - "$d/images/$1.png" <<'PY'
import sys
from PIL import Image, ImageChops
p = sys.argv[1]
im = Image.open(p).convert("RGB")
box = ImageChops.difference(im, Image.new("RGB", im.size, (255, 255, 255))).getbbox()
m = 40
im.crop((max(box[0] - m, 0), max(box[1] - m, 0), min(box[2] + m, im.width), min(box[3] + m, im.height))).save(p)
PY
}
board 12-pcb-top "F.Cu,F.Silkscreen,F.Mask,Edge.Cuts"
board 13-pcb-bottom "B.Cu,B.Silkscreen,B.Mask,Edge.Cuts" "--mirror"
