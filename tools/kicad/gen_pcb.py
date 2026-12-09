#!/usr/bin/env python3
"""Generate hardware/kicad/epaper-devkit.kicad_pcb from design.py (KiCad pcbnew API).

Steps: place footprints, board outline,
silkscreen, panel 3D footprint -> autoroute with Freerouting -> GND pours -> DRC.

Usage: python3 tools/kicad/gen_pcb.py [--no-route]
Freerouting jar: $FREEROUTING_JAR or ~/.local/share/freerouting/freerouting.jar
"""
import os
import subprocess
import sys
import uuid
from pathlib import Path

import pcbnew

sys.path.insert(0, str(Path(__file__).parent))
import sexpr  # noqa: E402
from sexpr import find, find_all  # noqa: E402
from design import (PROJECT, TITLE, REV, DATE, PARTS, BOARD_W, BOARD_H,  # noqa: E402
                    BOARD_ORIGIN, MOUNT_HOLES, PANEL_POS)

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "hardware" / "kicad"
PCB = OUT / f"{PROJECT}.kicad_pcb"
FPDIR = Path("/usr/share/kicad/footprints")
NS = uuid.UUID("6f1e2b9a-4c3d-4e5f-9a8b-7c6d5e4f3a2b")  # same as gen_sch.py
JAR = Path(os.environ.get("FREEROUTING_JAR", Path.home() / ".local/share/freerouting/freerouting.jar"))
MM = pcbnew.FromMM
MM_UNITS = getattr(pcbnew, "EDA_UNITS_MM", None) or getattr(pcbnew, "EDA_UNITS_MILLIMETRES")  # KiCad 9 / 7
OX, OY = BOARD_ORIGIN


def P(x, y):
    return pcbnew.VECTOR2I(MM(OX + x), MM(OY + y))


def sym_uuid(ref):
    return str(uuid.uuid5(NS, f"sym/{ref}"))


def lib_dir(lib):
    return OUT / f"{PROJECT}.pretty" if lib == PROJECT else FPDIR / f"{lib}.pretty"


MODELS = Path("/usr/share/kicad/3dmodels")


def fix_models(fp):
    """Point library 3D models at files that exist (KiCad 7 footprints name .wrl files
    under ${KICAD6_3DMODEL_DIR}; KiCad 9 ships .step files under ${KICAD9_3DMODEL_DIR})."""
    models = []
    for old in fp.Models():  # Models() yields copies: rebuild and re-add
        m = pcbnew.FP_3DMODEL()
        for attr in ("m_Filename", "m_Offset", "m_Scale", "m_Rotation", "m_Opacity", "m_Show"):
            setattr(m, attr, getattr(old, attr))
        models.append(m)
    for m in models:
        f = m.m_Filename
        if "3DMODEL_DIR}" not in f:
            continue
        rel = f.split("}", 1)[1].lstrip("/")
        for cand in (rel, str(Path(rel).with_suffix(".step")), str(Path(rel).with_suffix(".wrl"))):
            if (MODELS / cand).exists():
                m.m_Filename = "${KICAD9_3DMODEL_DIR}/" + cand
                break
    fp.Models().clear()
    for m in models:
        fp.Add3DModel(m)


def add_line(board, layer, a, b, width=0.1):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(a)
    s.SetEnd(b)
    s.SetLayer(layer)
    s.SetWidth(MM(width))
    board.Add(s)


def add_arc(board, layer, center, start, angle_deg, width=0.1):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_ARC)
    s.SetCenter(center)
    s.SetStart(start)
    s.SetArcAngleAndEnd(pcbnew.EDA_ANGLE(angle_deg, pcbnew.DEGREES_T), True)
    s.SetLayer(layer)
    s.SetWidth(MM(width))
    board.Add(s)


def add_text(board, s, x, y, size=0.8, layer=pcbnew.F_SilkS, bold=False, angle=0):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(s)
    t.SetPosition(P(x, y))
    t.SetLayer(layer)
    t.SetTextSize(pcbnew.VECTOR2I(MM(size), MM(size)))
    t.SetTextThickness(MM(size * (0.2 if bold else 0.15)))
    t.SetTextAngleDegrees(angle)
    if layer == pcbnew.B_SilkS:
        t.SetMirrored(True)
    board.Add(t)


def outline(board):
    r = 1.5
    W, H = BOARD_W, BOARD_H
    E = pcbnew.Edge_Cuts
    add_line(board, E, P(r, 0), P(W - r, 0))
    add_line(board, E, P(W, r), P(W, H - r))
    add_line(board, E, P(W - r, H), P(r, H))
    add_line(board, E, P(0, H - r), P(0, r))
    add_arc(board, E, P(r, r), P(0, r), 90)
    add_arc(board, E, P(W - r, r), P(W - r, 0), 90)
    add_arc(board, E, P(W - r, H - r), P(W, H - r), 90)
    add_arc(board, E, P(r, H - r), P(r, H), 90)


def build(board):
    ds = board.GetDesignSettings()
    ds.SetCopperLayerCount(2)
    ns = ds.m_NetSettings
    nc = ns.GetDefaultNetclass() if hasattr(ns, "GetDefaultNetclass") else ns.m_DefaultNetClass
    nc.SetTrackWidth(MM(0.2))
    nc.SetClearance(MM(0.15))
    nc.SetViaDiameter(MM(0.6))
    nc.SetViaDrill(MM(0.3))

    nets = {}

    def net(name):
        if name not in nets:
            n = pcbnew.NETINFO_ITEM(board, name)
            board.Add(n)
            nets[name] = n
        return nets[name]

    for ref, _lib_id, value, fpid, _sch, (x, y, rot), pinnets in PARTS:
        lib, name = fpid.split(":")
        fp = pcbnew.FootprintLoad(str(lib_dir(lib)), name)
        fp.SetFPID(pcbnew.LIB_ID(lib, name))
        fp.SetReference(ref)
        fp.SetValue(value)
        fp.SetPath(pcbnew.KIID_PATH(f"/{sym_uuid(ref)}"))
        fp.SetPosition(P(x, y))
        fp.SetOrientationDegrees(rot)
        board.Add(fp)
        for pad in fp.Pads():
            n = pinnets.get(pad.GetNumber())
            if pad.GetNumber() == "MP":
                n = "GND"
            if n:
                pad.SetNet(net(n))
        fix_models(fp)
        fp.Value().SetVisible(False)
        small = ref[0] in "RCDLQ" or ref.startswith("TH")
        fp.Reference().SetTextSize(pcbnew.VECTOR2I(MM(0.7 if small else 1.0), MM(0.7 if small else 1.0)))
        fp.Reference().SetTextThickness(MM(0.12 if small else 0.15))
        if small or ref == "U1":
            fp.Reference().SetLayer(pcbnew.F_Fab)  # keep the silkscreen clean
        if ref in ("P1", "J2"):
            fp.Models().clear()  # bare pads, wires are soldered on
            fp.Reference().SetVisible(False)

    for i, (x, y) in enumerate(MOUNT_HOLES, 1):
        fp = pcbnew.FootprintLoad(str(FPDIR / "MountingHole.pretty"), "MountingHole_2.2mm_M2")
        fp.SetFPID(pcbnew.LIB_ID("MountingHole", "MountingHole_2.2mm_M2"))
        fp.SetReference(f"H{i}")
        fp.Reference().SetVisible(False)
        fp.Value().SetVisible(False)
        fp.SetPosition(P(x, y))
        fp.SetAttributes(fp.GetAttributes() | pcbnew.FP_BOARD_ONLY | pcbnew.FP_EXCLUDE_FROM_BOM)
        board.Add(fp)

    panel = pcbnew.FootprintLoad(str(lib_dir(PROJECT)), "GDEY0420F51_Panel")
    panel.SetFPID(pcbnew.LIB_ID(PROJECT, "GDEY0420F51_Panel"))
    panel.SetReference("DS1")
    panel.SetValue("GDEY0420F51")
    panel.SetPosition(P(*PANEL_POS))
    panel.Reference().SetVisible(False)
    panel.Value().SetVisible(False)
    board.Add(panel)

    outline(board)

    # Silkscreen
    for i, s in enumerate(["5V", "GND", "GND", "3V3"]):
        add_text(board, s, 7.5 + i * 2.54, 6.6, 0.8, angle=90)
    for i, s in enumerate(["CLK", "MOSI", "DC", "RST", "BUSY", "CS"]):
        add_text(board, s, 3.8 + i * 2.54, 29.3, 0.8, angle=90)
    add_text(board, "ePaper Driver", 26.0, 33.4, 1.2, bold=True)
    add_text(board, "ESP32-C3 · 4.2in 4-colour", 26.0, 35.0, 0.8)
    add_text(board, "MODE", 41.6, 27.6, 0.8)
    add_text(board, "EPD", 50.6, 14.6, 1.0, angle=90)
    add_text(board, f"v{REV.split()[0]} · public domain", 26.0, 1.8, 0.8, layer=pcbnew.B_SilkS)

    tb = board.GetTitleBlock()
    tb.SetTitle(TITLE)
    tb.SetRevision(REV)
    tb.SetDate(DATE)
    tb.SetCompany("ePaper open hardware (public domain, Unlicense)")
    return nets


def add_gnd_zones(board, nets):
    for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
        z = pcbnew.ZONE(board)
        z.SetLayer(layer)
        z.SetNet(nets["GND"])
        z.SetLocalClearance(MM(0.3))
        z.SetMinThickness(MM(0.25))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        z.SetIsFilled(False)
        z.SetAssignedPriority(0)
        o = z.Outline()
        o.NewOutline()
        for x, y in [(0.3, 0.3), (BOARD_W - 0.3, 0.3), (BOARD_W - 0.3, BOARD_H - 0.3), (0.3, BOARD_H - 0.3)]:
            o.Append(MM(OX + x), MM(OY + y))
        board.Add(z)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())


def autoroute(board):
    if not JAR.exists():
        print("Freerouting not found, skipping routing:", JAR)
        return False
    dsn, ses = OUT / "build" / f"{PROJECT}.dsn", OUT / "build" / f"{PROJECT}.ses"
    dsn.parent.mkdir(exist_ok=True)
    # The panel footprint has no pads and sits off the board: hide it from the router
    panel = board.FindFootprintByReference("DS1")
    board.Remove(panel)
    pcbnew.SaveBoard(str(PCB), board)
    if not pcbnew.ExportSpecctraDSN(board, str(dsn)):
        raise SystemExit("DSN export failed")
    board.Add(panel)
    cmd = ["java", "-jar", str(JAR), "-de", str(dsn), "-do", str(ses), "-mp", "150", "-dct", "0",
           "--gui.enabled=false"]
    print("routing:", " ".join(cmd))
    subprocess.run(cmd, check=True, timeout=900, stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
    import_ses(board, ses)
    return True


def import_ses(board, ses):
    """Add Freerouting's tracks and vias (pcbnew.ImportSpecctraSES only works in the GUI)."""
    tree = sexpr.parse(ses.read_text())
    routes = find(tree, "routes")
    res = find(routes, "resolution")
    scale = {"um": 1e-3, "mm": 1.0, "mil": 0.0254, "inch": 25.4}[res[1]] / float(res[2])
    layers = {"F.Cu": pcbnew.F_Cu, "B.Cu": pcbnew.B_Cu}
    netmap = {board.GetNetInfo().GetNetItem(i).GetNetname(): board.GetNetInfo().GetNetItem(i)
              for i in range(board.GetNetCount())}
    vp = board.GetDesignSettings()

    def pt(x, y):  # DSN: mm-ish units, y axis up
        return pcbnew.VECTOR2I(MM(float(x) * scale), MM(-float(y) * scale))

    tracks = vias = 0
    for n in find_all(find(routes, "network_out"), "net"):
        net = netmap.get(n[1])
        for w in find_all(n, "wire"):
            path = find(w, "path")
            layer, width = layers[path[1]], float(path[2]) * scale
            xy = path[3:]
            pts = [pt(xy[i], xy[i + 1]) for i in range(0, len(xy) - 1, 2)]
            for a, b in zip(pts, pts[1:]):
                t = pcbnew.PCB_TRACK(board)
                t.SetStart(a)
                t.SetEnd(b)
                t.SetWidth(MM(width))
                t.SetLayer(layer)
                t.SetNet(net)
                board.Add(t)
                tracks += 1
        for v in find_all(n, "via"):
            via = pcbnew.PCB_VIA(board)
            via.SetPosition(pt(v[2], v[3]))
            via.SetWidth(MM(0.6))
            via.SetDrill(MM(0.3))
            via.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
            via.SetNet(net)
            board.Add(via)
            vias += 1
    print(f"imported {tracks} track segments, {vias} vias")
    clean_tracks(board)


def clean_tracks(board):
    """Remove duplicate segments and dead-end stubs left by the router."""
    removed = 0
    seen = set()
    for t in list(board.GetTracks()):
        if t.Type() != pcbnew.PCB_TRACE_T:
            continue
        a, b = (t.GetStart().x, t.GetStart().y), (t.GetEnd().x, t.GetEnd().y)
        key = (t.GetLayer(), t.GetNetCode()) + tuple(sorted([a, b]))
        if key in seen or a == b:
            board.Remove(t)
            removed += 1
        else:
            seen.add(key)
    changed = True
    while changed:
        changed = False
        ends = {}
        for t in board.GetTracks():
            if t.Type() == pcbnew.PCB_TRACE_T:
                for p in (t.GetStart(), t.GetEnd()):
                    k = (t.GetLayer(), p.x, p.y)
                    ends[k] = ends.get(k, 0) + 1
        vias = {(v.GetPosition().x, v.GetPosition().y) for v in board.GetTracks() if v.Type() == pcbnew.PCB_VIA_T}
        pads = list(board.GetPads())

        segs = [t for t in board.GetTracks() if t.Type() == pcbnew.PCB_TRACE_T]

        def anchored(t, p):
            layer = t.GetLayer()
            if ends.get((layer, p.x, p.y), 0) > 1 or (p.x, p.y) in vias:
                return True
            if any(pad.IsOnLayer(layer) and pad.HitTest(p) for pad in pads):
                return True
            # T-junction: ends on the body of another segment of the same net
            return any(o is not t and o.GetLayer() == layer and o.GetNetCode() == t.GetNetCode()
                       and o.HitTest(p, 0) for o in segs)

        for t in segs:
            if not (anchored(t, t.GetStart()) and anchored(t, t.GetEnd())):
                board.Remove(t)
                removed += 1
                changed = True
    print(f"cleanup removed {removed} segments")


def drc_errors(board):
    """DRC violations, ignoring library-table warnings (machine setup, not design)."""
    rpt = OUT / "build" / "drc-trial.rpt"
    rpt.parent.mkdir(exist_ok=True)
    pcbnew.WriteDRCReport(board, str(rpt), MM_UNITS, True)
    return [l.split("]")[0][1:] for l in rpt.read_text().splitlines()
            if l.startswith("[") and "lib_footprint_issues" not in l]


def main():
    board = pcbnew.BOARD()
    nets = build(board)
    if "--no-route" not in sys.argv:
        best = None
        for attempt in range(1, 11):
            trial = pcbnew.BOARD()
            build(trial)
            autoroute(trial)
            pcbnew.SaveBoard(str(PCB), trial)
            errs = drc_errors(pcbnew.LoadBoard(str(PCB)))
            print(f"attempt {attempt}: {len(errs)} DRC problems {sorted(set(errs))}")
            if best is None or len(errs) < best[0]:
                best = (len(errs), PCB.read_text())
            if not errs:
                break
        PCB.write_text(best[1])
        board = pcbnew.LoadBoard(str(PCB))
    pcbnew.SaveBoard(str(PCB), board)
    board = pcbnew.LoadBoard(str(PCB))  # zone filling crashes on a never-saved board
    nets = {n: board.FindNet(n) for n in ("GND",)}
    add_gnd_zones(board, nets)
    pcbnew.SaveBoard(str(PCB), board)
    report = OUT / "build" / "drc.rpt"
    report.parent.mkdir(exist_ok=True)
    board = pcbnew.LoadBoard(str(PCB))
    pcbnew.WriteDRCReport(board, str(report), MM_UNITS, True)
    print("wrote", PCB)
    print("DRC report:", report)


if __name__ == "__main__":
    main()
