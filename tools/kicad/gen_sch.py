#!/usr/bin/env python3
"""Generate hardware/kicad/epaper-devkit.kicad_sch from design.py.

Every pin gets a short wire stub ending in a net label (signals) or a power
symbol (VBUS, +3V3, GND); unused pins get a no-connect flag.
"""
import math
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import sexpr  # noqa: E402
from sexpr import Sym, dump, find, find_all  # noqa: E402
from design import (PROJECT, TITLE, REV, DATE, PARTS, FLAGS, POWER_NETS,  # noqa: E402
                    FPC_NAMES)

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "hardware" / "kicad"
SYMDIR = Path("/usr/share/kicad/symbols")
NS = uuid.UUID("6f1e2b9a-4c3d-4e5f-9a8b-7c6d5e4f3a2b")
STUB = 2.54


def uid(*key):
    return str(uuid.uuid5(NS, "/".join(map(str, key))))


ROOT_UUID = uid("root-sheet")

# --------------------------------------------------------------- libraries
_libs = {}


def lib_file(lib):
    if lib not in _libs:
        path = OUT / f"{PROJECT}.kicad_sym" if lib == PROJECT else SYMDIR / f"{lib}.kicad_sym"
        _libs[lib] = sexpr.parse(path.read_text())
    return _libs[lib]


def lib_symbol(lib_id):
    """Return a flattened copy of a library symbol, named 'Lib:Name'."""
    lib, name = lib_id.split(":")
    tree = lib_file(lib)
    sym = next(s for s in find_all(tree, "symbol") if s[1] == name)
    ext = find(sym, "extends")
    if ext:
        parent = lib_symbol(f"{lib}:{ext[1]}")
        pname = ext[1]
        body = []
        for c in parent[2:]:
            if isinstance(c, list) and c[0] == "property":
                continue
            if isinstance(c, list) and c[0] == "symbol":
                c = [c[0], c[1].replace(pname + "_", name + "_", 1)] + c[2:]
            body.append(c)
        props = [c for c in sym[2:] if isinstance(c, list) and c[0] == "property"]
        flags = [c for c in parent[2:] if isinstance(c, list) and c[0] in ("pin_names", "pin_numbers", "in_bom", "on_board", "power")]
        rest = [c for c in body if not (isinstance(c, list) and c[0] in ("pin_names", "pin_numbers", "in_bom", "on_board", "power"))]
        return ["symbol", lib_id] + flags + props + rest
    return ["symbol", lib_id] + sym[2:]


def pins_of(symdef):
    """{number: (x, y, angle)} for unit 1 / common pins."""
    out = {}
    for sub in find_all(symdef, "symbol"):
        for p in find_all(sub, "pin"):
            at = find(p, "at")
            num = find(p, "number")[1]
            out[num] = (float(at[1]), float(at[2]), float(at[3]))
    return out


# --------------------------------------------------------------- geometry
def tf(px, py, X, Y, rot):
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    rx, ry = px * c - py * s, px * s + py * c
    return round(X + rx, 2), round(Y - ry, 2)


def outward(angle, rot):
    a = (angle + 180 + rot) % 360
    return {0: (1, 0), 90: (0, -1), 180: (-1, 0), 270: (0, 1)}[round(a) % 360]


def eff(size=1.27, justify=None, hide=False):
    e = ["effects", ["font", ["size", size, size]]]
    if justify:
        e.append(["justify"] + [Sym(j) for j in justify.split()])
    if hide:
        e.append(Sym("hide"))
    return e


# --------------------------------------------------------------- builders
items = []
lib_ids = set()
pwr_count = [0]


def wire(x1, y1, x2, y2):
    items.append(["wire", ["pts", ["xy", x1, y1], ["xy", x2, y2]],
                  ["stroke", ["width", 0], ["type", Sym("default")]], ["uuid", uid("w", x1, y1, x2, y2)]])


def label(name, x, y, d):
    ang = {(1, 0): 0, (-1, 0): 180, (0, -1): 90, (0, 1): 270}[d]
    just = {0: "left bottom", 180: "right bottom", 90: "left bottom", 270: "right bottom"}[ang]
    items.append(["label", name, ["at", x, y, ang], ["fields_autoplaced"], eff(justify=just),
                  ["uuid", uid("l", name, x, y)]])


def no_connect(x, y):
    items.append(["no_connect", ["at", x, y], ["uuid", uid("nc", x, y)]])


def text(s, x, y, size=1.27, bold=False):
    e = ["effects", ["font", ["size", size, size]] + ([Sym("bold")] if bold else []),
         ["justify", Sym("left"), Sym("bottom")]]
    items.append(["text", s, ["at", x, y, 0], e, ["uuid", uid("t", s, x, y)]])


def place(ref, lib_id, value, footprint, x, y, rot, hide_ref=False, props_at=None, in_bom=True, dx=0):
    sd = lib_symbol(lib_id)
    lib_ids.add(lib_id)
    pins = pins_of(sd)
    off = 3.81 if lib_id in ("Device:C", "Device:Thermistor_NTC") else 2.54
    ry, vy = props_at or (y - off, y + off)
    fa = 90 if rot in (90, 270) else 0  # field angles are relative to the symbol
    node = ["symbol", ["lib_id", lib_id], ["at", x, y, rot], ["unit", 1],
            ["in_bom", Sym("yes" if in_bom else "no")], ["on_board", Sym("yes" if in_bom else "no")],
            ["dnp", Sym("no")], ["uuid", uid("sym", ref)],
            ["property", "Reference", ref, ["at", x + dx, ry, fa], eff(hide=hide_ref, justify="left" if dx else None)],
            ["property", "Value", value, ["at", x + dx, vy, fa], eff(justify="left" if dx else None)],
            ["property", "Footprint", footprint, ["at", x, y, 0], eff(hide=True)],
            ["property", "Datasheet", "~", ["at", x, y, 0], eff(hide=True)]]
    for num in sorted(pins, key=lambda n: (len(n), n)):
        node.append(["pin", num, ["uuid", uid("pin", ref, num)]])
    node.append(["instances", ["project", PROJECT, ["path", "/" + ROOT_UUID, ["reference", ref], ["unit", 1]]]])
    items.append(node)
    return pins


def power_port(net, x, y, d):
    """Power symbol whose pin sits at (x, y), body pointing in direction d."""
    pwr_count[0] += 1
    ref = f"#PWR{pwr_count[0]:03d}"
    deg = {(1, 0): 0, (0, -1): 90, (-1, 0): 180, (0, 1): 270}[d]
    if net == "GND":
        rot = (deg - 270) % 360
        tx, ty = x + 3.0 * d[0], y + 3.8 * d[1] + (0 if d[1] else 0)
    else:
        rot = (deg - 90) % 360
        tx, ty = x + 3.0 * d[0], y + 3.8 * d[1]
    lib_id = f"power:{net}"
    place(ref, lib_id, net, "", x, y, rot, hide_ref=True, props_at=(y, ty), in_bom=False)
    # move Value text next to the symbol body
    items[-1][9][3] = ["at", round(tx, 2), round(ty, 2), 0]


STACKED = {"U1", "P1", "J3"}  # pins 2.54 mm apart: power symbols would overlap, use labels


def connect(pin_xy, d, net, ref=""):
    x, y = pin_xy
    if net is None:
        no_connect(x, y)
        return
    ex, ey = round(x + d[0] * STUB, 2), round(y + d[1] * STUB, 2)
    wire(x, y, ex, ey)
    if net in POWER_NETS and ref not in STACKED:
        power_port(net, ex, ey, d)
    else:
        label(net, ex, ey, d)


# --------------------------------------------------------------- content
def build():
    for ref, lib_id, value, fp, (x, y, rot), _pcb, nets in PARTS:
        props, dx = {
            "U1": ((y - 13.97, y + 13.97), 0),
            "J3": ((y - 30.48, y + 33.02), 0),
            "P1": ((y - 5.08, y + 7.62), 0),
            "J2": ((y - 7.62, y + 10.16), 0),
            "Q1": ((y - 1.27, y + 1.27), 5.08),
        }.get(ref, (None, 0))
        pins = place(ref, lib_id, value, fp, x, y, rot, props_at=props, dx=dx)
        for num, (px, py, pa) in pins.items():
            connect(tf(px, py, x, y, rot), outward(pa, rot), nets.get(num), ref)
        if ref == "J3":  # panel pin names next to the connector
            for num, (px, py, pa) in pins.items():
                cx, cy = tf(px, py, x, y, rot)
                text(FPC_NAMES[num], cx + 8.0, cy + 0.6, 1.0)

    for ref, net, (x, y) in FLAGS:
        place(ref, "power:PWR_FLAG", "PWR_FLAG", "", x, y, 0, hide_ref=True,
              props_at=(y - 6.35, y - 5.08), in_bom=False)
        wire(x, y, x, y + STUB)
        power_port(net, x, y + STUB, (0, 1) if net == "GND" else (0, 1))

    # Section titles and notes
    text("ESP32-C3 Super Mini", 78.74, 55.88, 2.0, True)
    text("Power pads (P1)", 20.32, 40.64, 2.0, True)
    text("Power flags", 17.78, 22.86, 1.5, True)
    text("SPI out header (J2): drive the panel from another MCU", 160.02, 40.64, 2.0, True)
    text("Battery sense: V(GPIO1) = VBUS / 2", 25.4, 96.52, 2.0, True)
    text("Temperature: NTC 100k B3950 divider", 25.4, 124.46, 2.0, True)
    text("Mode button (pressed = LOW)", 25.4, 152.4, 2.0, True)
    text("E-paper booster", 220.98, 93.98, 2.0, True)
    text("Panel decoupling", 274.32, 93.98, 2.0, True)
    text("E-paper FPC 24-pin 0.5 mm (J3)", 325.12, 93.98, 2.0, True)
    notes = [
        "NOTES",
        "1. P1 = 4 power pads (5V, GND, GND, 3V3). J2 = 6-pin SPI out header.",
        "2. Booster circuit and FPC wiring follow the standard 24-pin e-paper reference circuit.",
        "3. GPIO3 is not used.",
        "4. BS1 = GND selects 4-wire SPI. Panel: Good Display GDEY0420F51, 4.2in, 400x300, black/white/red/yellow.",
        "5. VBUS is shared by USB 5 V and the power pads: check before connecting a battery while USB is plugged in.",
    ]
    for i, line in enumerate(notes):
        text(line, 25.4, 200.66 + i * 3.81, 1.5 if i == 0 else 1.27, i == 0)


def write():
    build()
    lib_symbols = ["lib_symbols"] + [lib_symbol(l) for l in sorted(lib_ids)]
    sch = ["kicad_sch", ["version", 20230121], ["generator", Sym("eeschema")],
           ["uuid", ROOT_UUID], ["paper", "A3"],
           ["title_block", ["title", TITLE], ["date", DATE], ["rev", REV],
            ["company", "ePaper open hardware (public domain, Unlicense)"],
            ["comment", 1, "Generated by tools/kicad/gen_sch.py"]],
           lib_symbols] + items + [["sheet_instances", ["path", "/", ["page", "1"]]]]
    path = OUT / f"{PROJECT}.kicad_sch"
    path.write_text(dump(sch) + "\n")
    print("wrote", path)


if __name__ == "__main__":
    write()
