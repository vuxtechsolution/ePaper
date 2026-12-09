# 005: Panel driver and 4-colour test pattern

![Camera photo: black, white, yellow and red bars with a red marker square at the top-left](images/005-test-pattern.jpg)

## What changed

| File | What it does |
|------|--------------|
| `src/components/epd_gdey0420f51/` | Our own driver for the GDEY0420F51: SPI setup, reset, init sequence, frame write, refresh, deep sleep, plus fill/pixel/rect helpers |
| `src/main/main.c` | Draws a test pattern into a frame buffer, shows it, then puts the panel to sleep |

## How the panel works

| | |
|---|---|
| Frame | 400 × 300, 2 bits per pixel, 4 pixels per byte, leftmost pixel in the top bits → 30,000 bytes |
| Colours | `00` black · `01` white · `10` yellow · `11` red |
| Sequence | reset → init registers → power on (`0x04`) → frame (`0x10`) → refresh (`0x12`) → power off (`0x02`) → deep sleep (`0x07`) |
| BUSY | low while the controller works |
| SPI | 4 MHz, mode 0, sent in 4,000-byte chunks |

## Why

- No ESP-IDF driver exists for this panel. The command sequence comes from the public GxEPD2 Arduino library's GDEY0420F51 driver. The code is written from scratch, because GxEPD2 is GPL and this repo is public domain.
- The test pattern checks the three things that can go wrong: colour codes (four bars), byte order (bar edges are sharp), and orientation (red square at x=0, y=0).
- Deep sleep after each refresh: the image stays on screen with no power.

## How it was tested

Serial log:

```
I (158) epd: reset: 0 ms
I (268) epd: power on: 108 ms
I (32728) epd: refresh: 32399 ms
I (32898) epd: power off: 169 ms
I (32898) epaper: done: test pattern on screen, panel asleep
```

- Camera (photo above): four bars in the right order, red marker at the top-left. All 4 colours and the orientation are correct.
- Full refresh takes **32.4 s**, a bit longer than the 28 s figure in GxEPD2 (the room temperature affects it).
- The photo also shows the camera sees the panel in its native landscape orientation.
