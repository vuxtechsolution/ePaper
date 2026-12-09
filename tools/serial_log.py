#!/usr/bin/env python3
"""Reset the board and print its serial output for a few seconds.

Usage: tools/serial_log.py [seconds] [port]      (defaults: 8, /dev/ttyACM0)
Needs pyserial. For an interactive monitor use:
  uvx --from pyserial pyserial-miniterm /dev/ttyACM0 115200
"""
import sys
import time

import serial

secs = float(sys.argv[1]) if len(sys.argv) > 1 else 8
port = sys.argv[2] if len(sys.argv) > 2 else "/dev/ttyACM0"

s = serial.Serial()
s.port, s.baudrate, s.timeout = port, 115200, 0.2
s.dtr = s.rts = False
s.open()
# Same reset sequence esptool uses: pulse EN low via RTS.
s.rts = True
time.sleep(0.1)
s.rts = False
s.close()
time.sleep(0.5)  # USB re-enumerates after the reset

for _ in range(20):
    try:
        s.open()
        break
    except serial.SerialException:
        time.sleep(0.25)

end = time.time() + secs
while time.time() < end:
    data = s.read(1024)
    if data:
        sys.stdout.write(data.decode(errors="replace"))
        sys.stdout.flush()
s.close()
