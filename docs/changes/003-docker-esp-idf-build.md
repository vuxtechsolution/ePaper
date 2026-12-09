# 003: Docker build with ESP-IDF v6.1.1

```
 host                              Docker: epaper-idf:v6.1.1
 ─────────────────────             ───────────────────────────────
 tools/build.sh  ──── mounts ───►  /project  (the repo)
                                   idf.py build  (in /project/src)
 src/build/*.bin ◄─── output ────  ESP-IDF v6.1.1 + RISC-V toolchain
```

## What changed

| File | What it does |
|------|--------------|
| `docker/Dockerfile` | Build image: `espressif/idf:v6.1.1`, the only place the ESP-IDF version is set |
| `tools/build.sh` | Builds the image (cached after the first time) and runs `idf.py` in a throwaway container |
| `src/` | Minimal ESP-IDF app: logs the firmware version, chip info and an "alive" counter |
| `src/sdkconfig.defaults` | ESP32-C3, 4 MB flash, console on the built-in USB-Serial/JTAG |
| `.gitignore` | Ignores `src/build/`, generated `sdkconfig`, `managed_components/`, `.cache/` |

## Why

- Anyone can build the exact same firmware with only Docker installed: no ESP-IDF setup on the host.
- The container runs as the host user, so build output in `src/build/` belongs to you, not root.
- Caches (ccache, component downloads) go to `.cache/` in the repo, so rebuilds are fast.

## Usage

```
tools/build.sh                 # build -> src/build/epaper.bin
tools/build.sh menuconfig      # any idf.py command works
```

## How it was tested

- First build: 34 s, including building the image layer.
- `epaper.bin` is 0x23920 bytes (146 KB), 86% of the 1 MB app partition free.
- Files in `src/build/` are owned by the host user.

## Notes

- `espressif/idf:v6.1.1` is 13.1 GB because it ships toolchains for every Espressif chip. A slimmer ESP32-C3-only image can come later.
- Docker's data folder is moved to `/home/docker` (in `/etc/docker/daemon.json`), so images survive an OS reinstall.
