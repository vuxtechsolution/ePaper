#!/usr/bin/env bash
# Grab one frame from the bench camera pointed at the e-paper panel.
# Usage: tools/camera_capture.sh out.jpg [device]
# Skips the first frames so auto-exposure can settle.
set -euo pipefail
out=${1:?usage: $0 out.jpg [device]}
dev=${2:-/dev/video4}
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
gst-launch-1.0 -q v4l2src device="$dev" num-buffers=20 ! image/jpeg ! multifilesink location="$tmp/f%02d.jpg"
cp "$tmp/f19.jpg" "$out"
echo "saved $out"
