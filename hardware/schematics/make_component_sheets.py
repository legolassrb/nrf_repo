"""Draw the component description sheets (C1-C7) and PCB floorplans (L1-L2).

Called by make_schematics.py; can also run on its own:
    python3 hardware/schematics/make_component_sheets.py
Returns the list of SVG strings in sheet order.
"""
import os
import sys
from html import escape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import components as C  # noqa: E402

OUT = os.path.dirname(os.path.abspath(__file__))
INK, QUIET, LEAF, LINE, BG = "#10292B", "#4C6361", "#2C7A4B", "#DCE7E2", "#F3F8F5"
WATER, DAWN, STOP, PURPLE = "#2E9BC0", "#B8660B", "#B3261E", "#7B4FA0"
FONT = "Inter, Arial, sans-serif"
DATE = "21 Dec 2026"
W = 2200


def wrap(text, width_px, size):
    per = max(8, int(width_px / (size * 0.53)))
    out, line = [], ""
    for word in str(text).split():
        if len(line) + len(word) + 1 > per and line:
            out.append(line)
            line = word
        else:
            line = (line + " " + word).strip()
    out.append(line)
    return out


def t(x, y, s, size=15, color=INK, weight=400, anchor="start"):
    return (f'<text x="{x:.0f}" y="{y:.0f}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" '
            f'fill="{color}" text-anchor="{anchor}">{escape(s)}</text>')


def frame(body, H, sid, title, idx, total, intro=None):
    head = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
            f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>',
            f'<rect x="12" y="12" width="{W - 24}" height="{H - 24}" fill="none" stroke="{INK}" stroke-width="1.5"/>',
            t(40, 62, f"{sid} – {title}", 30, INK, 800)]
    y = 100
    if intro:
        for ln in wrap(intro, 1500, 17):
            head.append(t(40, y, ln, 17, QUIET))
            y += 26
    tb = H - 100
    foot = [f'<rect x="{W - 640}" y="{tb}" width="616" height="76" fill="{BG}" stroke="{INK}"/>',
            t(W - 620, tb + 28, "Dewly · component sheet · rev A draft", 18, LEAF, 800),
            t(W - 620, tb + 54, f"Sheet {sid} ({idx}/{total}) · {DATE} · not for production", 14, QUIET),
            t(40, H - 44, "Figures marked check are not yet confirmed against the datasheet. "
                          "Source data: hardware/schematics/components.py", 14, QUIET)]
    return "\n".join(head + body + foot + ["</svg>"]), y


def table_sheet(sheet, idx, total, cols=None, widths=None):
    cols = cols or sheet.get("cols", C.PART_COLS)
    widths = widths or sheet.get("widths", C.PART_W)
    rows = sheet["rows"]
    x0, tw = 40, W - 80
    size = 15
    colx = [x0]
    for w in widths:
        colx.append(colx[-1] + w * tw)
    # measure
    wrapped = [[wrap(cell, (colx[i + 1] - colx[i]) - 24, size) for i, cell in enumerate(r)] for r in rows]
    heights = [max(len(c) for c in r) * (size + 7) + 22 for r in wrapped]
    intro_lines = len(wrap(sheet.get("intro", ""), 1500, 17))
    top = 100 + intro_lines * 26 + 20
    H = int(top + 46 + sum(heights) + 150)
    body = []
    body.append(f'<rect x="{x0}" y="{top}" width="{tw}" height="46" fill="{LEAF}"/>')
    for i, c in enumerate(cols):
        body.append(t(colx[i] + 12, top + 30, c, 16, "#FFFFFF", 700))
    y = top + 46
    for ri, (r, h) in enumerate(zip(wrapped, heights)):
        chosen = sheet.get("chosen") == ri
        fill = "#E3F1E8" if chosen else ("#FFFFFF" if ri % 2 == 0 else "#F7FAF8")
        body.append(f'<rect x="{x0}" y="{y}" width="{tw}" height="{h}" fill="{fill}" stroke="{LINE}"/>')
        if chosen:
            body.append(f'<rect x="{x0}" y="{y}" width="7" height="{h}" fill="{LEAF}"/>')
        for ci, lines in enumerate(r):
            for li, ln in enumerate(lines):
                weight = 700 if (ci == 0 or (ci == len(r) - 1 and ln.startswith(("CHOSEN", "Rejected", "Dropped")))) else 400
                if ci == 1 and "cols" not in sheet:
                    weight = 600
                body.append(t(colx[ci] + 12, y + 26 + li * (size + 7), ln, size, INK, weight))
        y += h
    for cx in colx[1:-1]:
        body.append(f'<line x1="{cx}" y1="{top}" x2="{cx}" y2="{y}" stroke="{LINE}"/>')
    svg, _ = frame(body, H, sheet["id"], sheet["title"], idx, total, sheet.get("intro"))
    return svg


def zone(x, y, w, h, label, sub, color, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{color}" fill-opacity="0.14" '
           f'stroke="{color}" stroke-width="2.5"{d}/>']
    out.append(t(x + 10, y + 26, label, 17, INK, 700))
    for i, ln in enumerate(sub):
        out.append(t(x + 10, y + 48 + i * 21, ln, 14, QUIET))
    return out


def floorplan_node(idx, total):
    S = 11.0                      # px per mm
    bx, by = 260, 230             # board origin
    bw, bh = 50 * S, 80 * S
    body = []
    body.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="14" fill="#1A5C38" fill-opacity="0.08" stroke="{INK}" stroke-width="3"/>')
    # antenna keep-out at top
    body.append(f'<rect x="{bx + 18 * S}" y="{by - 2 * S}" width="{14 * S}" height="{7 * S}" fill="none" stroke="{STOP}" stroke-width="2" stroke-dasharray="8 6"/>')
    body.append(t(bx + 33 * S, by - 2.8 * S, "antenna keep-out, all layers", 14, STOP, 600))
    # module
    mx, my = bx + 19.75 * S, by + 1 * S
    body.append(f'<rect x="{mx}" y="{my}" width="{10.5 * S}" height="{15.5 * S}" rx="4" fill="#B3B8BA" stroke="{INK}" stroke-width="2"/>')
    body.append(t(mx + 5.25 * S, my + 8 * S, "U201", 18, INK, 800, "middle"))
    body.append(t(mx + 5.25 * S, my + 10 * S, "MDBT50Q", 13, INK, 600, "middle"))
    body += zone(bx + 2 * S, by + 18 * S, 46 * S, 13 * S, "MCU support · all variants",
                 ["Y201 crystal, decoupling, SHT40 (U401)", "SW401 + D401 under the lid button", "J201 Tag-Connect pads"], LEAF)
    body += zone(bx + 2 * S, by + 33 * S, 20 * S, 22 * S, "Sensors · Z, M",
                 ["J401 stake M8 [Z]", "J402 flow M8 [Z, M]", "Q401, Q402, U402 ESD", "J403 expansion", "→ left wall sockets"], PURPLE)
    body += zone(bx + 24 * S, by + 33 * S, 24 * S, 22 * S, "Valve drive · Z, M",
                 ["U301 charger, U302 DRV8876", "C301–C304 EDLC (4 × Ø10)", "J301 + D301 → right gland", "DNP on P"], STOP)
    body += zone(bx + 2 * S, by + 57 * S, 46 * S, 10 * S, "Probe option · P only",
                 ["U501 5 V boost, U502 RS-485, J501", "DNP on Z and M"], "#E07B39", dash="10 6")
    body += zone(bx + 2 * S, by + 69 * S, 46 * S, 9 * S, "Power · all variants",
                 ["U101, U103, U104, U102, divider; J101 cells from the bay below"], DAWN)
    body.append(t(bx + bw / 2, by + bh + 34, "DWL-NODE · 50 × 80 mm · 4 layers · top view, antenna end up", 16, INK, 700, "middle"))
    # right-hand notes
    nx = bx + bw + 120
    notes = [("Same board for Z, M and P", 22, INK, 800),
             ("The nRF52840 module is the anchor: top edge, centred, antenna", 16, QUIET, 400),
             ("hanging over the keep-out under the antenna end of the box.", 16, QUIET, 400),
             ("", 10, QUIET, 400),
             ("Variants change only what is fitted:", 18, INK, 700),
             ("Z zone node: everything except the probe option", 16, QUIET, 400),
             ("M main valve: no stake socket; may fit MDBT50Q-U1MV2", 16, QUIET, 400),
             ("   (u.FL, same footprint) for the cellar wall", 16, QUIET, 400),
             ("P soil probe: no valve drive, no flow socket; probe option fitted", 16, QUIET, 400),
             ("", 10, QUIET, 400),
             ("Layout rules", 18, INK, 700),
             ("• ground pour on all layers except under the antenna keep-out", 16, QUIET, 400),
             ("• valve current loop (C30x → U302 → J301) short, on the right edge,", 16, QUIET, 400),
             ("   away from the module and the stake input", 16, QUIET, 400),
             ("• sockets on the left edge match the left wall of the box", 16, QUIET, 400),
             ("• SHT40 near the vent membrane, on a slot-isolated tongue", 16, QUIET, 400),
             ("• one assembly drawing with a Z/M/P fit table", 16, QUIET, 400)]
    y = by + 20
    for s, size, col, wt in notes:
        body.append(t(nx, y, s, size, col, wt))
        y += size + 12
    H = int(by + bh + 200)
    svg, _ = frame(body, H, "L1", "Node floorplan: one layout around the BLE module", idx, total,
                   "Proposed placement for the KiCad layout. Zones, not final positions.")
    return svg


def floorplan_hub(idx, total):
    S = 9.0
    bx, by = 160, 240
    bw, bh = 100 * S, 70 * S
    body = [f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="14" fill="#1A5C38" fill-opacity="0.08" stroke="{INK}" stroke-width="3"/>']
    # module top-right
    mx, my = bx + 62 * S, by + 2 * S
    body.append(f'<rect x="{mx}" y="{my}" width="{21 * S}" height="{16.4 * S}" rx="4" fill="#B3B8BA" stroke="{INK}" stroke-width="2"/>')
    body.append(t(mx + 10.5 * S, my + 7 * S, "U201 AN02U53U", 17, INK, 800, "middle"))
    body.append(t(mx + 10.5 * S, my + 10 * S, "nRF5340 + nRF7002", 13, INK, 600, "middle"))
    body.append(f'<circle cx="{bx + 88 * S}" cy="{by + 5 * S}" r="10" fill="{WATER}"/>')
    body.append(t(bx + 88 * S, by - 14, "ANT1 u.FL → RP-SMA, top right", 14, WATER, 700, "middle"))
    body.append(f'<rect x="{bx + 3 * S}" y="{by + 2 * S}" width="{24 * S}" height="{9 * S}" rx="4" fill="{WATER}" fill-opacity="0.2" stroke="{WATER}" stroke-width="2" stroke-dasharray="8 6"/>')
    body.append(t(bx + 15 * S, by + 7.5 * S, "ANT2 Wi-Fi FPC, top left", 14, INK, 700, "middle"))
    body.append(f'<line x1="{bx + 15 * S}" y1="{by + 1 * S}" x2="{bx + 88 * S}" y2="{by + 1 * S}" stroke="{STOP}" stroke-width="2" stroke-dasharray="6 6"/>')
    body.append(t(bx + 45 * S, by - 14, "≥ 60 mm between antennas", 15, STOP, 700, "middle"))
    body += zone(bx + 3 * S, by + 14 * S, 30 * S, 20 * S, "Memory + time", ["U203 8 MB flash", "U204 RTC + C204 0.1 F"], LEAF)
    body += zone(bx + 35 * S, by + 21 * S, 25 * S, 20 * S, "Expansion", ["J403 I²C, UART, GPIO", "J201 Tag-Connect"], "#3E4C59")
    body += zone(bx + 62 * S, by + 21 * S, 35 * S, 30 * S, "Controls under the lid",
                 ["SW401 STOP ALL", "SW402 pair, D401 RGB", "BZ401 buzzer"], STOP)
    body += zone(bx + 3 * S, by + 36 * S, 30 * S, 31 * S, "Power entry",
                 ["J101 5 V from the M16 gland", "F101, D101, U102", "U101 3.3 V buck", "J102 USB-C, U103"], DAWN)
    body += zone(bx + 35 * S, by + 44 * S, 25 * S, 23 * S, "Outdoor sensor", ["U205 SHT40 on a", "slotted tongue", "→ bottom vent"], PURPLE)
    body.append(t(bx + bw / 2, by + bh + 34, "DWL-HUB · 100 × 70 mm · 4 layers · top view as mounted", 16, INK, 700, "middle"))
    nx = bx + bw + 100
    notes = [("Why this placement", 22, INK, 800),
             ("• The combo module sits under the antenna bulkhead,", 16, QUIET, 400),
             ("   so the BLE u.FL cable is short.", 16, QUIET, 400),
             ("• The Wi-Fi antenna is at the far edge, 60 mm away,", 16, QUIET, 400),
             ("   ground edge between them.", 16, QUIET, 400),
             ("• Power enters bottom left, next to the gland, and", 16, QUIET, 400),
             ("   never runs under the module.", 16, QUIET, 400),
             ("• STOP ALL sits where the lid button presses it.", 16, QUIET, 400),
             ("• The SHT40 tongue reaches the bottom vent,", 16, QUIET, 400),
             ("   away from the buck converter's heat.", 16, QUIET, 400)]
    y = by + 20
    for s, size, col, wt in notes:
        body.append(t(nx, y, s, size, col, wt))
        y += size + 12
    H = int(by + bh + 200)
    svg, _ = frame(body, H, "L2", "Hub floorplan: combo module under the antenna", idx, total,
                   "Proposed placement for the KiCad layout. Zones, not final positions.")
    return svg


def build(start_idx, total):
    out = []
    i = start_idx
    for sh in C.SHEETS:
        out.append((sh["id"], table_sheet(sh, i, total)))
        i += 1
    out.append(("L1", floorplan_node(i, total)))
    i += 1
    out.append(("L2", floorplan_hub(i, total)))
    return out


COUNT = len(C.SHEETS) + 2

if __name__ == "__main__":
    import cairosvg
    for sid, svg in build(1, COUNT):
        cairosvg.svg2png(bytestring=svg.encode(), write_to=os.path.join(OUT, f"{sid}.png"), output_width=2200)
