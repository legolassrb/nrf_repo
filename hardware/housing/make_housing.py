"""Initial housing designs for Dewly (rev A draft), parametric CadQuery.

    python3 hardware/housing/make_housing.py

Writes STEP and STL per part into step/ and stl/, and labelled renders
(PNG) into renders/. All sizes in mm. The model is a first layout for
fit and size: no draft angles, ribs or snap details yet.
"""
import math
import os

import cadquery as cq
import cairocffi as cairo
import numpy as np

OUT = os.path.dirname(os.path.abspath(__file__))
for sub in ("step", "stl", "renders"):
    os.makedirs(os.path.join(OUT, sub), exist_ok=True)

# Colours: Dewly brand on ASA
SHELL = (0.93, 0.95, 0.93)      # light grey-green ASA
LID = (0.17, 0.48, 0.29)        # Leaf green
ACCENT = (0.18, 0.61, 0.75)     # Water blue
PRINT = (0.96, 0.98, 0.97)      # white pad print on the Leaf lid
DAWN = (1.00, 0.71, 0.36)       # probe body, Dawn #FFB45C family
TILE = (0.98, 0.98, 0.96)
DARK = (0.16, 0.20, 0.21)
STOPRED = (0.70, 0.15, 0.12)
METAL = (0.70, 0.72, 0.73)
PCB = (0.10, 0.36, 0.22)
CELL = (0.85, 0.55, 0.15)
WALL = 2.5


def box(x, y, z, r=4.0):
    b = cq.Workplane("XY").box(x, y, z, centered=(True, True, False))
    return b.edges("|Z").fillet(r)


def shell(x, y, z, r=4.0, wall=WALL):
    """Open-front box: depth along Y, front face (−Y) open."""
    outer = box(x, y, z, r)
    inner = (cq.Workplane("XY").box(x - 2 * wall, y, z - 2 * wall, centered=(True, True, False))
             .translate((0, -wall, wall)).edges("|Z").fillet(max(r - wall, 0.5)))
    return outer.cut(inner)


def cyl_y(d, length, x, y, z):
    """Cylinder along Y starting at y."""
    return cq.Workplane("XZ").circle(d / 2).extrude(-length).translate((x, y, z))


def cyl_x(d, length, x, y, z):
    return cq.Workplane("YZ").circle(d / 2).extrude(length).translate((x, y, z))


def cyl_z(d, length, x, y, z):
    return cq.Workplane("XY").circle(d / 2).extrude(length).translate((x, y, z))


def _font():
    """Gabarito if installed (brand headline font, OFL), else the default font."""
    try:
        import subprocess
        p = subprocess.run(["fc-match", "-f", "%{file}", "Gabarito"], capture_output=True, text=True).stdout
        return p if "abarito" in p else None
    except OSError:
        return None


FONT = _font()


def print_text(txt, size, x, y, z, halign="center"):
    """Pad-print stand-in: 0.3 mm raised text on a front face at y (facing -Y), baseline centred at x, z."""
    kw = {"fontPath": FONT} if FONT else {}
    t = cq.Workplane("XZ").text(txt, size, 0.3, halign=halign, valign="center", **kw)
    return t.translate((x, y, z))


def drop_mark(h, x, y, z):
    """Small mark outline: a drop, point up, h mm high, 0.3 mm proud of the face at y."""
    r0 = h * 0.33
    d = (cq.Workplane("XZ").circle(r0).extrude(0.3)
         .union(cq.Workplane("XZ").polyline([(-r0 * 0.94, r0 * 0.34), (r0 * 0.94, r0 * 0.34), (0, h - r0)]).close().extrude(0.3)))
    return d.translate((x, y, z - h / 2 + r0))


# ------------------------------------------------------------------ node
def node():
    W, D, H = 72.0, 46.0, 130.0          # width (X), depth (Y), height (Z)
    split = 40.0                         # battery bay height
    parts = {}
    body = shell(W, D, H)
    wall = cq.Workplane("XY").box(W - 2 * WALL, D - WALL, WALL, centered=(True, True, False)).translate((0, -WALL / 2, split))
    body = body.union(wall)
    # side entries: two M8 sockets (left), M12 gland + vent (right)
    for z in (58, 80):
        body = body.union(cyl_x(14, 6, -W / 2 - 5, 0, z)).cut(cyl_x(8.2, 12, -W / 2 - 6, 0, z))
    body = body.union(cyl_x(18, 6, W / 2 - 1, 0, 58)).cut(cyl_x(12.2, 12, W / 2 - 4, 0, 58))
    body = body.union(cyl_x(12, 3, W / 2 - 1, 0, 84)).cut(cyl_x(6, 8, W / 2 - 4, 0, 84))
    # stake clamps on the back (+Y): two C-clips for a 20 mm stake
    for z in (16, 104):
        clip = cyl_z(28, 14, 0, D / 2 + 12, z).cut(cyl_z(20.5, 16, 0, D / 2 + 12, z - 1))
        clip = clip.cut(cq.Workplane("XY").box(12, 20, 20).translate((0, D / 2 + 24, z + 7)))
        web = cq.Workplane("XY").box(16, 6, 14, centered=(True, True, False)).translate((0, D / 2 + 2, z))
        body = body.union(clip).union(web)
    parts["node_body"] = (body, SHELL)

    # main lid (electronics), factory sealed, 4 screws
    lh = H - split - WALL
    lid = (cq.Workplane("XY").box(W, 3.0, lh, centered=(True, True, False)).edges("|Y").fillet(3.5)
           .translate((0, -D / 2 - 1.5, split + WALL)))
    # number tile window, button, light pipe
    lid = lid.cut(cq.Workplane("XY").box(16, 1.2, 16).translate((-W / 2 + 15, -D / 2 - 2.6, split + 60)))
    lid = lid.cut(cyl_y(12, 1.2, 0, -D / 2 - 3.0, split + 24))
    for sx in (-1, 1):
        for sz in (split + 8, H - 8):
            lid = lid.cut(cyl_y(3.4, 4, sx * (W / 2 - 6), -D / 2 - 3.0 + 4, sz))
    parts["node_lid"] = (lid, LID)
    fy = -D / 2 - 3.0                    # front face of the lid
    parts["node_button"] = (cyl_y(10, 2.0, 0, fy - 0.6, split + 24), DARK)
    parts["node_lightpipe"] = (cyl_y(3, 1.4, 14, fy - 0.8, split + 24), (0.95, 0.95, 0.85))
    logo = drop_mark(12, -W / 2 + 13, fy, H - 14).union(print_text("dewly", 9, -W / 2 + 21, fy, H - 14, "left"))
    logo = logo.union(print_text("node", 6, 16, fy, H - 14.6, "left"))
    logo = logo.union(print_text("Press: measure", 3.2, 0, fy, split + 14)).union(print_text("Hold: pair", 3.2, 0, fy, split + 9))
    parts["node_logo"] = (logo, PRINT)
    parts["node_tile"] = (cq.Workplane("XY").box(14, 1.0, 14).translate((-W / 2 + 15, -D / 2 - 2.4, split + 60)), TILE)
    parts["node_number"] = (print_text("1", 10, -W / 2 + 15, -D / 2 - 2.9, split + 60), LID)

    # battery lid: user door, one captive thumb screw, O-ring
    blid = (cq.Workplane("XY").box(W, 3.0, split, centered=(True, True, False)).edges("|Y").fillet(3.5)
            .translate((0, -D / 2 - 1.5, 0)))
    blid = blid.union(cyl_y(16, 4, 0, -D / 2 - 7.0, split / 2)).cut(cq.Workplane("XY").box(12, 3, 2.5).translate((0, -D / 2 - 6.5, split / 2)))
    parts["node_battery_door"] = (blid, (0.85, 0.89, 0.86))
    # cells and PCB (for fit only)
    cells = [cq.Workplane("YZ").circle(7.25).extrude(50.5).translate((-25.25, -2, z)) for z in (12.0, 28.0)]
    parts["node_cells"] = (cells[0].union(cells[1]), CELL)
    pcb = cq.Workplane("XY").box(50, 1.6, 80, centered=(True, True, False)).translate((0, 6, split + 6))
    mod = cq.Workplane("XY").box(10.5, 2.2, 15.5, centered=(True, True, False)).translate((0, 4.0, split + 6 + 80 - 15.5))
    caps = None
    for i in range(4):
        c = cyl_y(10, 13, -15 + i * 10, 7.6, split + 18)
        caps = c if caps is None else caps.union(c)
    parts["node_pcb"] = (pcb, PCB)
    parts["node_module"] = (mod, METAL)
    parts["node_reserve"] = (caps, (0.15, 0.25, 0.55))
    anchors = {
        "Main lid, factory sealed (4 × M3 stainless)": (W / 2 - 6, -D / 2 - 3, H - 8),
        "Button: press to measure and report, hold to pair": (0, -D / 2 - 3, split + 24),
        "Bi-colour light": (14, -D / 2 - 3, split + 24),
        "Small mark and wordmark, white pad print": (-W / 2 + 13, -D / 2 - 3, H - 14),
        "Bed number tile, 1 to 16 (M on the main valve)": (-W / 2 + 15, -D / 2 - 3, split + 60),
        "Battery door: 1 thumb screw, O-ring": (0, -D / 2 - 7, split / 2),
        "M8 sockets: stake (top), flow (bottom)": (-W / 2 - 5, 0, 70),
        "Antenna end: no metal, 30 cm above ground": (0, 0, H),
    }
    back = {
        "Valve cable gland M12": (W / 2 + 5, 0, 58),
        "PTFE vent membrane": (W / 2 + 2, 0, 84),
        "Clips for a 20 mm stake": (0, D / 2 + 24, 110),
        "Second clip, low": (0, D / 2 + 24, 22),
    }
    anchors["_back"] = back
    return parts, anchors, (W, D, H)


# ------------------------------------------------------------------ hub
def hub():
    W, D, H = 150.0, 56.0, 118.0
    parts = {}
    body = shell(W, D, H, r=6)
    # wall ears top and bottom
    for z, sz in ((H - 2, 1), (2, -1)):
        ear = cq.Workplane("XY").box(30, 4, 16).edges("|Y").fillet(5).translate((0, D / 2 - 2, z + sz * 8))
        ear = ear.cut(cyl_y(5.5, 10, 0, D / 2 - 8, z + sz * 9))
        body = body.union(ear)
    # rain hood
    hood = cq.Workplane("XY").box(W + 12, D + 14, 3).edges("|Z").fillet(6).translate((0, -6, H + 1.5))
    body = body.union(hood)
    # RP-SMA bulkhead boss on top, gland + vent below
    body = body.union(cyl_z(14, 4, W / 2 - 20, 0, H + 3))
    body = body.union(cyl_z(22, 6, -30, 0, -6)).cut(cyl_z(16.2, 10, -30, 0, -8))
    body = body.union(cyl_z(12, 3, 20, 0, -3)).cut(cyl_z(6, 6, 20, 0, -5))
    parts["hub_body"] = (body, SHELL)
    lid = (cq.Workplane("XY").box(W, 3.0, H, centered=(True, True, False)).edges("|Y").fillet(5.5)
           .translate((0, -D / 2 - 1.5, 0)))
    parts["hub_lid"] = (lid, LID)
    fy = -D / 2 - 3.0
    logo = drop_mark(16, -W / 2 + 16, fy, H - 20).union(print_text("dewly", 13, -W / 2 + 27, fy, H - 20, "left"))
    logo = logo.union(print_text("hub", 8.5, -W / 2 + 70, fy, H - 21, "left"))
    logo = logo.union(print_text("Wi-Fi", 3.6, 24, fy, 90)).union(print_text("Nodes", 3.6, 50, fy, 90))
    logo = logo.union(print_text("Hold: pair", 3.6, -30, fy, 76)).union(print_text("Stop all", 4.5, 40, fy, 22))
    parts["hub_logo"] = (logo, PRINT)
    # STOP ALL button with guard ring
    ring = cyl_y(40, 10, 40, -D / 2 - 13.0, 46).cut(cyl_y(30, 12, 40, -D / 2 - 14.0, 46))
    ring = ring.cut(cq.Workplane("XY").box(14, 20, 12).translate((40, -D / 2 - 10, 46 - 16)))
    parts["hub_guard"] = (ring, (0.85, 0.89, 0.86))
    parts["hub_stop"] = (cyl_y(24, 6, 40, -D / 2 - 9.0, 46), STOPRED)
    parts["hub_pair"] = (cyl_y(8, 2, -30, -D / 2 - 5.0, 84), DARK)
    parts["hub_led"] = (cyl_y(5, 1.5, 24, -D / 2 - 4.5, 98).union(cyl_y(5, 1.5, 50, -D / 2 - 4.5, 98)), (0.55, 0.85, 0.45))
    # antenna
    ant = cyl_z(9, 22, W / 2 - 20, 0, H + 7).union(cyl_z(12, 105, W / 2 - 20, 0, H + 29))
    parts["hub_antenna"] = (ant.edges(">Z").fillet(4), DARK)
    # gland nut and cable
    parts["hub_gland"] = (cyl_z(20, 12, -30, 0, -18), DARK)
    parts["hub_cable"] = (cyl_z(6, 40, -30, 0, -58), (0.1, 0.1, 0.1))
    # boards
    parts["hub_pcb"] = (cq.Workplane("XY").box(100, 1.6, 70, centered=(True, True, False)).translate((0, 8, 22)), PCB)
    anchors = {
        "Rain hood": (-W / 2, -D / 2 - 12, H + 3),
        "BLE dipole, RP-SMA, IP67": (W / 2 - 20, 0, H + 120),
        "STOP ALL, red, guarded (G2)": (40, -D / 2 - 9, 46),
        "Pair button, hold 3 s": (-30, -D / 2 - 5, 84),
        "Two status lights: Wi-Fi, Nodes": (37, -D / 2 - 4.5, 98),
        "Small mark and wordmark, white pad print": (-W / 2 + 16, -D / 2 - 3, H - 20),
        "Lid, 4 × M4 stainless, gasket": (-W / 2 + 6, -D / 2 - 3, 8),
        "M16 gland: 5 V cable only": (-30, 0, -18),
        "PTFE vent (underside)": (20, -D / 2, 0),
        "Wall ears, 2 × M5": (0, D / 2, H + 14),
    }
    return parts, anchors, (W, D, H)


# ------------------------------------------------------------------ probe
def probe():
    """Hand-held soil probe (rev A, owner 29 Dec): between the first compact box and the T-handle.

    A grip body you hold in one hand and push from the palm cap, the sensor clamped
    straight below it. Cells in the body behind their own door.
    """
    parts = {}
    SW, ST, SL = 45.0, 15.0, 127.0        # DFRobot SEN0604 envelope, wiki: 127 x 45 x 15 mm, pins included
    PIN = 70.0                            # pin length, placeholder until the drawing is checked
    SB = SL - PIN                         # sensor body above the pins
    W, D, H = 62.0, 38.0, 150.0           # grip body
    z0 = PIN + SB - 22                    # body bottom: the collar holds 22 mm of the sensor body
    body = box(W, D, H, r=12).translate((0, 0, z0))
    for sx in (-1, 1):                    # finger grip: shallow waist on both sides
        body = body.cut(cyl_y(80, D + 2, sx * (W / 2 + 37), D / 2 + 1, z0 + 95))
    parts["probe_body"] = (body, DAWN)
    # palm cap: soft dark pad, takes the push
    cap = box(W - 4, D - 2, 14, r=11).translate((0, 0, z0 + H)).edges(">Z").fillet(5)
    parts["probe_cap"] = (cap, DARK)
    # collar and sensor
    collar = box(SW + 12, ST + 12, 24, r=5).translate((0, 0, z0 - 20))
    parts["probe_collar"] = (collar, DARK)
    parts["probe_sensor"] = (box(SW, ST, SB, r=3).translate((0, 0, PIN)), (0.12, 0.13, 0.14))
    pins = None
    for x in (-14, 0, 14):
        p = cyl_z(4, PIN, x, 0, 0).union(cq.Workplane("XY").circle(2).workplane(offset=-6).circle(0.4).loft().translate((x, 0, 0)))
        pins = p if pins is None else pins.union(p)
    parts["probe_pins"] = (pins, METAL)
    # front: mark, wordmark, button, light, label
    fy = -D / 2
    top = z0 + H - 18
    logo = drop_mark(11, -W / 2 + 12, fy, top).union(print_text("dewly", 8.5, -W / 2 + 19, fy, top, "left"))
    logo = logo.union(print_text("probe", 7, 0, fy, top - 15))
    logo = logo.union(print_text("Press: measure", 3.2, 0, fy, z0 + 26)).union(print_text("Hold: pair", 3.2, 0, fy, z0 + 21))
    parts["probe_logo"] = (logo, DARK)
    parts["probe_button"] = (cyl_y(12, 2.0, 0, fy - 0.6, z0 + 42), DARK)
    parts["probe_led"] = (cyl_y(3, 1.4, 15, fy - 0.8, z0 + 42), (0.95, 0.95, 0.85))
    # battery door on the back, one thumb screw
    door = cq.Workplane("XY").box(40, 2.0, 66).edges("|Y").fillet(6).translate((0, D / 2 + 1, z0 + 60))
    parts["probe_door"] = (door.union(cyl_y(14, 3, 0, D / 2 + 5, z0 + 60)), (0.95, 0.62, 0.28))
    anchors = {
        "Palm cap: push here, soft pad": (0, 0, z0 + H + 14),
        "Small mark and wordmark, Night print": (-W / 2 + 12, fy, top),
        "Grip with a waist on both sides, one hand": (W / 2 - 3, 0, z0 + 95),
        "Button: press to measure, hold to pair": (0, fy, z0 + 42),
        "Collar: body takes the push, not the sensor": (SW / 2 + 6, 0, z0 - 8),
        "DFRobot SEN0604, 127 × 45 × 15 mm": (SW / 2, 0, PIN + 15),
        "Steel pins (count and length: check drawing)": (14, 0, 20),
    }
    back = {"Battery door: 2 × AA, thumb screw, O-ring": (0, D / 2 + 5, z0 + 60)}
    anchors["_back"] = back
    return parts, anchors, (W, D, z0 + H + 14)


# ------------------------------------------------------------------ stake
def stake():
    parts = {}
    blade = cq.Workplane("XY").box(22, 6, 150, centered=(True, True, False)).edges("|Z").fillet(2)
    tip = cq.Workplane("XZ").polyline([(-11, 0), (11, 0), (0, -25)]).close().extrude(3).translate((0, 1.5, 0))
    parts["stake_blade"] = (blade.union(tip), PCB)
    head = box(30, 22, 34, r=5).translate((0, 0, 150))
    parts["stake_head"] = (head, SHELL)
    parts["stake_label"] = (print_text("S1", 9, 0, -11, 167), LID)
    parts["stake_m8"] = (cyl_z(10, 14, 0, 0, 184), METAL)
    parts["stake_cable"] = (cyl_z(5, 30, 0, 0, 198), (0.1, 0.1, 0.1))
    parts["stake_line"] = (cq.Workplane("XY").box(24, 7, 2, centered=(True, True, False)).translate((0, 0, 100)), ACCENT)
    anchors = {
        "M8 plug, 1 m cable to the node": (0, 0, 205),
        "Sealed head, potted, bed number S1": (15, 0, 168),
        "Soil line: push in to here": (12, 0, 101),
        "Capacitive electrode, coated PCB, 150 mm": (11, 0, 50),
    }
    return parts, anchors, (30, 22, 220)


# ------------------------------------------------------------------ renderer
def tess(shape, tol=0.3):
    sh = shape.val() if hasattr(shape, "val") else shape
    verts, tris = sh.tessellate(tol, 0.3)
    v = np.array([(p.x, p.y, p.z) for p in verts])
    return v, np.array(tris)


def render(parts, anchors, fn, title, sub, az=-35.0, el=22.0, size=(1600, 1200), explode=None, scale=None):
    azr, elr = math.radians(az), math.radians(el)
    # view: rotate about Z by az, then tilt by el; camera looks along +Y' toward the scene
    Rz = np.array([[math.cos(azr), -math.sin(azr), 0], [math.sin(azr), math.cos(azr), 0], [0, 0, 1]])
    Rx = np.array([[1, 0, 0], [0, math.cos(elr), -math.sin(elr)], [0, math.sin(elr), math.cos(elr)]])
    R = Rx @ Rz
    LV = np.array([-0.45, -0.85, 0.5])
    LV /= np.linalg.norm(LV)
    polys = []
    allpts = []
    for name, (shape, col) in parts.items():
        off = np.array(explode.get(name, (0, 0, 0))) if explode else np.zeros(3)
        bias = -4.0 if any(k in name for k in ("logo", "button", "lightpipe", "led", "stop", "pair", "tile", "number", "label")) else 0.0
        v, t = tess(shape)
        v = v + off
        pv = v @ R.T
        allpts.append(pv)
        for tri in t:
            a, b, c = pv[tri[0]], pv[tri[1]], pv[tri[2]]
            n = np.cross(b - a, c - a)
            ln = np.linalg.norm(n)
            if ln < 1e-9:
                continue
            n /= ln
            if n[1] > 0:          # facing away from the camera (camera at −Y')
                continue
            lam = 0.42 + 0.58 * max(0.0, float(np.dot(n, LV)))
            depth = (a[1] + b[1] + c[1]) / 3 + bias
            polys.append((depth, (a, b, c), tuple(min(1, ch * lam) for ch in col)))
    pts = np.vstack(allpts)
    xmin, xmax = pts[:, 0].min(), pts[:, 0].max()
    zmin, zmax = pts[:, 2].min(), pts[:, 2].max()
    Wp, Hp = size
    margin_l, margin_r, margin_t, margin_b = 120, 560, 150, 80
    s = scale or min((Wp - margin_l - margin_r) / (xmax - xmin), (Hp - margin_t - margin_b) / (zmax - zmin))
    ox = margin_l + ((Wp - margin_l - margin_r) - (xmax - xmin) * s) / 2 - xmin * s
    oz = margin_t + ((Hp - margin_t - margin_b) - (zmax - zmin) * s) / 2 + zmax * s

    def P(p):
        return ox + p[0] * s, oz - p[2] * s

    # z-buffer rasteriser, 2× supersampled
    SS = 2
    Wb, Hb = Wp * SS, Hp * SS
    zbuf = np.full((Hb, Wb), np.inf)
    img = np.empty((Hb, Wb, 3))
    img[:] = (0.953, 0.973, 0.961)
    for _, tri, col in polys:
        xs = np.array([(ox + q[0] * s) * SS for q in tri])
        ys = np.array([(oz - q[2] * s) * SS for q in tri])
        zs = np.array([q[1] for q in tri])
        x0, x1 = max(int(xs.min()), 0), min(int(xs.max()) + 1, Wb - 1)
        y0, y1 = max(int(ys.min()), 0), min(int(ys.max()) + 1, Hb - 1)
        if x1 < x0 or y1 < y0:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        d = (ys[1] - ys[2]) * (xs[0] - xs[2]) + (xs[2] - xs[1]) * (ys[0] - ys[2])
        if abs(d) < 1e-9:
            continue
        l0 = ((ys[1] - ys[2]) * (gx - xs[2]) + (xs[2] - xs[1]) * (gy - ys[2])) / d
        l1 = ((ys[2] - ys[0]) * (gx - xs[2]) + (xs[0] - xs[2]) * (gy - ys[2])) / d
        l2 = 1 - l0 - l1
        m = (l0 >= -1e-6) & (l1 >= -1e-6) & (l2 >= -1e-6)
        if not m.any():
            continue
        z = l0 * zs[0] + l1 * zs[1] + l2 * zs[2]
        zsub = zbuf[y0:y1 + 1, x0:x1 + 1]
        upd = m & (z < zsub)
        zsub[upd] = z[upd]
        img[y0:y1 + 1, x0:x1 + 1][upd] = col
    zf = np.where(np.isinf(zbuf), 1e4, zbuf)
    edge = np.zeros((Hb, Wb), bool)
    edge[:, 1:] |= np.abs(np.diff(zf, axis=1)) > 3.0
    edge[1:, :] |= np.abs(np.diff(zf, axis=0)) > 3.0
    img[edge] = img[edge] * 0.35
    small = img.reshape(Hp, SS, Wp, SS, 3).mean(axis=(1, 3))
    arr = np.zeros((Hp, Wp, 4), dtype=np.uint8)
    arr[..., 0] = (small[..., 2] * 255).astype(np.uint8)
    arr[..., 1] = (small[..., 1] * 255).astype(np.uint8)
    arr[..., 2] = (small[..., 0] * 255).astype(np.uint8)
    arr[..., 3] = 255
    buf = bytearray(arr.tobytes())
    surf = cairo.ImageSurface.create_for_data(buf, cairo.FORMAT_ARGB32, Wp, Hp, Wp * 4)
    cr = cairo.Context(surf)
    # titles
    cr.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(38)
    cr.set_source_rgb(0.063, 0.161, 0.169)
    cr.move_to(60, 70)
    cr.show_text(title)
    cr.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    cr.set_font_size(20)
    cr.set_source_rgb(0.30, 0.39, 0.38)
    cr.move_to(60, 104)
    cr.show_text(sub)
    # callouts on the right, sorted by height
    items = []
    for label, p3 in anchors.items():
        p = np.array(p3) @ R.T
        items.append((P(p), label))
    items.sort(key=lambda it: it[0][1])
    n = len(items)
    top, bottom = margin_t + 10, Hp - margin_b - 10
    lx = Wp - margin_r + 60
    for i, ((px, py), label) in enumerate(items):
        ty = top + (bottom - top) * (i + 0.5) / n
        cr.set_source_rgb(0.17, 0.48, 0.29)
        cr.arc(px, py, 5, 0, 2 * math.pi)
        cr.fill()
        cr.set_line_width(1.6)
        cr.move_to(px, py)
        cr.line_to(lx - 30, ty)
        cr.line_to(lx - 8, ty)
        cr.stroke()
        cr.set_source_rgb(0.063, 0.161, 0.169)
        cr.set_font_size(20)
        cr.move_to(lx, ty + 7)
        cr.show_text(label)
    surf.write_to_png(os.path.join(OUT, "renders", fn))


def export(parts, prefix):
    asm = cq.Assembly()
    for name, (shape, col) in parts.items():
        asm.add(shape, name=name, color=cq.Color(*col))
        cq.exporters.export(shape, os.path.join(OUT, "stl", f"{name}.stl"), tolerance=0.2, angularTolerance=0.3)
    asm.save(os.path.join(OUT, "step", f"{prefix}.step"))


def main():
    p, a, (W, D, H) = node()
    export(p, "dewly-node")
    back = a.pop("_back")
    render(p, back, "node-back.png", "Zone node housing · rear", "Stake clips, valve gland and vent on the far side", az=-145, el=20)
    render(p, a, "node.png", "Zone node housing · DWL-NODE", f"{W:.0f} × {D:.0f} × {H:.0f} mm · ASA, IP66 target · two sealed chambers", az=35)
    ex = {"node_lid": (0, -60, 0), "node_button": (0, -64, 0), "node_lightpipe": (0, -64, 0), "node_logo": (0, -61, 0), "node_tile": (0, -61, 0), "node_number": (0, -61, 0),
          "node_battery_door": (0, -60, 0), "node_cells": (0, -30, 0), "node_pcb": (0, -28, 0),
          "node_module": (0, -30, 0), "node_reserve": (0, -30, 0)}
    exa = {"Main lid": (W / 2 - 6, -D / 2 - 63, H - 8), "Battery door with O-ring": (0, -D / 2 - 66, 20),
           "2 × AA cells": (25, -D / 2 - 20, 12), "DWL-NODE PCB 80 × 50": (25, -20, 80),
           "nRF52840 module at the top edge": (0, -26, 118), "Reserve: 4 × 1 F EDLC, behind the PCB": (21, -22, 58),
           "Divider wall: bay and electronics apart": (W / 2 - 4, -D / 2 + 4, 41), "Body, ASA": (-W / 2, 0, 120)}
    render(p, exa, "node-exploded.png", "Zone node housing · exploded", "Cells change without opening the electronics",
           explode=ex, az=-50, el=18)
    p, a, (W, D, H) = hub()
    export(p, "dewly-hub")
    render(p, a, "hub.png", "Garden hub housing · DWL-HUB", f"{W:.0f} × {D:.0f} × {H:.0f} mm body · wall mount under the eaves · IP66 target")
    p, a, (W, D, H) = probe()
    export(p, "dewly-probe")
    back = a.pop("_back")
    render(p, a, "probe.png", "Soil probe housing · DWL-NODE-P", f"Body {W:.0f} × {D:.0f} mm · {H:.0f} mm tall with the sensor · held in one hand, pushed from the cap",
           az=-30, el=15)
    render(p, back, "probe-back.png", "Soil probe housing · rear", "Cells change through their own door", az=-150, el=15)
    p, a, _ = stake()
    export(p, "dewly-stake")
    render(p, a, "stake.png", "Wetness stake · DWL-STAKE", "Capacitive, with soil temperature · M8 to the node",
           az=-30, el=15)


if __name__ == "__main__":
    main()
