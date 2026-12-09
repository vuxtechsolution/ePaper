#!/usr/bin/env bash
# Render 3D images of the PCBA + e-paper panel with KiCad 9 (kicad-cli pcb render).
# Usage: tools/kicad/render.sh [basic|high]
set -euo pipefail
cd "$(dirname "$0")/../.."
q="${1:-high}"
pcb=hardware/kicad/epaper-devkit.kicad_pcb
out=docs/hardware/images
common=(--background opaque --quality "$q" -w 1920 -h 1200)

render() { # name, extra args...
  local name=$1; shift
  kicad-cli pcb render "${common[@]}" "$@" -o "$out/$name" "$pcb" >/dev/null
  echo "wrote $out/$name"
}

render 07-3d-assembly.png --floor --perspective --rotate "-45,0,30" --zoom 0.5 --pivot "4.2,0,0"
render 08-3d-top.png --floor --side top --zoom 0.52 --pivot "4.4,0,0"
render 09-3d-pcba.png --floor --perspective --rotate "-40,0,-25" --zoom 1.1 --pivot "0,0,0"
render 10-3d-bottom.png --side bottom --zoom 1.0
