# 004: Flash and serial log from the host

```
tools/build.sh  ──►  src/build/*.bin  ──►  tools/flash.sh  ──USB──►  ESP32-C3
                                                                      │
                                       tools/serial_log.py  ◄─────────┘
```

## What changed

| File | What it does |
|------|--------------|
| `tools/flash.sh [port]` | Writes bootloader, partition table and app at 921600 baud using `uvx esptool` and the build's `flash_args` |
| `tools/serial_log.py [seconds] [port]` | Resets the board and prints its serial output for a few seconds |

## Why

- USB passthrough into Docker is unreliable on macOS and Windows, so the build runs in Docker and flashing runs on the host.
- `uvx` runs esptool without installing it or ESP-IDF on the host.
- `serial_log.py` gives a fixed-length log, so it's easy to check in scripts and to paste into change docs.

## How it was tested

Flashed the app from 003 to the board on `/dev/ttyACM0`:

```
Hash of data verified.
...
I (24) boot: ESP-IDF v6.1.1 2nd stage bootloader
I (70) epaper: ePaper firmware 4cc0767-dirty (ESP-IDF v6.1.1)
I (70) epaper: chip rev v0.4, 1 core(s), 4 MB flash
I (70) epaper: alive 0
I (2070) epaper: alive 1
```

- Free RAM for the heap: 207 KB + 113 KB + 10 KB, enough for a 30 KB frame buffer and LVGL.
- The panel wasn't touched: e-paper keeps the last image with no power, so it still shows the demo screen.
