# 006: LVGL 9.6 on the e-paper panel

![Camera photo: "Hello, e-paper!" title, red rule, yellow card with LVGL and ESP-IDF versions, red text line and a black progress bar](images/006-lvgl-first-screen.jpg)

## What changed

| File | What it does |
|------|--------------|
| `src/components/epaper_lvgl/` | LVGL display port: render, map to 4 colours, refresh the panel on demand |
| `src/components/epaper_lvgl/idf_component.yml` | Pulls `lvgl/lvgl ~9.6.0` from the ESP component registry |
| `src/dependencies.lock` | Pins the exact LVGL version for reproducible builds |
| `src/sdkconfig.defaults` | 16-bit colour, system heap for LVGL, Montserrat 16/24/32 fonts |
| `src/main/main.c` | First LVGL screen: 4 colours, 3 font sizes, one bar widget |

## How it works

```
LVGL widgets ─► render RGB565 strip (400×40, 32 KB) ─► flush_cb: nearest of 4 colours
                                                         │
             panel refresh (~32 s) ◄─ 2-bit frame (30 KB, full screen)
```

- LVGL can't render straight into the panel's 2-bit format, so it renders RGB565 in strips and the flush callback converts each pixel.
- The 2-bit frame always holds the whole screen, so later updates only redraw what changed.
- `epaper_lvgl_refresh()` renders, and only wakes the panel if something changed.

## Why

- LVGL gives fonts, layout and widgets for free, and runs on a PC too (future UI previews).
- Strip rendering keeps RAM low: 32 KB + 30 KB, out of about 320 KB free on the ESP32-C3.

## How it was tested

```
I (145) epaper: ePaper firmware c06325a-dirty (ESP-IDF v6.1.1, LVGL 9.6.0)
I (245) epaper_lvgl: render: 90 ms
I (32855) epd: refresh: 32399 ms
I (33025) epaper: done: LVGL screen on panel, panel asleep
```

- Camera (photo above): every element is where it should be, in the right colour.
- Rendering takes 90 ms. The panel refresh takes 32.4 s.
- App size: 584 KB, 43% of the 1 MB app partition free.

## Known issues

- Red text looks thin: its antialiased edges round to white. Fix later with a bolder font or a colour-aware threshold.
- LVGL's default config enables every widget. Trimming it will shrink the app.
