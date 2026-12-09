#!/usr/bin/env python3
"""Generate the project's custom KiCad libraries and 3D models.

- epaper-devkit.kicad_sym : ESP32-C3 Super Mini symbol
- epaper-devkit.pretty/   : Super Mini footprint, GDEY0420F51 panel footprint (3D only)
- 3d/*.wrl                : 3D models (VRML) for both

The panel model shows a sample dashboard screen (portrait 300x400).
"""
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
from design import PROJECT, SUPERMINI_PINS, PANEL_POS, PARTS  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "hardware" / "kicad"
FONT_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"


# ------------------------------------------------------------------ symbol
def symbol_lib():
    pins = []
    for i, (num, name, kind) in enumerate(SUPERMINI_PINS):
        side_left = i < 8
        y = 8.89 - (i % 8) * 2.54
        x, ang = (-17.78, 0) if side_left else (17.78, 180)
        pins.append(
            f'      (pin {kind} line (at {x} {y:.2f} {ang}) (length 5.08)\n'
            f'        (name "{name}" (effects (font (size 1.27 1.27))))\n'
            f'        (number "{num}" (effects (font (size 1.27 1.27)))))'
        )
    return (
        '(kicad_symbol_lib (version 20220914) (generator gen_libs)\n'
        '  (symbol "ESP32-C3_SuperMini" (pin_names (offset 1.016)) (in_bom yes) (on_board yes)\n'
        '    (property "Reference" "U" (at 0 13.97 0) (effects (font (size 1.27 1.27))))\n'
        '    (property "Value" "ESP32-C3_SuperMini" (at 0 -13.97 0) (effects (font (size 1.27 1.27))))\n'
        f'    (property "Footprint" "{PROJECT}:ESP32-C3_SuperMini" (at 0 -16.51 0) (effects (font (size 1.27 1.27)) hide))\n'
        '    (property "Datasheet" "https://www.espressif.com/en/products/socs/esp32-c3" (at 0 -19.05 0) (effects (font (size 1.27 1.27)) hide))\n'
        '    (property "ki_description" "ESP32-C3 Super Mini module, USB-C, 16 pins" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))\n'
        '    (symbol "ESP32-C3_SuperMini_0_1"\n'
        '      (rectangle (start -12.7 11.43) (end 12.7 -11.43) (stroke (width 0.254) (type default)) (fill (type background))))\n'
        '    (symbol "ESP32-C3_SuperMini_1_1"\n' + "\n".join(pins) + "))\n)\n"
    )


# --------------------------------------------------------------- footprints
def fp_supermini():
    pads = []
    for i, (num, name, _) in enumerate(SUPERMINI_PINS):
        x = -8.89 + (i % 8) * 2.54
        y = -7.62 if i < 8 else 7.62
        shape = "rect" if num == "1" else "circle"
        pads.append(
            f'  (pad "{num}" thru_hole {shape} (at {x:.2f} {y:.2f}) (size 1.7 1.7) (drill 1.0) '
            f'(layers "*.Cu" "*.Mask"))'
        )
        ty = -5.6 if i < 8 else 5.6
        pads.append(
            f'  (fp_text user "{name.replace("GPIO", "")}" (at {x:.2f} {ty}) (layer "F.Fab") '
            f'(effects (font (size 0.6 0.6) (thickness 0.1))))'
        )
    return f'''(footprint "ESP32-C3_SuperMini" (version 20221018) (generator gen_libs) (layer "F.Cu")
  (descr "ESP32-C3 Super Mini module (22.5 x 18 mm), 2x8 pins 2.54 mm, rows 15.24 mm apart, USB-C on the left")
  (tags "ESP32-C3 SuperMini module")
  (attr through_hole)
  (fp_text reference "REF**" (at 0 -10.4) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))
  (fp_text value "ESP32-C3_SuperMini" (at 0 10.4) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))
  (fp_rect (start -11.25 -9) (end 11.25 9) (stroke (width 0.12) (type solid)) (fill none) (layer "F.SilkS"))
  (fp_rect (start -11.25 -9) (end 11.25 9) (stroke (width 0.1) (type solid)) (fill none) (layer "F.Fab"))
  (fp_rect (start -12.2 -9.3) (end 11.6 9.3) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))
  (fp_text user "USB" (at -9.6 0 90) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.12))))
{chr(10).join(pads)}
  (model "${{KIPRJMOD}}/3d/ESP32-C3_SuperMini.wrl" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))
)
'''


def fp_panel():
    return '''(footprint "GDEY0420F51_Panel" (version 20221018) (generator gen_libs) (layer "F.Cu")
  (descr "Good Display GDEY0420F51 4.2in 4-colour e-paper panel with FPC tail, for 3D views only. Origin = left edge centre (FPC side)")
  (tags "e-paper display 3D")
  (attr board_only exclude_from_pos_files exclude_from_bom)
  (fp_text reference "REF**" (at 38.5 -47.5) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))
  (fp_text value "GDEY0420F51" (at 38.5 47.5) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))
  (fp_rect (start 0 -45.5) (end 77 45.5) (stroke (width 0.1) (type solid)) (fill none) (layer "F.Fab"))
  (model "${KIPRJMOD}/3d/GDEY0420F51.wrl" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))
)
'''


# ------------------------------------------------------------------- VRML
class Mesh:
    """Collects quads per colour; writes VRML 2.0 in KiCad units (1 unit = 0.1 in)."""

    def __init__(self):
        self.groups = {}

    def quad(self, color, pts):
        g = self.groups.setdefault(color, ([], []))
        base = len(g[0])
        g[0].extend(pts)
        g[1].append([base, base + 1, base + 2, base + 3])

    def box(self, color, x0, y0, z0, x1, y1, z1, rot=0.0, cx=None, cy=None, top_color=None):
        cx = (x0 + x1) / 2 if cx is None else cx
        cy = (y0 + y1) / 2 if cy is None else cy
        c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))

        def P(x, y, z):
            dx, dy = x - cx, y - cy
            return (cx + dx * c - dy * s, cy + dx * s + dy * c, z)

        v = [P(x0, y0, z0), P(x1, y0, z0), P(x1, y1, z0), P(x0, y1, z0),
             P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1)]
        faces = [(0, 3, 2, 1), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (0, 1, 5, 4)]
        for f in faces:
            self.quad(color, [v[i] for i in f])
        self.quad(top_color or color, [v[4], v[5], v[6], v[7]])

    def slab(self, color, p0, p1, width, thick):
        """Flat ribbon from p0 to p1 (x, y, z), constant width along y."""
        (x0, y0, z0), (x1, y1, z1) = p0, p1
        hw = width / 2
        bot = [(x0, y0 - hw, z0), (x1, y1 - hw, z1), (x1, y1 + hw, z1), (x0, y0 + hw, z0)]
        if x1 < x0:  # keep the top face's normal pointing up
            bot = [bot[3], bot[2], bot[1], bot[0]]
        top = [(x, y, z + thick) for x, y, z in bot]
        self.quad(color, top)
        self.quad(color, list(reversed(bot)))
        self.quad(color, [bot[0], bot[1], top[1], top[0]])
        self.quad(color, [bot[2], bot[3], top[3], top[2]])

    def write(self, path):
        k = 1 / 2.54
        out = ["#VRML V2.0 utf8", "# generated by tools/kicad/gen_libs.py"]
        for color, (pts, faces) in self.groups.items():
            r, g, b, spec, shin = color
            out.append("Shape {")
            out.append(
                f"  appearance Appearance {{ material Material {{ diffuseColor {r:.3f} {g:.3f} {b:.3f} "
                f"specularColor {spec:.3f} {spec:.3f} {spec:.3f} shininess {shin:.3f} ambientIntensity 0.3 }} }}"
            )
            out.append("  geometry IndexedFaceSet { solid FALSE")
            out.append("    coord Coordinate { point [")
            out.append(",\n".join(f"{x * k:.4f} {y * k:.4f} {z * k:.4f}" for x, y, z in pts))
            out.append("    ] }")
            out.append("    coordIndex [")
            out.append(",\n".join(",".join(map(str, f)) + ",-1" for f in faces))
            out.append("    ] } }")
        path.write_text("\n".join(out) + "\n")


def hexc(h, spec=0.1, shin=0.2):
    h = h.lstrip("#")
    return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, spec, shin)


BLACK_PCB = hexc("1b1d1f", 0.15, 0.3)
HEADER = hexc("151515", 0.05, 0.1)
GOLD = hexc("d4a64a", 0.6, 0.6)
METAL = hexc("9a9fa6", 0.9, 0.8)
CHIP = hexc("26282b", 0.2, 0.3)
WHITE = hexc("ebebeb", 0.1, 0.2)
CAP_BEIGE = hexc("b8a27a", 0.1, 0.2)
GREY = hexc("8a8d91", 0.3, 0.3)


def model_supermini():
    m = Mesh()
    zb, zt = 2.5, 3.5  # module raised on header spacers
    # Model coords: +y is "up" on the board view, so footprint row y=-7.62 -> model y=+7.62
    for y in (7.62, -7.62):
        m.box(HEADER, -10.16, y - 1.27, 0, 10.16, y + 1.27, zb)
        for i in range(8):
            x = -8.89 + i * 2.54
            m.box(GOLD, x - 0.85, y - 0.85, zt, x + 0.85, y + 0.85, zt + 0.04)
            m.box(GOLD, x - 0.32, y - 0.32, zt, x + 0.32, y + 0.32, zt + 1.2)
    m.box(BLACK_PCB, -11.25, -9, zb, 11.25, 9, zt)
    m.box(METAL, -11.9, -4.47, zt, -4.55, 4.47, zt + 3.16)          # USB-C
    m.box(CHIP, 1.0, -2.5, zt, 6.0, 2.5, zt + 0.85, rot=45)         # ESP32-C3 QFN
    for y in (3.0, -3.0):                                            # BOOT / RST buttons
        m.box(WHITE, -3.8, y - 1.5, zt, -0.8, y + 1.5, zt + 0.8)
        m.box(GREY, -2.9, y - 0.6, zt + 0.8, -1.7, y + 0.6, zt + 1.3)
    m.box(WHITE, 8.6, -1.6, zt, 10.2, 1.6, zt + 1.0)                 # chip antenna
    m.box(CHIP, -3.5, -6.6, zt, -0.6, -5.0, zt + 1.1)                # LDO
    m.box(CHIP, 6.6, 4.4, zt, 8.2, 6.4, zt + 0.6)                    # crystal
    for x, y in [(-0.2, 5.4), (0.9, 5.4), (6.8, -4.6), (7.9, -4.6), (-4.0, 0.0), (6.9, 0.0)]:
        m.box(CAP_BEIGE, x - 0.5, y - 0.25, zt, x + 0.5, y + 0.25, zt + 0.5)
    m.box(hexc("d93a2f", 0.2, 0.4), 3.9, 5.6, zt, 4.9, 6.1, zt + 0.4)  # LED
    return m


# Panel ----------------------------------------------------------------------
PAPER = hexc("e8e6dd", 0.05, 0.1)
INK_BLACK = hexc("1d1d1f", 0.05, 0.1)
INK_RED = hexc("b3262c", 0.05, 0.1)
INK_YELLOW = hexc("e0b40a", 0.05, 0.1)
GLASS = hexc("cfd2d4", 0.4, 0.5)
BORDER = hexc("2b2b2b", 0.2, 0.3)
FPC_AMBER = hexc("c8841f", 0.3, 0.4)
FPC_GOLD = GOLD


def screen_image(w=300, h=400):
    """Draw the sample dashboard screen."""
    img = Image.new("RGB", (w, h), (255, 255, 255))
    d = ImageDraw.Draw(img)
    bold12 = ImageFont.truetype(FONT_BOLD, 23)
    reg9 = ImageFont.truetype(FONT_REG, 17)
    K, R, Y = (0, 0, 0), (255, 0, 0), (255, 255, 0)
    d.rectangle([5, 5, w - 6, h - 6], outline=K, width=2)
    d.text((20, 40), "SMART DASHBOARD", font=bold12, fill=K, anchor="ls")
    d.line([20, 55, w - 20, 55], fill=K, width=2)
    d.text((20, 90), "Weather Info:", font=reg9, fill=K, anchor="ls")
    d.text((40, 125), "24.6 C", font=bold12, fill=R, anchor="ls")
    d.text((20, 180), "Lunar Calendar:", font=reg9, fill=K, anchor="ls")
    d.text((40, 215), "18 / 07 / 2026", font=bold12, fill=Y, anchor="ls")
    d.text((20, h - 25), "System Status: Online", font=reg9, fill=K, anchor="ls")
    # quantise to the panel's 4 colours (no anti-aliasing on e-paper)
    px = img.load()
    out = {}
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            if r > 170 and g > 170 and b < 120:
                out[(x, y)] = "Y"
            elif r > 150 and g < 110 and b < 110:
                out[(x, y)] = "R"
            elif r + g + b < 330:
                out[(x, y)] = "K"
    return out, w, h


def rects_from_pixels(pixels, w, h):
    """Merge same-colour pixels into rectangles: row runs, then stack equal runs."""
    runs = {}
    for y in range(h):
        x = 0
        while x < w:
            c = pixels.get((x, y))
            if c is None:
                x += 1
                continue
            x0 = x
            while x < w and pixels.get((x, y)) == c:
                x += 1
            runs.setdefault((x0, x, c), []).append(y)
    rects = []
    for (x0, x1, c), ys in runs.items():
        start = prev = ys[0]
        for y in ys[1:] + [None]:
            if y is not None and y == prev + 1:
                prev = y
                continue
            rects.append((x0, start, x1, prev + 1, c))
            if y is not None:
                start = prev = y
    return rects


def panel_tail_length():
    j3 = next(p for p in PARTS if p[0] == "J3")
    return PANEL_POS[0] - j3[5][0] + 1.2  # ends inside the connector


def model_panel():
    m = Mesh()
    W, H, T = 77.0, 91.0, 1.0
    z0, z1 = -T, 0.0  # top of the panel flush with the PCB top surface
    x0 = 0.0          # origin = left edge centre
    m.box(GLASS, x0, -H / 2, z0, x0 + W, H / 2, z1 - 0.02)
    # active area (portrait 63.6 x 84.8), wider border on the FPC side
    ax0, ax1 = x0 + 10.4, x0 + 10.4 + 63.6
    ay0, ay1 = -42.4, 42.4
    m.box(BORDER, x0 + 0.6, -H / 2 + 0.6, z1 - 0.02, x0 + W - 0.6, H / 2 - 0.6, z1, top_color=BORDER)
    m.quad(PAPER, [(ax0, ay0, z1 + 0.01), (ax1, ay0, z1 + 0.01), (ax1, ay1, z1 + 0.01), (ax0, ay1, z1 + 0.01)])
    pixels, pw, ph = screen_image()
    pitch = 0.212
    colours = {"K": INK_BLACK, "R": INK_RED, "Y": INK_YELLOW}
    zs = z1 + 0.02
    for rx0, ry0, rx1, ry1, c in rects_from_pixels(pixels, pw, ph):
        # image y grows downward; model y grows upward
        X0, X1 = ax0 + rx0 * pitch, ax0 + rx1 * pitch
        Y0, Y1 = ay1 - ry1 * pitch, ay1 - ry0 * pitch
        m.quad(colours[c], [(X0, Y0, zs), (X1, Y0, zs), (X1, Y1, zs), (X0, Y1, zs)])
    # FPC tail: flat out of the panel, then up into the connector slot
    L = panel_tail_length()
    m.slab(FPC_AMBER, (x0 + 2.0, 0, z0 + 0.3), (x0 - 4.0, 0, z0 + 0.3), 16.0, 0.12)
    m.slab(FPC_AMBER, (x0 - 4.0, 0, z0 + 0.3), (x0 - L + 3.0, 0, 0.9), 13.0, 0.12)
    m.slab(FPC_AMBER, (x0 - L + 3.0, 0, 0.9), (x0 - L, 0, 0.9), 12.4, 0.12)
    m.slab(FPC_GOLD, (x0 - L + 2.0, 0, 0.9 + 0.13), (x0 - L, 0, 0.9 + 0.13), 12.0, 0.02)
    return m


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{PROJECT}.kicad_sym").write_text(symbol_lib())
    pretty = OUT / f"{PROJECT}.pretty"
    pretty.mkdir(exist_ok=True)
    (pretty / "ESP32-C3_SuperMini.kicad_mod").write_text(fp_supermini())
    (pretty / "GDEY0420F51_Panel.kicad_mod").write_text(fp_panel())
    d3 = OUT / "3d"
    d3.mkdir(exist_ok=True)
    model_supermini().write(d3 / "ESP32-C3_SuperMini.wrl")
    model_panel().write(d3 / "GDEY0420F51.wrl")
    (OUT / "sym-lib-table").write_text(
        f'(sym_lib_table\n  (lib (name "{PROJECT}")(type "KiCad")(uri "${{KIPRJMOD}}/{PROJECT}.kicad_sym")(options "")(descr "Project symbols"))\n)\n')
    (OUT / "fp-lib-table").write_text(
        f'(fp_lib_table\n  (lib (name "{PROJECT}")(type "KiCad")(uri "${{KIPRJMOD}}/{PROJECT}.pretty")(options "")(descr "Project footprints"))\n)\n')
    print("libraries written to", OUT)


if __name__ == "__main__":
    main()
