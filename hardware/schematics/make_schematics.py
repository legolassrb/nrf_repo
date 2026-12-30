"""Initial schematics for Dewly, rev A draft (net-label style).

    python3 hardware/schematics/make_schematics.py

Writes one SVG and one PNG per sheet, and dewly-schematics-revA.pdf with all
sheets. Connections between symbols are made by net labels with the same
name, as global labels in KiCad. Pin names follow the datasheets; pin
numbers come with the footprints in the KiCad capture (next step, see
../README.md).
"""
import os
import re

import sys

import schemdraw
import schemdraw.elements as elm

schemdraw.use("svg")
OUT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, OUT)
DATE = "21 Dec 2026"
INK = "#10292B"
LEAF = "#2C7A4B"
QUIET = "#4C6361"
NETC = "#1F4E79"
PWR = "#B8660B"
POWER_NETS = {"VBAT_RAW", "VSYS", "V3", "VRES", "VHOLD", "VSTK", "VSW", "5V_SENS", "5V_IN", "5V_USB", "3V3",
              "VBUS", "VRTC", "5V"}


# ---------------------------------------------------------------- helpers
def chip(d, at, ref, part, left=(), right=(), top=(), bot=(), w=None, spacing=0.75):
    """IC box. Pins are listed top-to-bottom (left/right) or left-to-right (top/bottom)."""
    pins = [elm.IcPin(name=n, side="left") for n in reversed(left)]
    pins += [elm.IcPin(name=n, side="right") for n in reversed(right)]
    pins += [elm.IcPin(name=n, side="top") for n in top]
    pins += [elm.IcPin(name=n, side="bot") for n in bot]
    longest = max([len(n) for n in list(left) + list(right)] + [4])
    ic = elm.Ic(pins=pins, pinspacing=spacing, edgepadH=0.5 if not bot else 0.9, edgepadW=0.5, leadlen=0.5,
                lblsize=9, plblsize=9, w=w or max(2.2, 0.17 * longest * 2 + 1.0))
    ic.right().at(at).label(f"{ref}\n{part}", "top", fontsize=10)
    d.add(ic)
    ic.sides = {n: "left" for n in left}
    ic.sides.update({n: "right" for n in right})
    ic.sides.update({n: "top" for n in top})
    ic.sides.update({n: "bot" for n in bot})
    return ic


def color_of(name):
    return PWR if name in POWER_NETS else NETC


def net(d, pos, side, name, length=0.6):
    """Wire stub from pos away from the chip, ending in a net label."""
    c = color_of(name)
    if side == "left":
        d.add(elm.Line().at(pos).left().length(length))
        d.add(elm.Tag(width=2.5).left().label(name, fontsize=9).color(c))
    elif side == "right":
        d.add(elm.Line().at(pos).right().length(length))
        d.add(elm.Tag(width=2.5).right().label(name, fontsize=9).color(c))
    elif side == "up":
        d.add(elm.Line().at(pos).up().length(length))
        d.add(elm.Vdd().label(name, fontsize=9).color(c))
    elif side == "down":
        d.add(elm.Line().at(pos).down().length(length))
        d.add(elm.Ground())


def gnd(d, pos, side="down", length=0.4):
    if side == "left":
        d.add(elm.Line().at(pos).left().length(length))
        d.add(elm.Ground())
    elif side == "right":
        d.add(elm.Line().at(pos).right().length(length))
        d.add(elm.Ground())
    else:
        d.add(elm.Line().at(pos).down().length(length))
        d.add(elm.Ground())


def nc(d, pos):
    d.add(elm.NoConnect().at(pos))


def pins(d, ic, mapping):
    """mapping: pin name → net name, 'GND', 'NC', or (net, length)."""
    for pin, target in mapping.items():
        side = ic.sides[pin]
        pos = ic.absanchors[pin]
        length = 0.6
        if isinstance(target, tuple):
            target, length = target
        if target == "NC":
            nc(d, pos)
        elif target == "GND" and side in ("left", "right"):
            net(d, pos, side, "GND", 0.4)
        elif target == "GND":
            gnd(d, pos, "down")
        else:
            dirn = {"left": "left", "right": "right", "top": "up", "bot": "down", "bottom": "down"}[side]
            if dirn in ("up", "down") and target != "GND":
                # vertical stub with a horizontal label
                d.add(elm.Line().at(pos).to((pos[0], pos[1] + (length if dirn == "up" else -length))))
                d.add(elm.Line().right().length(0.3))
                d.add(elm.Tag(width=2.5).right().label(target, fontsize=9).color(color_of(target)))
            else:
                net(d, pos, dirn, target, length)


def shunt(d, at, netname, items, pitch=1.6, label_side="left"):
    """Net label, then a horizontal rail with parts dropping to ground.
    items: list of (element class, value text)."""
    x, y = at
    d.add(elm.Tag(width=2.5).at((x, y)).left().label(netname, fontsize=9).color(color_of(netname)))
    d.add(elm.Line().at((x, y)).right().length(0.4 + pitch * (len(items) - 1)))
    for i, (cls, val) in enumerate(items):
        px = x + 0.4 + pitch * i
        d.add(elm.Dot().at((px, y)))
        e = cls().at((px, y)).down().length(1.5).label(val, "right", fontsize=9)
        d.add(e)
        d.add(elm.Ground())


def series(d, at, a, cls, val, b, length=2.0, ref=None):
    """Net a → part → net b, horizontal."""
    x, y = at
    d.add(elm.Tag(width=2.5).at((x, y)).left().label(a, fontsize=9).color(color_of(a)))
    e = cls().at((x, y)).right().length(length).label(val, "top", fontsize=9)
    if ref:
        e.label(ref, "bottom", fontsize=8)
    d.add(e)
    d.add(elm.Tag(width=2.5).right().label(b, fontsize=9).color(color_of(b)))
    return e


def divider(d, at, top, rtop, mid, rbot, cap=None, bottom="GND"):
    """Vertical divider: top net → R → mid net (label right) → R → GND, optional cap from mid."""
    x, y = at
    d.add(elm.Vdd().at((x, y)).label(top, fontsize=9).color(color_of(top)))
    d.add(elm.Resistor().at((x, y)).down().length(1.6).label(rtop, "left", fontsize=9))
    mid_pt = (x, y - 1.6)
    d.add(elm.Dot().at(mid_pt))
    d.add(elm.Line().at(mid_pt).right().length(0.6 if not cap else 1.6))
    d.add(elm.Tag(width=2.5).right().label(mid, fontsize=9).color(color_of(mid)))
    d.add(elm.Resistor().at(mid_pt).down().length(1.6).label(rbot, "left", fontsize=9))
    if bottom == "GND":
        d.add(elm.Ground())
    if cap:
        d.add(elm.Capacitor().at((x + 0.9, y - 1.6)).down().length(1.6).label(cap, "right", fontsize=9))
        d.add(elm.Ground())


def note(d, at, text, size=9, color=QUIET):
    d.add(elm.Label().at(at).label(text, fontsize=size, color=color, halign="left", valign="top"))


def box_title(d, at, text):
    d.add(elm.Label().at(at).label(text, fontsize=12, color=LEAF, halign="left", valign="bottom"))


# ---------------------------------------------------------------- sheets
def sheet_node_power():
    d = schemdraw.Drawing(show=False)
    d.config(fontsize=10, unit=2, lw=1.1, color=INK)

    box_title(d, (0, 9.2), "Cells and reverse protection")
    d.add(elm.BatteryDouble().at((0, 5)).up().length(3).label("BT1\n2 × AA", "left", fontsize=9))
    d.add(elm.Line().at((0, 5)).down().length(0.4))
    d.add(elm.Ground())
    d.add(elm.Line().at((0, 8)).up().length(0.4))
    d.add(elm.Line().right().length(1.2))
    d.add(elm.Dot())
    d.add(elm.Tag(width=2.5).right().label("VBAT_RAW", fontsize=9).color(PWR))
    note(d, (-0.6, 3.6), "J101: spring contacts in the sealed\nbattery bay, 2-pin to the board")

    u103 = chip(d, (9.0, 6.2), "U103", "LM66100 ideal diode", left=["VIN", "CE"], right=["VOUT", "ST"], bot=["GND"])
    pins(d, u103, {"VIN": "VBAT_RAW", "CE": "GND", "VOUT": "VSYS", "ST": "NC", "GND": "GND"})
    note(d, (6.8, 4.0), "cells → VSYS. Blocks back-feed into the bay,\nso VBAT_RAW drops to 0 V when cells are pulled.\nReversed cells: −6 V standoff on VIN.")

    box_title(d, (16, 10.0), "Cell monitor (always on, 0.18 µA)")
    divider(d, (17, 8.4), "VBAT_RAW", "R101 10M", "VBAT_SENSE", "R102 10M", cap="C101 100n")
    d.add(elm.Tag(width=2.5).at((22.6, 5.6)).left().label("VBAT_SENSE", fontsize=9).color(NETC))
    d.add(elm.Line().at((22.6, 5.6)).right().length(0.5))
    d.add(elm.Schottky().down().length(1.6).label("D102 BAT54\nclamp", "right", fontsize=8).reverse())
    d.add(elm.Ground())
    note(d, (16, 4.4), "AIN3 + LPCOMP. Clamp keeps the pin\nabove −0.3 V with reversed cells.")

    # buck-boost
    box_title(d, (0, 1.6), "3.3 V system rail")
    u101 = chip(d, (5.5, -3.8), "U101", "TPS63900 buck-boost", left=["VIN", "EN", "CFG1", "CFG2", "CFG3"],
                right=["L1", "L2", "VOUT", "SEL"], bot=["GND"])
    pins(d, u101, {"VIN": "VSYS", "EN": "VSYS", "VOUT": "V3", "SEL": "GND", "GND": "GND"})
    for i, (p, val) in enumerate((("CFG1", "R103"), ("CFG2", "R104"), ("CFG3", "R105"))):
        pos = u101.absanchors[p]
        d.add(elm.Line().at(pos).left().length(0.4 + 1.0 * i))
        d.add(elm.Resistor().down().length(1.2).label(val, "left", fontsize=8))
        d.add(elm.Ground())
    l1, l2 = u101.absanchors["L1"], u101.absanchors["L2"]
    d.add(elm.Line().at(l1).right().length(0.8))
    d.add(elm.Line().at(l2).right().length(0.8))
    d.add(elm.Inductor2(loops=3).at((l1[0] + 0.8, l1[1])).to((l2[0] + 0.8, l2[1])).label("L101\n2.2 µH", "right", fontsize=9))
    note(d, (0, -7.2), "R103–R105 set V3 = 3.3 V and the input current limit (50 mA start value)\n"
                       "from the datasheet's resistor table. 75 nA quiescent.")
    shunt(d, (15.0, -0.6), "VSYS", [(elm.Capacitor, "C102\n10 µ"), (elm.Capacitor, "C103\n100 n")])
    shunt(d, (15.0, -4.0), "V3", [(elm.Capacitor, "C104\n22 µ"), (elm.Capacitor, "C105\n100 n")])

    # hold-up
    box_title(d, (22, 2.0), "Hold-up when cells are pulled")
    u102 = chip(d, (25.5, -1.6), "U102", "TPS70925 LDO 2.5 V", left=["IN", "EN"], right=["OUT"], bot=["GND"])
    pins(d, u102, {"IN": "VRES", "EN": "VRES", "OUT": "VHOLD", "GND": "GND"})
    u104 = chip(d, (25.5, -6.6), "U104", "LM66100 ideal diode", left=["VIN", "CE"], right=["VOUT", "ST"], bot=["GND"])
    pins(d, u104, {"VIN": "VHOLD", "CE": "GND", "VOUT": "VSYS", "ST": "NC", "GND": "GND"})
    note(d, (22, -9.0), "Only while the reserve is charged. 2.5 V is below\nany live pair of cells, so the reserve is used only\n"
                        "when cells are pulled or nearly empty (F5, NOD-4).")
    return d


def sheet_node_mcu():
    d = schemdraw.Drawing(show=False)
    d.config(fontsize=10, unit=2, lw=1.1, color=INK)
    left = ["VDD", "VDDH", "VBUS", "DCC", "XL1 P0.00", "XL2 P0.01", "SWDIO", "SWDCLK", "P0.18 nRESET",
            "P0.02 AIN0", "P0.03 AIN1", "P0.04 AIN2", "P0.05 AIN3", "P0.28 AIN4", "P0.29 AIN5", "P0.30 AIN6"]
    right = ["P0.11", "P0.12", "P0.13", "P0.14", "P0.15", "P0.16", "P0.07", "P0.24", "P0.25", "P1.00",
             "P0.26", "P0.27", "P0.06", "P0.08", "P1.02", "P1.04", "P1.06", "P1.07"]
    u = chip(d, (9, 0), "U201", "Raytac MDBT50Q-1MV2 (nRF52840)", left=left, right=right, bot=["GND"], w=6.0,
             spacing=0.62)
    pins(d, u, {
        "VDD": "V3", "VDDH": "V3", "VBUS": "NC", "DCC": "NC",
        "XL1 P0.00": "XL1", "XL2 P0.01": "XL2", "SWDIO": "SWDIO", "SWDCLK": "SWDCLK", "P0.18 nRESET": "nRESET",
        "P0.02 AIN0": "WET", "P0.03 AIN1": "NTC", "P0.04 AIN2": "VRES_SENSE", "P0.05 AIN3": "VBAT_SENSE",
        "P0.28 AIN4": "IPROPI", "P0.29 AIN5": "EXP_AIN", "P0.30 AIN6": "NC",
        "P0.11": "FLOW_IN", "P0.12": "BTN", "P0.13": "LED_G", "P0.14": "LED_R", "P0.15": "VSTK_nEN",
        "P0.16": "CHG_EN", "P0.07": "nFAULT", "P0.24": "HB_IN1", "P0.25": "HB_IN2", "P1.00": "HB_nSLEEP",
        "P0.26": "SDA", "P0.27": "SCL", "P0.06": "UART_TX", "P0.08": "UART_RX", "P1.02": "RS485_DE",
        "P1.04": "5V_EN", "P1.06": "EXP_IO1", "P1.07": "EXP_IO2", "GND": "GND",
    })
    note(d, (3.5, -8.2), "VDDH tied to VDD: normal voltage mode, REG1 DC/DC on (module has the DC/DC parts; check its datasheet).\n"
                         "Pin choice keeps P0.09/P0.10 (NFC) and the DK's QSPI pins free, and puts every analog signal on an AIN pin.\n"
                         "Proposed map: check against the module pad list before layout.")
    # crystal
    box_title(d, (21, 7.4), "32.768 kHz crystal")
    d.add(elm.Tag(width=2.5).at((21.5, 6.2)).left().label("XL1", fontsize=9).color(NETC))
    d.add(elm.Crystal().at((21.5, 6.2)).right().length(2).label("Y201 32.768 kHz", "top", fontsize=9))
    d.add(elm.Tag(width=2.5).right().label("XL2", fontsize=9).color(NETC))
    d.add(elm.Capacitor().at((21.5, 6.2)).down().length(1.2).label("C201 12 p", "left", fontsize=8))
    d.add(elm.Ground())
    d.add(elm.Capacitor().at((23.5, 6.2)).down().length(1.2).label("C202 12 p", "right", fontsize=8))
    d.add(elm.Ground())
    # decoupling
    box_title(d, (21, 3.0), "Supply")
    shunt(d, (21.5, 2.0), "V3", [(elm.Capacitor, "C203\n10 µ"), (elm.Capacitor, "C204\n100 n")])
    # SWD
    box_title(d, (21, -1.0), "SWD (Tag-Connect, no part)")
    j = chip(d, (25.5, -4.4), "J201", "TC2030-CTX-NL", left=["VCC", "SWDIO", "nRESET"], right=["SWDCLK", "NC", "GND"])
    pins(d, j, {"VCC": "V3", "SWDIO": "SWDIO", "nRESET": "nRESET", "SWDCLK": "SWDCLK", "NC": "NC", "GND": "GND"})
    return d


def sheet_node_valve():
    d = schemdraw.Drawing(show=False)
    d.config(fontsize=10, unit=2, lw=1.1, color=INK)
    box_title(d, (0, 8.4), "9 V charger (fills the reserve before watering)")
    u = chip(d, (3, 3.8), "U301", "TPS61040 boost", left=["VIN", "EN"], right=["SW", "FB"], bot=["GND"])
    pins(d, u, {"VIN": "VSYS", "EN": "CHG_EN", "GND": "GND", "FB": "FB9"})
    sw = u.absanchors["SW"]
    d.add(elm.Line().at(sw).right().length(0.8))
    d.add(elm.Dot())
    swn = d.here
    d.add(elm.Schottky().right().length(1.8).label("D302 MBR0530", "bottom", fontsize=9))
    d.add(elm.Tag(width=2.5).right().label("VRES", fontsize=9).color(PWR))
    d.add(elm.Inductor2(loops=3).at(swn).up().length(1.6).label("L301 10 µH", "right", fontsize=9))
    d.add(elm.Vdd().label("VSYS", fontsize=9).color(PWR))
    divider(d, (10.6, 7.2), "VRES", "R305 1.0 M", "FB9", "R306 158 k")
    note(d, (0, 1.4), "VRES = 1.233 V × (1 + R305/R306) ≈ 9.0 V. Switch limit 400 mA:\n"
                      "firmware pulses CHG_EN in cold weather to spare the cells.")

    box_title(d, (14.5, 8.4), "Energy reserve 0.25 F / 10.8 V")
    x0, ytop = 16, 7.0
    d.add(elm.Tag(width=2.5).at((x0, ytop)).left().label("VRES", fontsize=9).color(PWR))
    d.add(elm.Line().at((x0, ytop)).right().length(2.4))
    for i in range(4):
        y = ytop - 1.4 * i
        d.add(elm.Dot().at((x0 + 0.4, y)))
        d.add(elm.Capacitor(polar=True).at((x0 + 0.4, y)).down().length(1.4)
              .label(f"C30{i + 1} 1 F 2.7 V", "left", fontsize=8))
        d.add(elm.Resistor().at((x0 + 2.4, y)).down().length(1.4).label(f"R30{i + 1} 1 M", "right", fontsize=8))
        d.add(elm.Line().at((x0 + 0.4, y - 1.4)).right().length(2.0))
    d.add(elm.Ground().at((x0 + 0.4, ytop - 5.6)))
    note(d, (14.5, 0.9), "4 × EDLC in series, resistor balanced (2.2 µA at 9 V,\n"
                         "only while charged). Valve 458200: 4.8 Ω, 6–9 V, 250 ms.")
    divider(d, (24.5, 7.4), "VRES", "R307 10M", "VRES_SENSE", "R308 3.3M", cap="C305 100n")

    box_title(d, (0, -1.2), "H-bridge (PWM mode: IN1/IN2)")
    h = chip(d, (5, -8.6), "U302", "DRV8876 H-bridge", left=["EN/IN1", "PH/IN2", "nSLEEP", "PMODE", "IMODE", "VREF", "IPROPI", "nFAULT"],
             right=["VM", "VCP", "CPH", "CPL", "OUT1", "OUT2", "PGND"], bot=["GND"], spacing=0.7)
    pins(d, h, {"EN/IN1": "HB_IN1", "PH/IN2": "HB_IN2", "nSLEEP": "HB_nSLEEP", "PMODE": "V3", "IMODE": "GND",
                "VREF": "VREF_HB", "IPROPI": "IPROPI", "nFAULT": "nFAULT", "VM": ("VRES", 2.8), "PGND": "GND", "GND": "GND",
                "OUT1": "OUT1", "OUT2": "OUT2"})
    vcp, cph, cpl = h.absanchors["VCP"], h.absanchors["CPH"], h.absanchors["CPL"]
    d.add(elm.Line().at(vcp).right().length(0.5))
    d.add(elm.Capacitor().right().length(1.4).label("C306 100n 16V", "top", fontsize=8))
    d.add(elm.Tag(width=2.5).right().label("VRES", fontsize=9).color(PWR))
    d.add(elm.Line().at(cph).right().length(0.5))
    d.add(elm.Line().at(cpl).right().length(0.5))
    d.add(elm.Capacitor().at((cph[0] + 0.5, cph[1])).to((cpl[0] + 0.5, cpl[1])).label("C307 22n", "right", fontsize=8))

    shunt(d, (15, -3.0), "VRES", [(elm.Capacitor, "C308\n100 n"), (elm.Capacitor, "C309\n47 µ 16V")])
    divider(d, (20.5, -2.2), "V3", "R309 3.9k", "VREF_HB", "R310 10k")
    shunt(d, (15, -7.0), "IPROPI", [(elm.Resistor, "R311\n1.0 k"), (elm.Capacitor, "C310\n10 n")])
    series(d, (15.5, -10.4), "V3", elm.Resistor, "R312 10 k", "nFAULT", length=1.8)
    note(d, (0, -12.2), "IPROPI: ~1,100 µA per A (A_IPROPI, check the datasheet) into 1 k → ~1.8 V at the 1.6 A pulse:\n"
                        "proves the coil is there and not shorted. VREF 2.4 V sets the limit near 2.2 A.\n"
                        "Inputs have internal pull-downs: asleep with both outputs off before the MCU runs (NOD-5).")

    box_title(d, (25, -1.2), "Valve output J301")
    jv = chip(d, (29, -4.6), "J301", "2-pin, 2.5 mm²", left=["1 RED", "2 BLACK"])
    pins(d, jv, {"1 RED": "OUT1", "2 BLACK": "OUT2"})
    d.add(elm.Tag(width=2.5).at((26.5, -7.2)).left().label("OUT1", fontsize=9).color(NETC))
    d.add(elm.DiodeTVS().at((26.5, -7.2)).right().length(2.4).label("D301 SMAJ12CA", "bottom", fontsize=8))
    d.add(elm.Tag(width=2.5).right().label("OUT2", fontsize=9).color(NETC))
    note(d, (25, -8.6), "Surge TVS across the coil\nfor long valve wires.")
    return d


def sheet_node_io():
    d = schemdraw.Drawing(show=False)
    d.config(fontsize=10, unit=2, lw=1.1, color=INK)
    box_title(d, (0, 10.2), "Wetness stake  [fit on Z]")
    j = chip(d, (3.5, 5.8), "J401", "M8 4-pin socket, A-coded", left=["1 VSTK", "2 GND", "3 WET", "4 NTC"])
    pins(d, j, {"1 VSTK": "VSTK", "2 GND": "GND", "3 WET": "WET_RAW", "4 NTC": "NTC"})
    q = chip(d, (11.5, 6.4), "Q401", "P-MOSFET load switch (DMG2305UX)", left=["S", "G"], right=["D"])
    pins(d, q, {"S": "V3", "G": "VSTK_nEN", "D": "VSTK"})
    series(d, (8.5, 3.6), "V3", elm.Resistor, "R401 100 k", "VSTK_nEN", length=1.8)
    series(d, (8.5, 2.2), "WET_RAW", elm.Resistor, "R402 10 k", "WET", length=1.8)
    shunt(d, (17, 2.2), "WET", [(elm.Capacitor, "C401\n100 n")])
    series(d, (8.5, 0.8), "VSTK", elm.Resistor, "R403 10 k 0.1%", "NTC", length=1.8)
    note(d, (0, 0.0), "VSTK on for 5 ms per reading. NTC 10 k B3435 in the stake,\n"
                      "R403 the reference: soil temperature from the same rail.")

    box_title(d, (0, -1.2), "Flow meter  [fit on Z and M]")
    jf = chip(d, (3.5, -5.8), "J402", "M8 4-pin socket, A-coded", left=["1 FLOW", "2 GND", "3 VSW", "4 SPARE"])
    pins(d, jf, {"1 FLOW": "FLOW_RAW", "2 GND": "GND", "3 VSW": "VSW", "4 SPARE": "EXP_IO2"})
    series(d, (8.5, -3.8), "V3", elm.Resistor, "R404 1 M", "FLOW_RAW", length=1.8)
    series(d, (8.5, -5.2), "FLOW_RAW", elm.Resistor, "R405 10 k", "FLOW_IN", length=1.8)
    shunt(d, (17, -5.2), "FLOW_IN", [(elm.Capacitor, "C402\n1 n")])
    note(d, (0, -8.4), "Reed contact needs no power: 3.3 µA only while closed.\nRC ≈ 1 ms debounce. VSW is a spare switched rail (Q402, same as Q401)\n"
                       "for a powered sensor later; pin 4 is spare.")

    box_title(d, (21, 11.9), "ESD on every pin that leaves the box")
    e = chip(d, (25, 6.6), "U402", "TPD4E05U06", left=["IO1", "IO2", "IO3", "IO4"], bot=["GND"])
    pins(d, e, {"IO1": "WET_RAW", "IO2": "NTC", "IO3": "FLOW_RAW", "IO4": "VSTK", "GND": "GND"})

    box_title(d, (21, 4.0), "Air temperature + humidity")
    s = chip(d, (25, -0.6), "U401", "SHT40-AD1B, I²C 0x44", left=["VDD", "SDA", "SCL"], bot=["VSS"])
    pins(d, s, {"VDD": "V3", "SDA": "SDA", "SCL": "SCL", "VSS": "GND"})
    series(d, (30, 0.8), "V3", elm.Resistor, "R406 10 k", "SDA", length=1.6)
    series(d, (30, -0.6), "V3", elm.Resistor, "R407 10 k", "SCL", length=1.6)

    box_title(d, (21, -3.6), "Button and LED")
    d.add(elm.Tag(width=2.5).at((22.5, -4.8)).left().label("BTN", fontsize=9).color(NETC))
    d.add(elm.Button().at((22.5, -4.8)).right().length(1.8).label("SW401", "top", fontsize=9))
    d.add(elm.Line().down().length(0.4))
    d.add(elm.Ground())
    d.add(elm.Tag(width=2.5).at((22.5, -7.0)).left().label("LED_G", fontsize=9).color(NETC))
    d.add(elm.Resistor().at((22.5, -7.0)).right().length(1.5).label("R408 1 k", "top", fontsize=8))
    d.add(elm.LED().right().length(1.5).label("D401 G", "top", fontsize=8).reverse())
    d.add(elm.Vdd().label("V3", fontsize=9).color(PWR))
    d.add(elm.Tag(width=2.5).at((22.5, -8.4)).left().label("LED_R", fontsize=9).color(NETC))
    d.add(elm.Resistor().at((22.5, -8.4)).right().length(1.5).label("R409 1 k", "top", fontsize=8))
    d.add(elm.LED().right().length(1.5).label("D401 R", "bottom", fontsize=8).reverse())
    d.add(elm.Line().up().length(1.4))
    note(d, (21, -9.4), "Bi-colour LED, common anode to V3; lit only after a press.")

    box_title(d, (0, -10.4), "Expansion J403")
    x = chip(d, (4.5, -14.4), "J403", "1.27 mm 2 × 4", left=["1 V3", "2 GND", "3 SDA", "4 SCL"],
             right=["5 EXP_IO1", "6 EXP_IO2", "7 EXP_AIN", "8 VSW"])
    pins(d, x, {"1 V3": "V3", "2 GND": "GND", "3 SDA": "SDA", "4 SCL": "SCL", "5 EXP_IO1": "EXP_IO1",
                "6 EXP_IO2": "EXP_IO2", "7 EXP_AIN": "EXP_AIN", "8 VSW": "VSW"})
    return d


def sheet_node_probe():
    d = schemdraw.Drawing(show=False)
    d.config(fontsize=10, unit=2, lw=1.1, color=INK)
    box_title(d, (0, 8.6), "Probe option  [fit on P only]  ·  5 V for the sensor while measuring")
    u = chip(d, (4.5, 3.8), "U501", "TPS61023 boost", left=["VIN", "EN"], right=["SW", "VOUT", "FB"], bot=["GND"])
    pins(d, u, {"VIN": "VSYS", "EN": "5V_EN", "VOUT": "5V_SENS", "GND": "GND"})
    d.add(elm.Line().at(u.absanchors["SW"]).right().length(0.6))
    d.add(elm.Inductor2(loops=3).up().length(1.4).label("L501 1 µH", "right", fontsize=9))
    d.add(elm.Vdd().label("VSYS", fontsize=9).color(PWR))
    fb = u.absanchors["FB"]
    d.add(elm.Line().at(fb).right().length(0.6))
    d.add(elm.Tag(width=2.5).right().label("FB5", fontsize=9).color(NETC))
    divider(d, (13, 5.6), "5V_SENS", "R501 732 k", "FB5", "R502 100 k")
    shunt(d, (19.5, 4.4), "5V_SENS", [(elm.Capacitor, "C501\n22 µ"), (elm.Capacitor, "C502\n100 n")])
    note(d, (0, 1.2), "Check output disconnect in shutdown; if it passes VSYS through, add a load switch.\n"
                      "Sensor needs 5–30 V, about 0.5 W: on only for the reading (PRB-3).")

    box_title(d, (0, -1.0), "RS-485 to the sensor (Modbus RTU)")
    t = chip(d, (4.5, -5.8), "U502", "THVD1410, 3.3 V", left=["R", "RE#", "DE", "D"], right=["VCC", "A", "B"], bot=["GND"])
    pins(d, t, {"R": "UART_RX", "RE#": "RS485_DE", "DE": "RS485_DE", "D": "UART_TX", "VCC": "V3", "A": "RS485_A",
                "B": "RS485_B", "GND": "GND"})
    j = chip(d, (15, -5.8), "J501", "4-pin to SEN0604", left=["1 VCC brown", "2 GND black", "3 A yellow", "4 B blue"])
    pins(d, j, {"1 VCC brown": "5V_SENS", "2 GND black": "GND", "3 A yellow": "RS485_A", "4 B blue": "RS485_B"})
    series(d, (22, -3.0), "RS485_A", elm.Resistor, "R503 120 Ω (DNP)", "RS485_B", length=2.0)
    note(d, (0, -8.6), "Short cable: termination not fitted. Valve parts U301, U302, C301–C304 not fitted on P.")
    return d


def sheet_hub_power():
    d = schemdraw.Drawing(show=False)
    d.config(fontsize=10, unit=2, lw=1.1, color=INK)
    box_title(d, (0, 13.2), "Power in: 5 V SELV only (HUB-18)")
    j = chip(d, (2.2, 9.6), "J101", "2-pin, cable gland", left=["1 +5V", "2 GND"])
    pins(d, j, {"1 +5V": "J101_1", "2 GND": "GND"})
    series(d, (8.5, 11.8), "J101_1", elm.Fuse, "F101 PTC 1.1 A", "5V_F", length=1.8)
    shunt(d, (8.5, 9.8), "5V_F", [(elm.DiodeTVS, "D101\nSMAJ6.5A")])
    u = chip(d, (19, 10.4), "U102", "LM66100", left=["VIN", "CE"], right=["VOUT", "ST"], bot=["GND"])
    pins(d, u, {"VIN": "5V_F", "CE": "GND", "VOUT": "5V", "ST": "NC", "GND": "GND"})
    u3 = chip(d, (19, 4.6), "U103", "LM66100", left=["VIN", "CE"], right=["VOUT", "ST"], bot=["GND"])
    pins(d, u3, {"VIN": "5V_USB", "CE": "GND", "VOUT": "5V", "ST": "NC", "GND": "GND"})
    note(d, (15.5, 2.2), "Ideal-diode OR: outdoor adapter or USB-C\non the bench, never back into the other.")

    box_title(d, (0, 6.6), "3.3 V for both modules")
    bk = chip(d, (3.0, 2.4), "U101", "TLV62569 buck 2 A", left=["VIN", "EN"], right=["SW", "FB"], bot=["GND"])
    pins(d, bk, {"VIN": "5V", "EN": "5V", "FB": "FB3", "GND": "GND"})
    d.add(elm.Line().at(bk.absanchors["SW"]).right().length(0.6))
    d.add(elm.Inductor2(loops=3).right().length(1.8).label("L101 2.2 µH", "top", fontsize=9))
    d.add(elm.Tag(width=2.5).right().label("3V3", fontsize=9).color(PWR))
    divider(d, (12.4, 5.0), "3V3", "R101 453 k", "FB3", "R102 100 k")
    shunt(d, (16.5, 0.6), "3V3", [(elm.Capacitor, "C103\n22 µ"), (elm.Capacitor, "C104\n22 µ"),
                                   (elm.Capacitor, "C105\n100 n")])
    note(d, (0, -0.6), "V = 0.6 V × (1 + R101/R102) ≈ 3.3 V. Wi-Fi TX peaks about 260 mA.")

    box_title(d, (0, -2.4), "Real-time clock with backup (G5)")
    r = chip(d, (3.0, -7.4), "U204", "RV-3028-C7, I²C 0x52", left=["VDD", "VBACKUP", "SDA", "SCL"],
             right=["INT#", "CLKOUT", "EVI"], bot=["VSS"])
    pins(d, r, {"VDD": "3V3", "VBACKUP": "VRTC", "SDA": "SDA", "SCL": "SCL", "INT#": "RTC_INT", "CLKOUT": "NC",
                "EVI": "GND", "VSS": "GND"})
    shunt(d, (13.5, -5.0), "VRTC", [(elm.Capacitor, "C204\n0.1 F 3.3 V")])
    note(d, (0, -9.6), "The RTC trickle-charges C204 itself. 45 nA: more than 24 h without power.")

    box_title(d, (0, -10.8), "STOP ALL and pair")
    for y, nm, lab in ((-12.0, "BTN_STOP", "SW401 STOP ALL (G2)"), (-13.8, "BTN_PAIR", "SW402 pair")):
        d.add(elm.Tag(width=2.5).at((1.8, y)).left().label(nm, fontsize=9).color(NETC))
        d.add(elm.Button().at((1.8, y)).right().length(1.8).label(lab, "top", fontsize=9))
        d.add(elm.Line().down().length(0.4))
        d.add(elm.Ground())

    box_title(d, (15.5, -2.4), "USB-C service port (inside)")
    usb = chip(d, (20.5, -8.4), "J102", "USB-C receptacle", left=["VBUS", "D+", "D-", "CC1", "CC2"], bot=["GND"])
    pins(d, usb, {"VBUS": "5V_USB", "D+": "USB_DP", "D-": "USB_DN", "GND": "GND"})
    for i, (pnm, rv) in enumerate((("CC1", "R401 5.1 k"), ("CC2", "R402 5.1 k"))):
        pos = usb.absanchors[pnm]
        d.add(elm.Line().at(pos).left().length(0.4 + 1.2 * i))
        d.add(elm.Resistor().down().length(1.2).label(rv, "left", fontsize=8))
        d.add(elm.Ground())
    note(d, (15.5, -11.4), "LED1, LED2: two RGB status lights (Wi-Fi, Nodes), each behind its own light pipe.\n"
                           "BUZZER: small magnetic buzzer through an N-MOSFET.\n"
                           "ESD: TPD4E05U06 on USB and both buttons.")
    return d


def sheet_hub_radio():
    d = schemdraw.Drawing(show=False)
    d.config(fontsize=10, unit=2, lw=1.1, color=INK)
    box_title(d, (0, 13.0), "Combo module: nRF5340 host + Bluetooth, nRF7002 Wi-Fi 6")
    m = chip(d, (5.5, -1.0), "U201", "Raytac AN02U53U (nRF5340 + nRF7002)",
             left=["VDD", "VDDH", "VBUS", "D+", "D-", "SWDIO", "SWDCLK", "nRESET", "BLE u.FL", "WiFi u.FL"],
             right=["SPIM4 SCK", "SPIM4 MOSI", "SPIM4 MISO", "FLASH_CS", "SDA", "SCL", "RTC_INT", "BTN_STOP",
                    "BTN_PAIR", "LED1_R", "LED1_G", "LED1_B", "LED2_R", "LED2_G", "LED2_B", "BUZZER", "EXP_TX", "EXP_RX", "EXP_IO1", "EXP_IO2",
                    "EXP_IO3"], bot=["GND"], w=6.4, spacing=0.6)
    pins(d, m, {"VDD": "3V3", "VDDH": "NC", "VBUS": "5V_USB", "D+": "USB_DP", "D-": "USB_DN", "SWDIO": "SWDIO",
                "SWDCLK": "SWDCLK", "nRESET": "nRESET", "BLE u.FL": "ANT1", "WiFi u.FL": "ANT2",
                "SPIM4 SCK": "FL_SCK", "SPIM4 MOSI": "FL_MOSI", "SPIM4 MISO": "FL_MISO", "FLASH_CS": "FL_CS",
                "SDA": "SDA", "SCL": "SCL", "RTC_INT": "RTC_INT", "BTN_STOP": "BTN_STOP", "BTN_PAIR": "BTN_PAIR",
                "LED1_R": "LED1_R", "LED1_G": "LED1_G", "LED1_B": "LED1_B",
                "LED2_R": "LED2_R", "LED2_G": "LED2_G", "LED2_B": "LED2_B", "BUZZER": "BUZZER", "EXP_TX": "EXP_TX",
                "EXP_RX": "EXP_RX", "EXP_IO1": "EXP_IO1", "EXP_IO2": "EXP_IO2", "EXP_IO3": "EXP_IO3", "GND": "GND"})
    note(d, (0, -3.4), "Inside the module: nRF7002 bus, BUCKEN, IOVDD control and coexistence are already wired.\n"
                       "Pin names are functions; pad numbers and the free GPIOs come from the AN02U53U datasheet.\n"
                       "Prototype on the nRF7002 DK (same nRF5340 + nRF7002 pair) before this board.\n"
                       "ANT1: u.FL → bulkhead RP-SMA → 3 dBi dipole on top.  ANT2: u.FL → dual-band FPC antenna.")

    box_title(d, (19.5, 13.6), "History and firmware flash")
    f = chip(d, (26, 7.2), "U203", "MX25R6435F 8 MB", left=["VCC", "SCK", "SI", "SO", "CS#", "WP#", "HOLD#"], bot=["GND"])
    pins(d, f, {"VCC": "3V3", "SCK": "FL_SCK", "SI": "FL_MOSI", "SO": "FL_MISO", "CS#": "FL_CS", "WP#": "3V3",
                "HOLD#": "3V3", "GND": "GND"})
    box_title(d, (19.5, 5.0), "Outdoor air temperature")
    t = chip(d, (26, 1.6), "U205", "SHT40, I²C 0x44", left=["VDD", "SDA", "SCL"], bot=["VSS"])
    pins(d, t, {"VDD": "3V3", "SDA": "SDA", "SCL": "SCL", "VSS": "GND"})
    series(d, (32.5, 3.0), "3V3", elm.Resistor, "R203 4.7 k", "SDA", length=1.6)
    series(d, (32.5, 1.4), "3V3", elm.Resistor, "R204 4.7 k", "SCL", length=1.6)
    box_title(d, (21, -0.6), "Supply")
    shunt(d, (22.5, -1.8), "3V3", [(elm.Capacitor, "C201\n22 µ"), (elm.Capacitor, "C202\n10 µ"),
                                   (elm.Capacitor, "C203\n100 n")])
    note(d, (21, -4.6), "Bulk capacitance per the module datasheet: Wi-Fi TX peaks about 260 mA.")
    return d


def testpoint(d, at, name, label=None):
    x, y = at
    d.add(elm.Tag(width=2.5).at((x, y)).left().label(name, fontsize=9).color(color_of(name)))
    d.add(elm.Line().at((x, y)).right().length(0.6))
    d.add(elm.Dot(open=True).label(label or f"TP {name}", "right", fontsize=8))


def sheet_stake():
    d = schemdraw.Drawing(show=False)
    d.config(fontsize=10, unit=2, lw=1.1, color=INK)
    box_title(d, (0, 9.6), "DWL-STAKE · separate potted PCB in the stake head and blade")
    j = chip(d, (3.0, 5.4), "J1", "M8 4-pin plug, A-coded, 1 m cable", left=["1 VSTK", "2 GND", "3 WET", "4 NTC"])
    pins(d, j, {"1 VSTK": "VSTK", "2 GND": "GND", "3 WET": "WET_RAW", "4 NTC": "NTC"})
    shunt(d, (9.5, 8.2), "VSTK", [(elm.Capacitor, "C1\n100 n"), (elm.Capacitor, "C2\n1 µ")])

    box_title(d, (0, 2.4), "Oscillator, about 1 MHz (Schmitt RC)")
    u = chip(d, (4.0, -1.6), "U1", "74LVC1G14 Schmitt inverter", left=["VCC", "A"], right=["Y"], bot=["GND"])
    pins(d, u, {"VCC": "VSTK", "A": "OSC_IN", "Y": "OSC_OUT", "GND": "GND"})
    series(d, (12.0, 0.6), "OSC_OUT", elm.Resistor, "R1 10 k (sets f)", "OSC_IN", length=2.2)
    shunt(d, (12.0, -1.0), "OSC_IN", [(elm.Capacitor, "C3\n100 p C0G")])
    note(d, (0, -4.4), "f ≈ 1 / (0.8 · R1 · C3) ≈ 1 MHz (check with the chosen logic family).\n"
                       "Low frequency keeps soil conductivity from swamping the capacitance.")

    box_title(d, (19, 9.6), "Electrode and peak detector")
    series(d, (20.5, 8.2), "OSC_OUT", elm.Resistor, "R2 1 k", "ELEC", length=2.0)
    d.add(elm.Tag(width=2.5).at((20.5, 6.2)).left().label("ELEC", fontsize=9).color(NETC))
    d.add(elm.Capacitor().at((20.5, 6.2)).right().length(2.2).label("C_SOIL\nPCB electrode in soil", "top", fontsize=8))
    d.add(elm.Ground())
    d.add(elm.Tag(width=2.5).at((20.5, 3.8)).left().label("ELEC", fontsize=9).color(NETC))
    d.add(elm.Schottky().at((20.5, 3.8)).right().length(2.0).label("D1 BAT54", "top", fontsize=8))
    d.add(elm.Tag(width=2.5).right().label("PEAK", fontsize=9).color(NETC))
    shunt(d, (21.0, 2.0), "PEAK", [(elm.Capacitor, "C4\n100 n"), (elm.Resistor, "R3\n1 M")])
    series(d, (21.0, -1.2), "PEAK", elm.Resistor, "R4 10 k", "WET_RAW", length=2.0)
    note(d, (19, -2.8), "Wetter soil → more C_SOIL → lower PEAK voltage.\n"
                        "R3 discharges C4 in ~0.1 s, so each 5 ms burst starts fresh.")

    box_title(d, (19, -4.6), "Soil temperature")
    d.add(elm.Tag(width=2.5).at((20.5, -6.0)).left().label("NTC", fontsize=9).color(NETC))
    d.add(elm.Thermistor().at((20.5, -6.0)).right().length(2.2).label("RT1 10 k B3435", "top", fontsize=8))
    d.add(elm.Ground())
    note(d, (19, -7.4), "On the blade, 80 mm deep.\nReference R403 is on the node (N4).")
    note(d, (0, -7.0), "Build: 1.6 mm FR4, ENIG, electrode on inner layers or under solder mask;\n"
                       "conformal coat the blade, pot the head (PU). No metal exposed to soil.\n"
                       "Calibration points dry and wet per soil: measurement H-M5.")
    return d


def sheet_node_test():
    d = schemdraw.Drawing(show=False)
    d.config(fontsize=10, unit=2, lw=1.1, color=INK)
    box_title(d, (0, 10.4), "Test points (bed-of-nails jig and bench)")
    tps = ["VBAT_RAW", "VSYS", "V3", "VRES", "VHOLD", "VSTK", "OUT1", "OUT2", "IPROPI", "UART_TX", "UART_RX",
           "SWDIO", "SWDCLK", "nRESET", "FLOW_IN", "WET"]
    for i, n in enumerate(tps):
        testpoint(d, (2.5 + (i // 8) * 7.5, 9.0 - (i % 8) * 1.1), n, f"TP{301 + i}")
    note(d, (0, -0.6), "All on the bottom side, 1.0 mm pads, 2.54 mm grid for a pogo-pin jig.\n"
                       "Jig test: rails, sleep current, valve pulse into a 4.8 Ω dummy, stake into 100 pF / 470 pF.")

    box_title(d, (17, 10.4), "Mechanical")
    for i, (n, t) in enumerate([("MH1", "M3, to GND"), ("MH2", "M3, to GND"), ("MH3", "M3, isolated (antenna end)"),
                                ("MH4", "M3, isolated (antenna end)")]):
        d.add(elm.Dot(open=True).at((18, 9.0 - i * 1.1)).label(f"{n}  {t}", "right", fontsize=9))
    for i, n in enumerate(["FID1", "FID2", "FID3"]):
        d.add(elm.Dot().at((18, 4.4 - i * 0.9)).label(f"{n}  fiducial 1 mm", "right", fontsize=9))
    note(d, (17, 1.0), "No GND copper and no plated holes\nunder the antenna keep-out.")

    box_title(d, (0, -2.6), "Assembly variants (fit table)")
    rows = [("Ref", "Z", "M", "P"),
            ("U201 MDBT50Q-1MV2", "fit", "fit or -U1MV2", "fit"),
            ("U101 U102 U103 U104", "fit", "fit", "U101 U103"),
            ("U301 U302 C301–C304 J301 D301", "fit", "fit", "DNP"),
            ("J401 Q401 R401–R403 C401", "fit", "DNP", "DNP"),
            ("J402 R404 R405 C402", "fit", "fit", "DNP"),
            ("U401 SHT40, U402 ESD", "fit", "fit", "fit"),
            ("U501 U502 J501 L501 R501–R503", "DNP", "DNP", "fit"),
            ("Firmware board target", "dewly_node_z", "dewly_node_m", "dewly_probe")]
    for i, r in enumerate(rows):
        y = -3.8 - i * 0.8
        for k, (txt, x) in enumerate(zip(r, (0.2, 9.5, 13.5, 18.5))):
            d.add(elm.Label().at((x, y)).label(txt, fontsize=9 if i else 10, color=INK if i else LEAF,
                                               halign="left"))
    note(d, (0, -11.6), "Variant by BOM only: one Gerber set, one stencil. Board target names are proposals for nrf-develop.")
    return d


def sheet_hub_ui():
    d = schemdraw.Drawing(show=False)
    d.config(fontsize=10, unit=2, lw=1.1, color=INK)
    box_title(d, (0, 10.4), "Two status lights: D401 Wi-Fi, D404 Nodes (common anode, light pipes)")
    for k, (led, x0, rb) in enumerate((("D401", 1.8, 403), ("D404", 7.4, 408))):
        for i, c in enumerate(("R", "G", "B")):
            y = 9.0 - i * 1.9
            d.add(elm.Tag(width=2.5).at((x0, y)).left().label(f"LED{k + 1}_{c}", fontsize=9).color(NETC))
            d.add(elm.Resistor().at((x0, y)).right().length(1.4).label(f"R{rb + i} {'1 k' if c == 'R' else '680'}", "top", fontsize=8))
            d.add(elm.LED().right().length(1.4).label(f"{led}{c}", "bottom", fontsize=8).reverse())
            d.add(elm.Line().right().length(0.3))
        d.add(elm.Line().at((x0 + 3.1, 9.0)).to((x0 + 3.1, 5.2)))
        d.add(elm.Vdd().at((x0 + 3.1, 9.0)).label("3V3", fontsize=9).color(PWR))

    box_title(d, (0, 3.75), "Buzzer driver (low side)")
    bz = chip(d, (3.0, 0.2), "BZ401", "magnetic buzzer", left=["+"], right=["-"])
    pins(d, bz, {"+": "3V3", "-": "BZ_DRV"})
    series(d, (1.8, -1.2), "BZ_DRV", elm.Diode, "D402 flyback", "3V3", length=2.0)
    q = chip(d, (3.0, -5.0), "Q401", "2N7002", left=["G"], right=["D"], bot=["S"])
    pins(d, q, {"G": "Q_G", "D": "BZ_DRV", "S": "GND"})
    series(d, (2.0, -8.4), "BUZZER", elm.Resistor, "R406 100", "Q_G", length=1.8)
    shunt(d, (11.0, -8.4), "Q_G", [(elm.Resistor, "R407\n100 k")])

    box_title(d, (13, 10.4), "ESD on everything the user can touch")
    e = chip(d, (17, 5.0), "U402", "TPD4E05U06", left=["IO1", "IO2", "IO3", "IO4"], bot=["GND"])
    pins(d, e, {"IO1": "USB_DP", "IO2": "USB_DN", "IO3": "BTN_STOP", "IO4": "BTN_PAIR", "GND": "GND"})
    shunt(d, (23.5, 8.4), "BTN_STOP", [(elm.Capacitor, "C405\n10 n")])
    shunt(d, (23.5, 5.6), "BTN_PAIR", [(elm.Capacitor, "C406\n10 n")])
    note(d, (13, 2.4), "Buttons use internal pull-ups; 10 nF debounce. STOP ALL also wakes the CPU (GPIO sense).")

    box_title(d, (13, 0.6), "Expansion J403 (rain gauge, pump relay later)")
    x = chip(d, (17.5, -4.8), "J403", "1.27 mm 2 × 5", left=["1 3V3", "2 5V_EXP", "3 SDA", "4 SCL", "5 GND"],
             right=["6 EXP_TX", "7 EXP_RX", "8 EXP_IO1", "9 EXP_IO2", "10 EXP_IO3"])
    pins(d, x, {"1 3V3": "3V3", "2 5V_EXP": "5V_EXP", "3 SDA": "SDA", "4 SCL": "SCL", "5 GND": "GND",
                "6 EXP_TX": "EXP_TX", "7 EXP_RX": "EXP_RX", "8 EXP_IO1": "EXP_IO1", "9 EXP_IO2": "EXP_IO2",
                "10 EXP_IO3": "EXP_IO3"})
    series(d, (2.0, -10.0), "5V", elm.Fuse, "F102 PTC 0.2 A", "5V_EXP", length=1.8)
    note(d, (0, -11.0), "Expansion IO lines get 100 Ω series resistors\nat the module side (R411–R415).")

    box_title(d, (0, -12.6), "Antennas and hub test points")
    for i, (n, t) in enumerate([("ANT1", "u.FL → 150 mm pigtail → RP-SMA bulkhead → 3 dBi dipole"),
                                ("ANT2", "u.FL → dual-band 2.4/5 GHz FPC antenna on the inner wall")]):
        d.add(elm.Antenna().at((1.5, -14.0 - i * 1.8)).label(f"{n}  {t}", "right", fontsize=9))
    for i, n in enumerate(["5V", "3V3", "VRTC", "EXP_TX", "SWDIO", "SWDCLK"]):
        testpoint(d, (18 + (i // 3) * 7.0, -13.8 - (i % 3) * 1.1), n, f"TP{401 + i}")
    return d


SHEETS = [
    ("N1", "DWL-NODE · power: cells, 3.3 V, hold-up", sheet_node_power),
    ("N2", "DWL-NODE · MCU module, crystal, SWD", sheet_node_mcu),
    ("N3", "DWL-NODE · valve drive: charger, reserve, H-bridge", sheet_node_valve),
    ("N4", "DWL-NODE · stake, flow, sensors, button, expansion", sheet_node_io),
    ("N5", "DWL-NODE · probe option (variant P)", sheet_node_probe),
    ("N6", "DWL-NODE · test points, mechanical, assembly variants", sheet_node_test),
    ("S1", "DWL-STAKE · capacitive wetness and soil temperature", sheet_stake),
    ("H1", "DWL-HUB · power in, 3.3 V, RTC, buttons, USB", sheet_hub_power),
    ("H2", "DWL-HUB · combo module (nRF5340 + nRF7002), flash, temperature", sheet_hub_radio),
    ("H3", "DWL-HUB · status LED, buzzer, ESD, expansion, antennas, test points", sheet_hub_ui),
]


def frame(svg_inner, sheet, title, idx, total):
    """Wrap a schemdraw SVG in an A3-like frame with a Dewly title block."""
    w = float(re.search(r'width="([\d.]+)(?:pt)?"', svg_inner).group(1))
    h = float(re.search(r'height="([\d.]+)(?:pt)?"', svg_inner).group(1))
    svg_inner = re.sub(r'width="([\d.]+)pt"', r'width="\1"', svg_inner, count=1)
    svg_inner = re.sub(r'height="([\d.]+)pt"', r'height="\1"', svg_inner, count=1)
    body = re.sub(r"<\?xml[^>]*>", "", svg_inner)
    body = re.sub(r"<svg ", f'<svg x="40" y="70" ', body, count=1)
    W, H = max(w + 80, 1500), h + 190
    tb_y = H - 86
    from html import escape
    out = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}" width="{W:.0f}" height="{H:.0f}">
<rect width="{W:.0f}" height="{H:.0f}" fill="#FFFFFF"/>
<rect x="12" y="12" width="{W - 24:.0f}" height="{H - 24:.0f}" fill="none" stroke="{INK}" stroke-width="1.5"/>
<text x="32" y="48" font-family="Inter, Arial, sans-serif" font-size="22" font-weight="800" fill="{INK}">{escape(title)}</text>
{body}
<rect x="{W - 560:.0f}" y="{tb_y:.0f}" width="536" height="72" fill="#F3F8F5" stroke="{INK}" stroke-width="1"/>
<text x="{W - 544:.0f}" y="{tb_y + 24:.0f}" font-family="Inter, Arial, sans-serif" font-size="15" font-weight="800" fill="{LEAF}">Dewly · initial schematic · rev A draft</text>
<text x="{W - 544:.0f}" y="{tb_y + 46:.0f}" font-family="Inter, Arial, sans-serif" font-size="12" fill="{QUIET}">Sheet {sheet} ({idx}/{total}) · {DATE} · not for production</text>
<text x="{W - 544:.0f}" y="{tb_y + 63:.0f}" font-family="Inter, Arial, sans-serif" font-size="12" fill="{QUIET}">Open hardware licence not chosen yet</text>
<text x="32" y="{H - 52:.0f}" font-family="Inter, Arial, sans-serif" font-size="12" fill="{QUIET}">Net labels with the same name are connected. Orange labels are power rails.</text>
<text x="32" y="{H - 34:.0f}" font-family="Inter, Arial, sans-serif" font-size="12" fill="{QUIET}">Values marked open in hardware/README.md wait for measurements H-M1 to H-M6.</text>
</svg>'''
    return out


SLUG = {"C1": "node-radio", "C2": "hub-radio", "C3": "node-power-parts", "C4": "node-valve-parts",
        "C5": "node-io-parts", "C6": "probe-parts", "C7": "hub-parts", "L1": "node-floorplan", "L2": "hub-floorplan"}


def main():
    import cairosvg
    import make_component_sheets as mcs
    total = len(SHEETS) + mcs.COUNT
    pdfs = []
    for i, (sid, title, fn) in enumerate(SHEETS, 1):
        d = fn()
        raw = d.get_imagedata("svg").decode()
        svg = frame(raw, sid, f"{sid} – {title}", i, total)
        base = os.path.join(OUT, f"{sid}-{fn.__name__.replace('sheet_', '').replace('_', '-')}")
        with open(base + ".svg", "w") as f:
            f.write(svg)
        cairosvg.svg2png(bytestring=svg.encode(), write_to=base + ".png", output_width=2400)
        cairosvg.svg2pdf(bytestring=svg.encode(), write_to=base + ".pdf")
        pdfs.append(base + ".pdf")
    for sid, svg in mcs.build(len(SHEETS) + 1, total):
        base = os.path.join(OUT, f"{sid}-{SLUG[sid]}")
        with open(base + ".svg", "w") as f:
            f.write(svg)
        cairosvg.svg2png(bytestring=svg.encode(), write_to=base + ".png", output_width=2200)
        cairosvg.svg2pdf(bytestring=svg.encode(), write_to=base + ".pdf")
        pdfs.append(base + ".pdf")
    from pypdf import PdfWriter
    wr = PdfWriter()
    for p in pdfs:
        wr.append(p)
    wr.write(os.path.join(OUT, "dewly-schematics-revA.pdf"))
    for p in pdfs:
        os.remove(p)


if __name__ == "__main__":
    main()
