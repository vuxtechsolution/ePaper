#!/usr/bin/env python3
"""Generate the English hardware diagrams for docs/hardware/images/.

Usage:  python3 tools/hardware_diagrams.py
Output: docs/hardware/images/*.svg  (then run tools/svg_to_png.sh for PNGs)
"""
import math
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "docs" / "hardware" / "images"

# Palette
INK = "#1f2937"
MUTED = "#6b7280"
LINE = "#d1d5db"
BG = "#ffffff"
PANEL = "#f9fafb"
SPI = "#2563eb"
PWR = "#16a34a"
SENSE = "#d97706"
EPDRED = "#dc2626"
EPDYEL = "#eab308"
GND = "#6b7280"
FONT = "Helvetica, Arial, sans-serif"


# ---------------------------------------------------------------- helpers
def svg(w, h, body, title):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" font-family="{FONT}">\n'
        f"<title>{title}</title>\n"
        f'<rect width="{w}" height="{h}" fill="{BG}"/>\n{body}\n</svg>\n'
    )


def text(x, y, s, size=16, color=INK, anchor="start", weight="normal", extra=""):
    return (
        f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
        f'text-anchor="{anchor}" font-weight="{weight}" {extra}>{s}</text>'
    )


def line(x1, y1, x2, y2, color=INK, w=2, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (
        f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" '
        f'stroke-width="{w}" stroke-linecap="round"{d}/>'
    )


def poly(points, color=INK, w=2, fill="none"):
    p = " ".join(f"{x},{y}" for x, y in points)
    return (
        f'<polyline points="{p}" fill="{fill}" stroke="{color}" '
        f'stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>'
    )


def rect(x, y, w, h, fill=PANEL, stroke=INK, sw=2, r=8, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>'
    )


def dot(x, y, color=INK, r=5):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>'


def arrow_defs():
    out = ["<defs>"]
    for name, c in [("a-ink", INK), ("a-spi", SPI), ("a-pwr", PWR), ("a-sense", SENSE)]:
        out.append(
            f'<marker id="{name}" viewBox="0 0 10 10" refX="9" refY="5" '
            f'markerWidth="8" markerHeight="8" orient="auto-start-reverse">'
            f'<path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>'
        )
    out.append("</defs>")
    return "\n".join(out)


def arrow(x1, y1, x2, y2, color=INK, marker="a-ink", w=3, both=False):
    start = f' marker-start="url(#{marker})"' if both else ""
    return (
        f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" '
        f'stroke-width="{w}" marker-end="url(#{marker})"{start}/>'
    )


# Schematic symbols ------------------------------------------------------
def gnd(x, y):
    return "\n".join([
        line(x, y, x, y + 12, GND),
        line(x - 14, y + 12, x + 14, y + 12, GND),
        line(x - 9, y + 18, x + 9, y + 18, GND),
        line(x - 4, y + 24, x + 4, y + 24, GND),
    ])


def pwr(x, y, label, color=PWR):
    """Power flag: bar at y, wire goes down from y."""
    return "\n".join([
        line(x - 14, y, x + 14, y, color, 3),
        text(x, y - 8, label, 14, color, "middle", "bold"),
    ])


def resistor_v(x, y1, y2, label, value, color=INK):
    """Vertical resistor between y1 and y2 (IEC box)."""
    mid = (y1 + y2) / 2
    return "\n".join([
        line(x, y1, x, mid - 26, color),
        rect(x - 9, mid - 26, 18, 52, BG, color, 2, 2),
        line(x, mid + 26, x, y2, color),
        text(x + 18, mid - 4, label, 14, INK, weight="bold"),
        text(x + 18, mid + 14, value, 14, MUTED),
    ])


def ntc_v(x, y1, y2, label, value):
    mid = (y1 + y2) / 2
    return "\n".join([
        resistor_v(x, y1, y2, label, value, SENSE),
        poly([(x - 20, mid + 24), (x + 14, mid - 22), (x + 22, mid - 22)], SENSE, 2),
        text(x - 26, mid + 6, "t°", 13, SENSE, "end", "bold"),
    ])


def button_v(x, y1, y2):
    mid = (y1 + y2) / 2
    return "\n".join([
        line(x, y1, x, mid - 16),
        f'<circle cx="{x}" cy="{mid - 16}" r="4" fill="{BG}" stroke="{INK}" stroke-width="2"/>',
        f'<circle cx="{x}" cy="{mid + 16}" r="4" fill="{BG}" stroke="{INK}" stroke-width="2"/>',
        line(x - 14, mid - 22, x - 14, mid + 22),
        line(x - 14, mid, x - 26, mid),
        line(x - 26, mid - 8, x - 26, mid + 8),
        line(x, mid + 16, x, y2),
    ])


def net_label(x, y, s, color, side="right"):
    """Flag-shaped net label. side = direction the flag points away from the wire."""
    w = 22 + 9.5 * len(s)
    h = 24
    if side == "right":
        pts = [(x, y), (x + 10, y - h / 2), (x + w, y - h / 2), (x + w, y + h / 2), (x + 10, y + h / 2)]
        tx = x + 10 + (w - 10) / 2
    else:
        pts = [(x, y), (x - 10, y - h / 2), (x - w, y - h / 2), (x - w, y + h / 2), (x - 10, y + h / 2)]
        tx = x - 10 - (w - 10) / 2
    p = " ".join(f"{a},{b}" for a, b in pts)
    return (
        f'<polygon points="{p}" fill="{BG}" stroke="{color}" stroke-width="2"/>'
        + text(tx, y + 5, s, 13, color, "middle", "bold")
    )


def nc(x, y):
    return line(x - 6, y - 6, x + 6, y + 6, MUTED) + line(x - 6, y + 6, x + 6, y - 6, MUTED)


# ------------------------------------------------------------- diagrams
def system_overview():
    W, H = 1400, 760
    b = [arrow_defs()]
    b.append(text(40, 56, "ePaper dev kit: system overview", 30, INK, weight="bold"))
    b.append(text(40, 88, "ESP32-C3 drives a 4.2\" 4-colour e-paper panel over 4-wire SPI", 18, MUTED))

    # Power
    b.append(rect(40, 170, 250, 120, "#ecfdf5", PWR))
    b.append(text(165, 215, "Power in", 20, PWR, "middle", "bold"))
    b.append(text(165, 243, "USB-C 5 V", 16, INK, "middle"))
    b.append(text(165, 266, "or Li-ion battery (P1)", 16, INK, "middle"))

    # MCU
    b.append(rect(420, 150, 300, 300, "#eff6ff", SPI))
    b.append(text(570, 200, "ESP32-C3", 26, SPI, "middle", "bold"))
    b.append(text(570, 228, "Super Mini module", 16, MUTED, "middle"))
    b.append(text(570, 270, "RISC-V · Wi-Fi · BLE", 16, INK, "middle"))
    b.append(text(570, 296, "on-board 3.3 V regulator", 16, INK, "middle"))

    # Booster + FPC
    b.append(rect(850, 170, 220, 120, "#fef2f2", EPDRED))
    b.append(text(960, 215, "Booster circuit", 20, EPDRED, "middle", "bold"))
    b.append(text(960, 243, "+ 24-pin FPC", 16, INK, "middle"))
    b.append(text(960, 266, "connector", 16, INK, "middle"))

    # Display
    b.append(rect(1170, 130, 190, 200, "#ffffff", INK, 3, 6))
    b.append(rect(1185, 145, 160, 120, "#f3f4f6", LINE, 1, 2))
    b.append(rect(1200, 160, 60, 10, INK, INK, 0, 2))
    b.append(rect(1200, 180, 100, 10, EPDRED, EPDRED, 0, 2))
    b.append(rect(1200, 200, 80, 10, EPDYEL, EPDYEL, 0, 2))
    b.append(rect(1200, 220, 120, 10, INK, INK, 0, 2))
    b.append(text(1265, 295, "GDEY0420F51", 16, INK, "middle", "bold"))
    b.append(text(1265, 317, "4.2\" · 400×300 · B/W/R/Y", 13, MUTED, "middle"))

    b.append(arrow(290, 230, 418, 230, PWR, "a-pwr"))
    b.append(text(354, 220, "VBUS", 14, PWR, "middle", "bold"))
    b.append(arrow(720, 230, 848, 230, SPI, "a-spi"))
    b.append(text(784, 196, "SPI", 16, SPI, "middle", "bold"))
    b.append(text(784, 216, "+ D/C RST BUSY", 12, SPI, "middle"))
    b.append(arrow(1070, 230, 1168, 230, EPDRED, "a-ink"))

    # Peripherals
    items = [
        (120, "NTC 100k", "temperature", "GPIO0"),
        (390, "Battery sense", "10k / 10k divider", "GPIO1"),
        (660, "Mode button", "active low", "GPIO2"),
    ]
    for x, t1, t2, pin in items:
        b.append(rect(x, 560, 230, 110, "#fffbeb", SENSE))
        b.append(text(x + 115, 602, t1, 20, SENSE, "middle", "bold"))
        b.append(text(x + 115, 630, t2, 15, INK, "middle"))
        b.append(text(x + 115, 655, pin, 15, MUTED, "middle"))
    b.append(poly([(235, 558), (235, 510), (520, 510), (520, 452)], SENSE, 3))
    b.append(poly([(505, 558), (505, 520), (545, 520), (545, 452)], SENSE, 3))
    b.append(poly([(775, 558), (775, 510), (620, 510), (620, 452)], SENSE, 3))
    for x in (520, 545, 620):
        b.append(f'<path d="M{x-7},{462} L{x},{452} L{x+7},{462}" fill="none" stroke="{SENSE}" stroke-width="3"/>')

    # External header
    b.append(rect(960, 560, 360, 110, PANEL, MUTED, 2, 8, "8 6"))
    b.append(text(1140, 602, "8-pin header P2", 20, INK, "middle", "bold"))
    b.append(text(1140, 630, "drive the panel from another MCU", 15, MUTED, "middle"))
    b.append(text(1140, 655, "3V3 · GND · CLK · MOSI · D/C · RST · BUSY · CS", 13, MUTED, "middle"))
    b.append(poly([(1140, 558), (1140, 470), (784, 470), (784, 266)], MUTED, 2))
    b.append(dot(784, 230, SPI, 6))
    b.append(line(784, 230, 784, 266, MUTED, 2))

    return svg(W, H, "\n".join(b), "ePaper dev kit system overview")


PINS = [
    # signal, gpio, colour, meaning
    ("CLK", "GPIO4", SPI, "SPI clock"),
    ("MOSI (DIN)", "GPIO5", SPI, "SPI data to display"),
    ("CS", "GPIO10", SPI, "Chip select, active low"),
    ("D/C", "GPIO6", SPI, "Data = high / Command = low"),
    ("RST", "GPIO7", SPI, "Reset, active low"),
    ("BUSY", "GPIO8", SPI, "Display busy (input)"),
    ("Button", "GPIO2", SENSE, "Mode button, 4.7k pull-up"),
    ("NTC temp", "GPIO0", SENSE, "ADC, NTC 100k divider"),
    ("Battery", "GPIO1", SENSE, "ADC, VBUS / 2"),
]


def pinout():
    W, H = 1200, 220 + 62 * len(PINS)
    b = [arrow_defs()]
    b.append(text(40, 56, "Pin map: ESP32-C3 ↔ e-paper", 30, INK, weight="bold"))
    b.append(text(40, 88, "4-wire SPI (BS pin low). MISO is not used.", 18, MUTED))
    top = 140
    b.append(rect(40, top - 20, 260, 62 * len(PINS) + 20, "#eff6ff", SPI))
    b.append(text(170, top - 32, "ESP32-C3", 18, SPI, "middle", "bold"))
    b.append(rect(560, top - 20, 260, 62 * len(PINS) + 20, "#fef2f2", EPDRED))
    b.append(text(690, top - 32, "Display / board", 18, EPDRED, "middle", "bold"))
    for i, (sig, gpio, c, desc) in enumerate(PINS):
        y = top + 20 + 62 * i
        b.append(rect(60, y - 20, 220, 40, BG, c, 2, 6))
        b.append(text(170, y + 6, gpio, 18, c, "middle", "bold"))
        b.append(rect(580, y - 20, 220, 40, BG, c, 2, 6))
        b.append(text(690, y + 6, sig, 18, c, "middle", "bold"))
        out = sig in ("BUSY", "Button", "NTC temp", "Battery")
        if out:
            b.append(arrow(578, y, 284, y, c, "a-spi" if c == SPI else "a-sense"))
        else:
            b.append(arrow(282, y, 576, y, c, "a-spi" if c == SPI else "a-sense"))
        b.append(text(850, y + 6, desc, 16, INK))
    y = top + 62 * len(PINS) + 30
    b.append(text(40, y, "Unused: GPIO3, GPIO9, GPIO20, GPIO21.", 15, MUTED))
    return svg(W, H, "\n".join(b), "ESP32-C3 to e-paper pin map")


def schematic():
    W, H = 1500, 1040
    b = []
    b.append(text(40, 52, "Schematic", 30, INK, weight="bold"))
    b.append(text(40, 82, "ESP32-C3 side. The e-paper booster circuit is in the KiCad schematic.", 16, MUTED))

    # U1
    ux, uy, uw, uh = 620, 130, 260, 400
    b.append(rect(ux, uy, uw, uh, "#eff6ff", SPI, 2, 4))
    b.append(text(ux + uw / 2, uy - 12, "U1  ESP32-C3 Super Mini", 16, SPI, "middle", "bold"))
    left = [
        ("GPIO0", "NTC_SENSE", SENSE),
        ("GPIO1", "BAT_SENSE", SENSE),
        ("GPIO2", "BUTTON", SENSE),
        ("GPIO3", "EN ?", MUTED),
        ("GPIO4", "SPI_CLK", SPI),
        ("GPIO5", "SPI_MOSI", SPI),
        ("GPIO6", "EPD_DC", SPI),
    ]
    for i, (pin, net, c) in enumerate(left):
        y = uy + 60 + i * 46
        b.append(text(ux + 12, y + 5, pin, 14, INK))
        b.append(line(ux - 80, y, ux, y))
        b.append(net_label(ux - 80, y, net, c, "left"))
    right = [
        ("5V", "VBUS", PWR, 40),
        ("3V3", "+3V3", PWR, 80),
        ("GPIO7", "EPD_RST", SPI, 140),
        ("GPIO8", "EPD_BUSY", SPI, 180),
        ("GPIO9", None, None, 220),
        ("GPIO10", "EPD_CS", SPI, 260),
        ("GPIO20", None, None, 300),
        ("GPIO21", None, None, 340),
    ]
    for pin, net, c, dy in right:
        y = uy + dy
        b.append(text(ux + uw - 12, y + 5, pin, 14, INK, "end"))
        if net:
            b.append(line(ux + uw, y, ux + uw + 80, y))
            b.append(net_label(ux + uw + 80, y, net, c, "right"))
        else:
            b.append(line(ux + uw, y, ux + uw + 30, y, MUTED))
            b.append(nc(ux + uw + 30, y))
    gy = uy + uh - 30
    b.append(text(ux + uw - 12, gy + 5, "GND", 14, INK, "end"))
    b.append(line(ux + uw, gy, ux + uw + 60, gy))
    b.append(gnd(ux + uw + 60, gy))

    # Bottom sub-circuits
    fy, fh = 600, 400
    frames = [
        (40, "Battery input P1"),
        (330, "Battery sense"),
        (620, "NTC temperature"),
        (910, "Mode button"),
        (1200, "Header P2 (external MCU)"),
    ]
    for x, title in frames:
        b.append(rect(x, fy, 260, fh, PANEL, LINE, 2, 8))
        b.append(text(x + 130, fy + 32, title, 16, INK, "middle", "bold"))

    # P1
    x = 40
    b.append(rect(x + 50, fy + 120, 50, 90, BG, INK, 2, 2))
    b.append(text(x + 75, fy + 110, "P1", 14, INK, "middle", "bold"))
    b.append(text(x + 66, fy + 150, "2", 13, MUTED))
    b.append(text(x + 66, fy + 190, "1", 13, MUTED))
    b.append(line(x + 100, fy + 145, x + 170, fy + 145))
    b.append(net_label(x + 170, fy + 145, "VBUS", PWR, "right"))
    b.append(line(x + 100, fy + 185, x + 140, fy + 185))
    b.append(line(x + 140, fy + 185, x + 140, fy + 230))
    b.append(gnd(x + 140, fy + 230))
    b.append(text(x + 130, fy + 320, "2-pin JST: battery +/-", 13, MUTED, "middle"))
    b.append(text(x + 130, fy + 340, "VBUS also = USB 5 V", 13, MUTED, "middle"))

    # Battery divider
    x = 330 + 110
    b.append(pwr(x, fy + 80, "VBUS"))
    b.append(resistor_v(x, fy + 80, fy + 190, "R1", "10k"))
    b.append(resistor_v(x, fy + 190, fy + 300, "R3", "10k"))
    b.append(gnd(x, fy + 300))
    b.append(dot(x, fy + 190))
    b.append(line(x, fy + 190, x + 50, fy + 190))
    b.append(net_label(x + 50, fy + 190, "BAT_SENSE", SENSE, "right"))
    b.append(text(330 + 130, fy + 370, "V(GPIO1) = VBUS / 2", 13, MUTED, "middle"))

    # NTC
    x = 620 + 110
    b.append(pwr(x, fy + 80, "+3V3"))
    b.append(ntc_v(x, fy + 80, fy + 190, "NTC", "100k"))
    b.append(resistor_v(x, fy + 190, fy + 300, "R4", "100k"))
    b.append(gnd(x, fy + 300))
    b.append(dot(x, fy + 190))
    b.append(line(x, fy + 190, x + 40, fy + 190))
    b.append(net_label(x + 40, fy + 190, "NTC_SENSE", SENSE, "right"))
    b.append(text(620 + 130, fy + 370, "B = 3950 (from sample code)", 13, MUTED, "middle"))

    # Button
    x = 910 + 130
    b.append(pwr(x, fy + 80, "+3V3"))
    b.append(resistor_v(x, fy + 80, fy + 190, "R2", "4.7k"))
    b.append(dot(x, fy + 190))
    b.append(line(x, fy + 190, x + 40, fy + 190))
    b.append(net_label(x + 40, fy + 190, "BUTTON", SENSE, "right"))
    b.append(button_v(x, fy + 190, fy + 300))
    b.append(text(x + 18, fy + 250, "SW1", 14, INK, weight="bold"))
    b.append(gnd(x, fy + 300))
    b.append(text(910 + 130, fy + 370, "Pressed = LOW", 13, MUTED, "middle"))

    # P2
    x = 1200
    b.append(rect(x + 40, fy + 70, 50, 300, BG, INK, 2, 2))
    b.append(text(x + 65, fy + 62, "P2", 14, INK, "middle", "bold"))
    p2 = [
        ("8", "+3V3", PWR), ("7", "GND", GND), ("6", "SPI_CLK", SPI), ("5", "SPI_MOSI", SPI),
        ("4", "EPD_DC", SPI), ("3", "EPD_RST", SPI), ("2", "EPD_BUSY", SPI), ("1", "EPD_CS", SPI),
    ]
    for i, (n, net, c) in enumerate(p2):
        y = fy + 100 + i * 36
        b.append(text(x + 58, y + 5, n, 13, MUTED))
        b.append(line(x + 90, y, x + 120, y))
        b.append(net_label(x + 120, y, net, c, "right"))

    return svg(W, H, "\n".join(b), "ePaper dev kit schematic")


def board_layout():
    W, H = 1420, 860
    b = []
    b.append(text(40, 52, "Board layout (top view)", 30, INK, weight="bold"))
    b.append(text(40, 82, "Illustration. Not to scale.", 16, MUTED))
    bx, by, bw, bh = 220, 130, 1000, 600
    PCB = "#1e3a2f"
    b.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="18" fill="{PCB}"/>')
    for hx, hy in [(bx + 950, by + 50), (bx + 950, by + 550)]:
        b.append(f'<circle cx="{hx}" cy="{hy}" r="20" fill="{BG}" stroke="#9ca3af" stroke-width="3"/>')

    # ESP32-C3 Super Mini
    mx, my, mw, mh = bx + 90, by + 120, 330, 330
    b.append(f'<rect x="{mx}" y="{my}" width="{mw}" height="{mh}" rx="6" fill="#111827" stroke="#374151" stroke-width="2"/>')
    for i in range(8):
        for yy in (my + 30, my + mh - 30):
            b.append(f'<circle cx="{mx + 35 + i * 38}" cy="{yy}" r="10" fill="#d4a017"/>')
    b.append(f'<rect x="{mx - 30}" y="{my + 120}" width="80" height="90" rx="10" fill="#c0c0c0" stroke="#6b7280" stroke-width="2"/>')
    b.append(f'<rect x="{mx + 175}" y="{my + 110}" width="100" height="100" fill="#1f2937" stroke="#4b5563" stroke-width="2" transform="rotate(45 {mx + 225} {my + 160})"/>')
    for yy in (my + 115, my + 205):
        b.append(f'<rect x="{mx + 85}" y="{yy - 20}" width="40" height="40" rx="4" fill="#e5e7eb"/>')
        b.append(f'<circle cx="{mx + 105}" cy="{yy}" r="10" fill="#9ca3af"/>')

    # Power pads
    for i, lab in enumerate(["5V", "GND", "GND", "3.3V"]):
        px = bx + 170 + i * 75
        b.append(f'<rect x="{px - 16}" y="{by + 40}" width="32" height="32" rx="4" fill="#d4a017"/>')
    # Battery wire
    b.append(f'<path d="M{bx + 160},{by + 56} C{bx + 60},{by + 120} {bx + 30},{by + 300} {bx + 40},{by + 470}" fill="none" stroke="#e5e7eb" stroke-width="6"/>')
    b.append(f'<rect x="{bx + 10}" y="{by + 460}" width="60" height="44" rx="4" fill="#f3f4f6"/>')

    # SPI header
    for i in range(6):
        px = bx + 120 + i * 50
        b.append(f'<rect x="{px - 16}" y="{by + 500}" width="32" height="32" rx="3" fill="#d4a017"/>')
        b.append(f'<circle cx="{px}" cy="{by + 516}" r="7" fill="{PCB}"/>')

    # Booster area
    b.append(f'<rect x="{bx + 520}" y="{by + 90}" width="70" height="70" rx="10" fill="#374151"/>')  # inductor
    b.append(f'<circle cx="{bx + 555}" cy="{by + 125}" r="22" fill="#111827"/>')
    b.append(f'<rect x="{bx + 440}" y="{by + 95}" width="50" height="60" rx="3" fill="#111827"/>')  # IC/MOSFET
    for i in range(3):
        for j in range(3):
            b.append(f'<rect x="{bx + 470 + i * 70}" y="{by + 210 + j * 60}" width="44" height="22" rx="3" fill="#a8a29e"/>')
    # NTC
    b.append(f'<rect x="{bx + 640}" y="{by + 250}" width="16" height="30" rx="3" fill="{SENSE}"/>')
    # Button
    b.append(f'<rect x="{bx + 520}" y="{by + 420}" width="110" height="110" rx="6" fill="#e5e7eb" stroke="#9ca3af" stroke-width="2"/>')
    b.append(f'<circle cx="{bx + 575}" cy="{by + 475}" r="32" fill="#374151"/>')
    # FPC connector
    b.append(f'<rect x="{bx + 790}" y="{by + 120}" width="60" height="360" rx="4" fill="#f5f5f4" stroke="#a8a29e" stroke-width="2"/>')
    for i in range(24):
        b.append(f'<rect x="{bx + 800}" y="{by + 132 + i * 14.5}" width="40" height="6" fill="#d4a017"/>')

    # Callouts
    def call(x1, y1, x2, y2, label, sub, anchor="start"):
        out = [line(x1, y1, x2, y2, INK, 2), dot(x1, y1, INK, 5)]
        out.append(text(x2 + (8 if anchor == "start" else -8), y2 - 4, label, 16, INK, anchor, "bold"))
        if sub:
            out.append(text(x2 + (8 if anchor == "start" else -8), y2 + 16, sub, 13, MUTED, anchor))
        return "\n".join(out)

    b.append(text(mx + mw / 2, my + mh - 70, "ESP32-C3 Super Mini", 18, "#e5e7eb", "middle", "bold"))
    b.append(call(bx + 282, by + 40, bx + 282, 112, "Power pads", "5V · GND · GND · 3.3V"))
    b.append(call(bx + 555, by + 90, bx + 555, 112, "Booster circuit", "inductor, MOSFET, diodes"))
    b.append(call(mx - 30, my + 165, bx - 30, my + 165, "USB-C", "5 V in / flashing", "end"))
    b.append(call(bx + 10, by + 482, bx - 30, by + 482, "Battery JST", "P1, Li-ion", "end"))
    b.append(call(bx + 245, by + 532, bx + 245, 790, "SPI header", "CLK MOSI D/C RES BUSY CS"))
    b.append(call(bx + 575, by + 530, bx + 600, 790, "Mode button", "GPIO2"))
    b.append(call(bx + 648, by + 265, bx + 800, 790, "NTC 100k", "temperature, GPIO0"))
    b.append(call(bx + 850, by + 300, bx + 1030, by + 300, "24-pin FPC", "e-paper cable"))
    return svg(W, H, "\n".join(b), "ePaper dev kit board layout")


def display_mockup():
    W, H = 1200, 820
    b = []
    b.append(text(40, 52, "GDEY0420F51 e-paper panel", 30, INK, weight="bold"))
    b.append(text(40, 82, "4.2\" · 400×300 px · black / white / red / yellow", 16, MUTED))
    s = 7  # px per mm
    ox, oy = 170, 140
    w, h = 91 * s, 77 * s
    aw, ah = 84.8 * s, 63.6 * s
    ax, ay = ox + (w - aw) / 2, oy + 3.0 * s
    # FPC tail
    b.append(f'<rect x="{ox + w / 2 - 80}" y="{oy + h - 10}" width="160" height="70" fill="#f59e0b" opacity="0.85"/>')
    b.append(f'<rect x="{ox}" y="{oy}" width="{w}" height="{h}" rx="4" fill="#e5e7eb" stroke="{INK}" stroke-width="2"/>')
    b.append(f'<rect x="{ax}" y="{ay}" width="{aw}" height="{ah}" fill="#f5f5f0" stroke="#9ca3af" stroke-width="1"/>')
    # Sample screen content
    px = aw / 400  # scale of panel pixels
    def P(x, y):
        return ax + x * px, ay + y * px
    x0, y0 = P(10, 10)
    b.append(f'<rect x="{x0}" y="{y0}" width="{380 * px}" height="{280 * px}" fill="none" stroke="#111" stroke-width="3"/>')
    b.append(text(P(24, 46)[0], P(24, 46)[1], "ePaper Dashboard", 30, "#111", weight="bold"))
    b.append(line(*P(24, 60), *P(376, 60), "#111", 3))
    b.append(text(P(24, 96)[0], P(24, 96)[1], "Temperature", 18, "#111"))
    b.append(text(P(24, 140)[0], P(24, 140)[1], "24.6 °C", 46, EPDRED, weight="bold"))
    b.append(text(P(220, 96)[0], P(220, 96)[1], "Battery", 18, "#111"))
    yx, yy = P(24, 150)
    b.append(f'<rect x="{yx}" y="{yy}" width="{190 * px}" height="{24 * px}" fill="{EPDYEL}"/>')
    b.append(text(yx + 8, yy + 24 * px - 6, "Sunny · 18 Dec 2026", 16, "#111", weight="bold"))
    bx0, by0 = P(220, 110)
    b.append(f'<rect x="{bx0}" y="{by0}" width="{120 * px}" height="{40 * px}" fill="none" stroke="#111" stroke-width="3"/>')
    b.append(f'<rect x="{bx0 + 4}" y="{by0 + 4}" width="{86 * px}" height="{40 * px - 8}" fill="#111"/>')
    b.append(f'<rect x="{bx0 + 120 * px}" y="{by0 + 12 * px}" width="{8 * px}" height="{16 * px}" fill="#111"/>')
    # small bar chart
    vals = [3, 5, 4, 7, 6, 8, 5]
    for i, v in enumerate(vals):
        cx, cy = P(30 + i * 48, 272 - v * 10)
        b.append(f'<rect x="{cx}" y="{cy}" width="{30 * px}" height="{v * 10 * px}" fill="{EPDRED if i == 5 else EPDYEL if i == 3 else "#111"}"/>')
    # dimensions
    b.append(line(ox, oy - 30, ox + w, oy - 30, MUTED, 1.5))
    b.append(text(ox + w / 2, oy - 38, "91.0 mm", 14, MUTED, "middle"))
    b.append(line(ox - 30, oy, ox - 30, oy + h, MUTED, 1.5))
    b.append(text(ox - 38, oy + h / 2, "77.0 mm", 14, MUTED, "middle", extra=f'transform="rotate(-90 {ox - 38} {oy + h / 2})"'))
    b.append(text(ax + aw / 2, ay + ah + 26, "active area 84.8 × 63.6 mm", 14, MUTED, "middle"))
    b.append(text(ox + w / 2, oy + h + 90, "24-pin FPC, 0.5 mm pitch", 14, MUTED, "middle"))
    # Spec list
    sx = ox + w + 60
    specs = [("Size", "4.2 inch"), ("Resolution", "400 × 300"), ("Colours", "Black/White/Red/Yellow"),
             ("Full refresh", "to be measured"), ("Connector", "24-pin, 0.5 mm"),
             ("Operating", "0 – 40 °C")]
    for i, (k, v) in enumerate(specs):
        y = oy + 30 + i * 52
        b.append(text(sx, y, k, 14, MUTED))
        b.append(text(sx, y + 22, v, 18, INK, weight="bold"))
    b.append(text(40, H - 20, "Screen content is an example. Specs: Good Display (shared with successor GDEM042F52).", 13, MUTED))
    return svg(W, H, "\n".join(b), "GDEY0420F51 panel with example screen")


def ntc_chart():
    W, H = 1100, 640
    b = []
    b.append(text(40, 52, "NTC temperature → ADC voltage", 30, INK, weight="bold"))
    b.append(text(40, 82, "NTC 100k (B=3950) from 3.3 V, 100k to GND, read on GPIO0", 16, MUTED))
    L, R, T, Bm = 110, 1040, 130, 540
    tmin, tmax, vmin, vmax = -10, 60, 0, 3.3
    def X(t): return L + (t - tmin) / (tmax - tmin) * (R - L)
    def Y(v): return Bm - (v - vmin) / (vmax - vmin) * (Bm - T)
    for v in [0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0]:
        b.append(line(L, Y(v), R, Y(v), "#eef0f3", 1))
        b.append(text(L - 12, Y(v) + 5, f"{v:.1f} V", 13, MUTED, "end"))
    for t in range(-10, 61, 10):
        b.append(text(X(t), Bm + 26, f"{t} °C", 13, MUTED, "middle"))
    # ESP32-C3 reliable ADC range shading (approx. 0.1-2.5 V at 12 dB atten.)
    b.append(f'<rect x="{L}" y="{Y(3.3)}" width="{R - L}" height="{Y(2.5) - Y(3.3)}" fill="#fef3c7" opacity="0.7"/>')
    b.append(text(L + 10, Y(3.3) + 22, "Above ~2.5 V the ESP32-C3 ADC is less accurate", 13, SENSE))
    pts = []
    t = tmin
    while t <= tmax + 1e-9:
        rn = 100e3 * math.exp(3950 * (1 / (t + 273.15) - 1 / 298.15))
        v = 3.3 * 100e3 / (rn + 100e3)
        pts.append((X(t), Y(v)))
        t += 0.5
    b.append(poly(pts, SENSE, 4))
    v25 = 1.65
    b.append(dot(X(25), Y(v25), SENSE, 7))
    b.append(text(X(25) + 14, Y(v25) + 26, "25 °C → 1.65 V", 15, INK, weight="bold"))
    b.append(line(L, Bm, R, Bm, INK, 2))
    b.append(text(40, H - 20, "Computed from the circuit values; not measured yet.", 13, MUTED))
    return svg(W, H, "\n".join(b), "NTC temperature to ADC voltage curve")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    files = {
        "01-system-overview.svg": system_overview(),
        "02-pin-map.svg": pinout(),
        "03-schematic.svg": schematic(),
        "04-board-layout.svg": board_layout(),
        "05-display-panel.svg": display_mockup(),
        "06-ntc-curve.svg": ntc_chart(),
    }
    for name, content in files.items():
        (OUT / name).write_text(content, encoding="utf-8")
        print("wrote", OUT / name)


if __name__ == "__main__":
    main()
