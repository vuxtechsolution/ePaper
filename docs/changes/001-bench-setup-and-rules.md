# 001: Bench setup and change workflow rules

![Bench camera view of the panel before any new firmware (the demo draws in portrait, so the text looks rotated)](images/001-camera-baseline.jpg)

## What changed

- `CLAUDE.md`: new **Dev Setup** and **Change Workflow** sections.
  - small commits, one doc per change in `docs/changes/`
  - every display change is checked on the real panel through the camera
- `tools/camera_capture.sh`: grabs one frame from the bench camera.
- `docs/changes/`: this folder.

## Why

- Small commits with a short doc make each step easy to review and to turn into a post later.
- E-paper output can't be checked from logs. A photo of the panel shows whether a change works.

## Bench

| Device | Path | Notes |
|--------|------|-------|
| ESP32-C3 Super Mini | `/dev/ttyACM0` | ESP32-C3 (QFN32) rev v0.4, 4 MB embedded flash, USB-Serial/JTAG, 160 MHz |
| USB camera | `/dev/video4` | MJPEG, 1920×1080, sees the panel in landscape (native orientation) |

## How it was tested

- Serial: read the boot log at 115200 baud, then `esptool chip-id` connected and read the chip info.
- Camera: `tools/camera_capture.sh` saved the photo above. The panel still shows the demo screen from the factory firmware.
