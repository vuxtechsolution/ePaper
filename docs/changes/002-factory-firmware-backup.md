# 002: Factory firmware backup

| | |
|---|---|
| File | `hardware/reference/factory-firmware-4MB.bin` (local only, git-ignored) |
| Size | 4,194,304 bytes (full 4 MB flash) |
| SHA-256 | `219da318d80c447c7b5c667884cd07cfed72a576ae79296bd73ee848dcc0e886` |

## What changed

- Read the whole flash from the board before the first flash of new firmware.
- The file stays on the dev PC. It's never committed or published.

## Why

- Flashing the new firmware overwrites the factory demo. With the backup, the board can always go back to its known-working state.

## How it was done and tested

```
uvx esptool --port /dev/ttyACM0 -b 921600 read-flash 0 ALL hardware/reference/factory-firmware-4MB.bin
uvx esptool --port /dev/ttyACM0 -b 921600 verify-flash 0 hardware/reference/factory-firmware-4MB.bin
```

- `verify-flash`: digest matched.

## Restore

```
uvx esptool --port /dev/ttyACM0 -b 921600 write-flash 0 hardware/reference/factory-firmware-4MB.bin
```
