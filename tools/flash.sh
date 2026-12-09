#!/usr/bin/env bash
# Flash the built firmware from the host (USB doesn't pass into Docker reliably).
# Needs uv (https://docs.astral.sh/uv/): runs esptool without installing it.
#
#   tools/flash.sh [port]          # default /dev/ttyACM0
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
port=${1:-/dev/ttyACM0}
cd "$root/src/build"
uvx --quiet esptool --chip esp32c3 --port "$port" -b 921600 \
  --before default-reset --after hard-reset write-flash @flash_args
