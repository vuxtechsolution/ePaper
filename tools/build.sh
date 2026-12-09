#!/usr/bin/env bash
# Build the firmware inside Docker. Nothing is needed on the host but Docker.
#
#   tools/build.sh                 # idf.py build  -> src/build/*.bin
#   tools/build.sh menuconfig      # any idf.py command
#   tools/build.sh fullclean
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
image=epaper-idf:v6.1.1

docker build -q -t "$image" "$root/docker" >/dev/null
mkdir -p "$root/.cache"

tty=()
[ -t 0 ] && [ -t 1 ] && tty=(-it)

docker run --rm "${tty[@]}" \
  -u "$(id -u):$(id -g)" \
  -e HOME=/project/.cache \
  -v "$root:/project" \
  -w /project/src \
  "$image" idf.py "${@:-build}"
