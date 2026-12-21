"""Generate the labelled hardware block diagrams for Dewly.

    python3 hardware/renders/make_blocks.py

Writes SVG (source of truth) and PNG (for docs) next to this script.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from svgkit import (Svg, INK, QUIET, LEAF, WATER, DAWN, SIGNAL, ANALOG, RF, STOP, CARD, LINE, MONO)  # noqa: E402

OUT = os.path.dirname(os.path.abspath(__file__))

LEGEND = [
    (RF, "7 5", 2.2, "Bluetooth LE (Coded PHY, 125 kbit/s)"),
    ("#1F6F8B", "2 4", 2.2, "Wi-Fi 2.4 GHz, MQTT"),
    (WATER, None, 7, "Water"),
    (DAWN, None, 2.5, "Power"),
    (STOP, None, 2.5, "Valve pulse (9 V)"),
    (SIGNAL, None, 2, "Digital signal / bus"),
    (ANALOG, None, 2, "Analog signal"),
]


def water(s, pts, arrow=True):
    s.poly(pts, color=WATER, sw=7, arrow=None)
    if arrow:
        (x1, y1), (x2, y2) = pts[-2], pts[-1]
        s.poly([(x1, y1), (x2, y2)], color=WATER, sw=2, arrow="water")


def valve(s, x, y, label="V", sub="Hunter 458200", side=False):
    """Valve symbol centred at x,y on a water line; side=True puts the tag left of it."""
    s.path(f"M{x - 16},{y - 12} L{x + 16},{y + 12} L{x + 16},{y - 12} L{x - 16},{y + 12} Z",
           color=INK, sw=1.8, fill=CARD)
    s.rect(x - 9, y - 34, 18, 16, fill=CARD, stroke=STOP, sw=1.8, r=3)
    s.path(f"M{x},{y - 18} L{x},{y - 6}", color=STOP, sw=1.8)
    if side:
        s.text(x - 24, y + 4, label, size=11, anchor="end", weight=700)
        return
    s.text(x, y + 30, label, size=11, anchor="middle", weight=700)
    if sub:
        s.text(x, y + 44, sub, size=10, anchor="middle", color=QUIET)


def system():
    s = Svg(1800, 1170)
    s.text(40, 46, "Dewly – hardware architecture: system view", size=26, weight=800)
    s.text(40, 70, "Draft rev A, 21 Dec 2026 · one board design for every battery device (DWL-NODE), one for the hub (DWL-HUB)",
           size=14, color=QUIET)

    # ---------------- house ----------------
    s.frame(40, 92, 430, 340, "HOUSE (indoors)")
    s.block(64, 130, 380, 78, "Wi-Fi router", ["2.4 GHz access point, WPA2/WPA3"], accent="#1F6F8B")
    s.block(64, 222, 380, 92, "Home Assistant", ["Mosquitto MQTT broker, discovery,", "rain + temperature forecast (HAS-1)"],
            accent="#1F6F8B")
    s.block(64, 328, 380, 84, "Phone app (iPhone, Android)", ["over the home network; over Bluetooth", "near the hub when Wi-Fi is down"],
            accent="#1F6F8B")

    # ---------------- outdoor wall: hub ----------------
    s.frame(520, 92, 600, 470, "OUTSIDE WALL, under the eaves")
    hub = s.block(548, 130, 360, 300, "Garden hub", [
        "U201 Raytac MDBT50Q-U1MV2 (nRF52840)",
        "   + external 2.4 GHz antenna, 3 dBi",
        "U202 Raytac AN7002Q (nRF7002, Wi-Fi 6)",
        "U203 MX25R6435F, 8 MB QSPI flash",
        "U204 RV-3028-C7 RTC + backup cap (G5)",
        "U205 SHT40 air temperature (frost F6)",
        "SW1 STOP ALL (G2) · SW2 pair · RGB LED",
        "USB-C service port (inside, DFU, console)",
        "U101 TLV62569 5 V → 3.3 V, 2 A",
        "IP66 box, ASA, vent membrane",
    ], ref="DWL-HUB", part="board DWL-HUB rev A")
    s.block(936, 130, 160, 120, "Outdoor socket", ["RCD 30 mA (G11)", "fitted by an", "electrician"], accent=DAWN)
    s.block(936, 290, 160, 140, "5 V adapter", ["outdoor rated,", "5 V 2 A, SELV", "only 5 V enters", "the box (HUB-18)"], accent=DAWN)
    s.path("M1016,250 L1016,290", color=DAWN, sw=3, arrow="dawn")
    s.label(1016, 274, "230 V AC", color=DAWN, size=11)
    s.path("M936,360 L908,360", color=DAWN, sw=3, arrow="dawn")
    s.label(922, 382, "5 V", color=DAWN, size=11)
    # antenna
    s.path("M880,130 L880,100", color=INK, sw=3)
    s.path("M872,100 L888,100", color=INK, sw=3)
    s.text(890, 122, "BLE antenna", size=11, color=QUIET)

    # Wi-Fi and phone links
    s.path("M548,170 C500,170 500,170 444,170", color="#1F6F8B", sw=2.4, dash="2 4")
    s.label(496, 160, "Wi-Fi + MQTT", color="#1F6F8B", size=11)
    s.path("M548,390 C500,390 490,380 444,372", color=RF, sw=2.2, dash="7 5")
    s.label(494, 404, "BLE (setup)", color=RF, size=11)

    # ---------------- soil probe ----------------
    s.frame(1160, 92, 600, 470, "CARRIED FROM BED TO BED")
    s.block(1188, 130, 330, 220, "Soil probe", [
        "DWL-NODE, assembly variant P",
        "+ U501 TPS61023 5 V boost (switched)",
        "+ U502 THVD1410 RS-485 transceiver",
        "Sensor: DFRobot SEN0604",
        "moisture, temperature, EC, pH",
        "Modbus RTU, 5 V while measuring",
        "2 × AA, never touches water (PRB-4)",
    ], accent="#E07B39", ref="variant P", part="DWL-NODE-P")
    # probe pins
    for i, xx in enumerate([1560, 1590, 1620, 1650]):
        s.path(f"M{xx},{300} L{xx},{420}", color="#8A9BA0", sw=4)
    s.rect(1540, 220, 130, 84, fill="#2A3B3D", stroke=INK, r=6)
    s.text(1605, 252, "SEN0604", size=12, color="#FFFFFF", anchor="middle", weight=700)
    s.text(1605, 270, "IP68 head", size=11, color="#CFE3DE", anchor="middle")
    s.text(1605, 445, "steel pins in the bed", size=11, color=QUIET, anchor="middle")
    s.path("M1518,260 L1540,260", color=SIGNAL, sw=2)
    s.label(1530, 236, "RS-485", color=SIGNAL, size=10)

    # ---------------- cellar ----------------
    s.frame(40, 600, 640, 490, "CELLAR or other frost-free place (F7)")
    # source
    s.block(64, 640, 190, 112, "Water source", ["mains (backflow", "protection, INS-2)", "or well / pump"], accent=WATER)
    s.block(64, 780, 190, 84, "Hand tap + filter", ["INS-6, before", "every valve"], accent=WATER)
    water(s, [(159, 752), (159, 780)])
    # main valve nodes
    s.block(300, 640, 350, 150, "Main valve node M1, outdoor", [
        "DWL-NODE, variant M (no stake)",
        "U301 DRV8876 · 0.25 F reserve",
        "lawn-size valve + flow meter",
        "MDBT50Q-U1MV2 if the cellar wall",
        "needs an external antenna (INS-10)",
    ], ref="variant M", part="DWL-NODE-M")
    s.block(300, 860, 350, 120, "Main valve node M2, greenhouse", [
        "DWL-NODE, variant M",
        "frost-free branch (F3, INS-4)",
        "stays on in winter",
    ], ref="variant M", part="DWL-NODE-M")
    # water from filter to M1, M2
    water(s, [(254, 822), (280, 822), (280, 1030), (420, 1030)], arrow=False)
    water(s, [(280, 822), (420, 822)], arrow=False)
    valve(s, 455, 822, "MV1", None)
    valve(s, 455, 1030, "MV2", None)
    s.path("M455,790 L455,788", color=STOP)
    s.path("M455,788 L455,790", color=STOP)
    s.path("M455,790 L455,800", color=STOP, sw=2.2)
    s.path("M560,980 L560,1000 L455,1000 L455,1006", color=STOP, sw=2.2)
    # flow sensors on main line
    s.circle(530, 822, 13, stroke=ANALOG)
    s.text(530, 826, "F", size=11, anchor="middle", color=ANALOG, weight=700)
    s.circle(530, 1030, 13, stroke=ANALOG)
    s.text(530, 1034, "F", size=11, anchor="middle", color=ANALOG, weight=700)
    water(s, [(471, 822), (517, 822)], arrow=False)
    water(s, [(543, 822), (760, 822)], arrow=True)
    water(s, [(471, 1030), (517, 1030)], arrow=False)
    water(s, [(543, 1030), (1560, 1030)], arrow=True)
    s.label(620, 846, "outdoor pipe, falls to the garden", color=WATER, size=11)
    s.label(620, 1054, "frost-free greenhouse branch", color=WATER, size=11)

    # ---------------- garden ----------------
    s.frame(720, 600, 1040, 490, "GARDEN (outdoor zones, up to 16)")
    water(s, [(760, 822), (1700, 822)], arrow=False)
    zones = [
        (790, "Zone node Z1", "bed, drip or sprinkler", "Z1"),
        (1100, "Zone node Z2", "lawn part, larger valve", "Z2"),
        (1410, "Zone node Z3 … Z16", "same board, same box", "Zn"),
    ]
    for x, title, sub, tag in zones:
        s.block(x, 640, 280, 128, title, [
            "DWL-NODE, variant Z",
            "valve · flow · wetness · air temp",
            sub,
        ], ref="variant Z", part="DWL-NODE-Z")
        vx = x + 140
        water(s, [(vx, 822), (vx, 870)], arrow=False)
        valve(s, vx, 892, tag, None, side=True)
        s.path(f"M{x + 200},768 L{x + 200},858 L{vx},858", color=STOP, sw=2.2)
        s.circle(vx, 940, 11, stroke=ANALOG)
        s.text(vx, 944, "F", size=10, anchor="middle", color=ANALOG, weight=700)
        water(s, [(vx, 904), (vx, 929)], arrow=False)
        water(s, [(vx, 951), (vx, 990)], arrow=True)
        s.path(f"M{x + 250},768 L{x + 250},940 L{vx + 11},940", color=ANALOG, sw=2)
        # stake
        s.rect(x + 22, 920, 16, 60, fill="#E8F1EC", stroke=LEAF, r=3)
        s.path(f"M{x + 30},768 L{x + 30},920", color=ANALOG, sw=2)
        s.text(x + 46, 972, "stake", size=10, color=QUIET)
        s.text(vx + 18, 984, "to beds", size=10, color=QUIET)
    # drain valve
    s.path("M1700,822 L1700,862", color=WATER, sw=5)
    s.circle(1700, 874, 12, fill=CARD, stroke=WATER, sw=2)
    s.text(1700, 878, "D", size=11, anchor="middle", color=WATER, weight=700)
    s.text(1700, 904, "spring drain", size=10, anchor="middle", color=QUIET)
    s.text(1700, 918, "at low points", size=10, anchor="middle", color=QUIET)
    # greenhouse zone
    s.block(1580, 1000, 160, 72, "Zone node Zg", ["greenhouse"], ref="Z", accent=LEAF)

    # BLE links from hub to devices
    s.path("M700,430 L700,470 L475,470 L475,640", color=RF, sw=2, dash="7 5")
    s.path("M700,470 L665,470 L665,920 L650,920", color=RF, sw=2, dash="7 5")
    s.label(560, 462, "BLE through the cellar wall (INS-10)", color=RF, size=11)
    for tx in (1050, 1360, 1670):
        s.path(f"M760,430 L760,490 L{tx},490 L{tx},640", color=RF, sw=2, dash="7 5")
    s.path("M1670,490 L1750,490 L1750,1036 L1740,1036", color=RF, sw=2, dash="7 5")
    s.label(1210, 482, "BLE to zone nodes: up to 50 m open view (D2), 20 links (D4)", color=RF, size=11)
    s.path("M1300,350 L1300,530 L820,530 L820,430", color=RF, sw=2.2, dash="7 5")
    s.label(1060, 546, "BLE: probe reading + quality flag (PRB-2)", color=RF, size=11)
    # legend strip
    s.rect(40, 1106, 1720, 46, fill=CARD, stroke=LINE)
    s.text(58, 1135, "Wires and links", size=13, weight=700)
    x = 190
    for col, dash, sw, name in LEGEND:
        s.path(f"M{x},1130 L{x + 40},1130", color=col, sw=sw, dash=dash)
        s.text(x + 50, 1135, name, size=12)
        x += 60 + int(len(name) * 6.6) + 20
    s.save(os.path.join(OUT, "01-system-hardware.svg"))


def node_board():
    s = Svg(1800, 1180)
    s.text(40, 46, "DWL-NODE rev A – one board, three builds", size=26, weight=800)
    s.text(40, 70, "Z = zone node · M = main valve node (no stake) · P = soil probe (adds RS-485 and 5 V, no valve). "
           "Board 80 × 50 mm, 4 layers, 1.6 mm.", size=14, color=QUIET)
    s.frame(30, 90, 1740, 1060, "«block» DWL-NODE  (inside the IP66 box; the battery bay is a separate sealed compartment)",
            color=LEAF, dash=None, fill="#FBFDFC")

    # power column
    s.block(60, 140, 250, 110, "BT1 battery bay", ["2 × AA, alkaline or lithium", "1.8 … 3.6 V (fresh Li: 3.7 V)", "spring contacts, sealed lid"],
            accent=DAWN, ref="J101")
    s.block(60, 290, 250, 96, "Ideal diode, cell side", ["U103 TI LM66100, 150 nA", "blocks back-feed into the bay", "reversed cells: −6 V standoff"],
            accent=DAWN, ref="U103")
    s.block(60, 430, 250, 128, "Buck-boost 3.0 V", ["U101 TI TPS63900", "75 nA quiescent", "input current limit 50 mA", "VSYS 1.8–5.5 V → V3 = 3.3 V"],
            accent=DAWN, ref="U101")
    s.block(60, 600, 250, 128, "Hold-up path", ["U102 TPS70925 LDO, 2.5 V from VRES", "U104 LM66100 OR into VSYS", "takes over only below 2.5 V:", "cells pulled → MCU runs on"],
            accent=DAWN, ref="U102")
    s.block(60, 770, 250, 110, "Cell monitor", ["R101/R102 10 M / 10 M on the cell side", "→ VBAT_SENSE (AIN3), D102 clamp", "LPCOMP: cells gone → close valve"],
            accent=ANALOG, ref="R101")

    # MCU
    s.block(560, 140, 420, 460, "MCU + radio", [
        "U201 Raytac MDBT50Q-1MV2",
        "nRF52840, 1 MB flash, 256 KB RAM",
        "+8 dBm, BLE 5 Coded PHY (−103 dBm)",
        "chip antenna at the board edge",
        "  → variant M may fit MDBT50Q-U1MV2",
        "     (same footprint, u.FL antenna)",
        "Y201 32.768 kHz crystal (low-power timing)",
        "DC/DC on (REG1), runs from V3 = 3.3 V",
        "",
        "SAADC: wetness, NTC, VRES, VBAT, coil I",
        "GPIOTE + PPI + TIMER: flow pulses",
        "  counted with the CPU asleep",
        "TWIM0: SHT40 + expansion",
        "UARTE1: RS-485 (P) or console pads",
    ], accent=LEAF, ref="U201", part="nRF52840 module")
    s.path("M900,140 L900,112", color=INK, sw=3)
    s.text(910, 120, "chip antenna + keep-out, all layers", size=11, color=QUIET)

    # sensors right
    s.block(1280, 140, 450, 110, "Air temperature + humidity", ["U401 Sensirion SHT40, I²C 0x44", "next to the vent membrane: frost (NOD-9)", "and condensation inside the box"],
            accent=ANALOG, ref="U401")
    s.block(1280, 280, 450, 128, "Wetness stake input  ·  J401 M8 4-pin", ["DWL-STAKE board in the stake (separate PCB)",
                                                                        "capacitive, 1 MHz oscillator + peak detector",
                                                                        "+ 10 k NTC soil temperature",
                                                                        "VSTK switched on 5 ms per reading (Q401)"],
            accent=ANALOG, ref="J401  [Z]")
    s.block(1280, 438, 450, 110, "Flow meter input  ·  J402 M8 4-pin", ["reed-contact pulse meter, needs no power",
                                                                     "1 MΩ pull-up, RC 1 ms, ESD (U402)",
                                                                     "pins 3/4: VSW + spare for a powered sensor later"],
            accent=ANALOG, ref="J402  [Z M]")
    s.block(1280, 578, 450, 96, "Expansion  ·  J403 1.27 mm 8-pin", ["I²C, 2 × GPIO, 1 × AIN, VSW, V3, GND",
                                                                  "room for a pressure sensor or rain gauge"],
            accent=SIGNAL, ref="J403")
    s.block(1280, 704, 450, 96, "User interface", ["SW401 button: pair (5 s) / water 5 min (G1)",
                                                  "D401 bi-colour LED behind a light pipe"],
            accent=SIGNAL, ref="SW401")
    s.block(1280, 830, 450, 96, "Service", ["J201 Tag-Connect TC2030 SWD (no part fitted)",
                                           "TP: V3, VSYS, VRES, VBAT, TX, RX, OUT1, OUT2"],
            accent=SIGNAL, ref="J201")

    # valve chain bottom
    s.block(400, 640, 250, 128, "9 V charger", ["U301 TI TPS61040 boost", "from VSYS, EN by GPIO", "VRES set to 9.0 V", "filled right before watering"],
            accent=STOP, ref="U301  [Z M]")
    s.block(690, 640, 250, 128, "Energy reserve", ["C301–C304 4 × 1 F 2.7 V EDLC", "in series = 0.25 F, 10.8 V", "R301–R304 balancing", "VRES_SENSE divider (AIN2)"],
            accent=STOP, ref="C301  [Z M]")
    s.block(980, 640, 250, 128, "H-bridge", ["U302 TI DRV8876", "4.5–37 V, 3.5 A peak", "sleep 0.75 µA", "IPROPI → coil current (AIN4)"],
            accent=STOP, ref="U302  [Z M]")
    s.block(980, 830, 250, 110, "Valve output · J301", ["2-pin pluggable, 2.5 mm²", "D301 SMAJ12CA surge TVS", "Hunter 458200: 4.8 Ω, 6–9 V"],
            accent=STOP, ref="J301  [Z M]")
    # probe option
    s.block(400, 830, 530, 110, "Probe option  [P only, not fitted on Z and M]", [
        "U501 TI TPS61023 boost, 5 V for the sensor while measuring",
        "U502 TI THVD1410 RS-485, J501 4-pin to SEN0604 (VCC, GND, A, B)",
    ], accent="#E07B39", ref="U501/U502  [P]")

    # wires: power
    s.path("M185,250 L185,290", color=DAWN, sw=3, arrow="dawn")
    s.label(185, 272, "VBAT_RAW", color=DAWN, size=11, family=MONO)
    s.path("M185,386 L185,430", color=DAWN, sw=3, arrow="dawn")
    s.label(185, 410, "VSYS", color=DAWN, size=11, family=MONO)
    s.path("M310,500 L560,500", color=DAWN, sw=3, arrow="dawn")
    s.label(440, 492, "V3 = 3.3 V", color=DAWN, size=11, family=MONO)
    s.path("M310,664 L355,664 L355,520 L310,520", color=DAWN, sw=2.5, arrow="dawn")
    s.label(355, 590, "VSYS", color=DAWN, size=11, family=MONO)
    s.path("M310,360 L372,360 L372,704 L400,704", color=DAWN, sw=3, arrow="dawn")
    s.label(372, 340, "VSYS", color=DAWN, size=11, family=MONO)
    s.path("M650,704 L690,704", color=DAWN, sw=3, arrow="dawn")
    s.path("M940,704 L980,704", color=DAWN, sw=3, arrow="dawn")
    s.path("M815,768 L815,795 L340,795 L340,700 L310,700", color=DAWN, sw=2.5, dash="5 4", arrow="dawn")
    s.label(560, 812, "VRES → hold-up LDO (only when the cells are gone)", color=DAWN, size=11)
    s.path("M1105,768 L1105,830", color=STOP, sw=3, arrow="stop")
    s.label(1105, 800, "OUT1 / OUT2", color=STOP, size=11, family=MONO)

    # wires: MCU bottom
    s.path("M310,845 L388,845 L388,616 L580,616 L580,600", color=ANALOG, sw=2, arrow="ana")
    s.label(470, 610, "VBAT_SENSE, LPCOMP", color=ANALOG, size=11, family=MONO)
    s.path("M630,600 L630,640", color=SIGNAL, sw=2, arrow="sig")
    s.label(668, 630, "CHG_EN", color=SIGNAL, size=11, family=MONO)
    s.path("M815,640 L815,600", color=ANALOG, sw=2, arrow="ana")
    s.label(815, 624, "VRES_SENSE", color=ANALOG, size=11, family=MONO)
    s.path("M900,600 L900,618 L1080,618 L1080,640", color=SIGNAL, sw=2, arrow="sig")
    s.label(1010, 634, "IN1, IN2, nSLEEP", color=SIGNAL, size=11, family=MONO)
    s.path("M1200,640 L1200,608 L945,608 L945,600", color=ANALOG, sw=2, arrow="ana")
    s.label(1200, 600, "IPROPI", color=ANALOG, size=11, family=MONO)
    s.path("M930,885 L965,885 L965,600", color=SIGNAL, sw=2, arrow="sig", arrow_start=True)
    s.label(930, 958, "UART1, DE/RE, 5V_EN (probe)", color=SIGNAL, size=11, family=MONO, anchor="end")
    s.path("M930,950 L965,950 L965,885", color=SIGNAL, sw=0.01)

    # wires: MCU right side
    for y, name, col, arr in [(195, "I²C SDA/SCL", SIGNAL, "sig"), (330, "WET, NTC (AIN0, AIN1) · VSTK_EN", ANALOG, "ana"),
                              (490, "FLOW_IN (GPIOTE)", ANALOG, "ana")]:
        s.path(f"M980,{y} L1280,{y}", color=col, sw=2, arrow=arr, arrow_start=True)
        s.label(1130, y - 8, name, color=col, size=11, family=MONO)
    for y in (626, 752, 878):
        s.path(f"M1280,{y} L1255,{y}", color=SIGNAL, sw=2)
    s.path("M1255,878 L1255,560 L980,560", color=SIGNAL, sw=2.4, arrow="sig", arrow_start=True)
    s.label(1118, 552, "J403 bus · BTN, LEDs · SWD", color=SIGNAL, size=11, family=MONO)

    # outside the box
    s.block(60, 960, 330, 160, "Outside the box", ["DWL-STAKE in the soil, 1 m cable, M8",
                                                  "reed flow meter on the zone pipe, M8",
                                                  "latching valve on 2 wires, up to 10 m",
                                                  "antenna faces the hub, 30 cm above",
                                                  "ground (NOD-11)"], accent=QUIET)
    s.block(430, 980, 800, 140, "Energy per year, first estimate (to measure: H-M1 … H-M4)", [
        "Reserve: charged 0 → 9 V once a day = 10 J, 85 % → ~400 mAh  ·  two 250 ms pulses from one fill",
        "BLE linked + sleep: 20 µA average → 175 mAh  ·  sensors, hourly → 10 mAh  ·  always-on parts ≈ 0.7 µA → 6 mAh",
        "Total ≈ 600 mAh / year watering every day; target NOD-10 ≤ 1,000 mAh; AA alkaline counted as 2,000 mAh",
        "0.25 F at 9 V into 4.8 Ω + 1 Ω: 7.6 V after the open pulse, 6.4 V after the close pulse (458200 needs ≥ 6 V)",
    ], accent=LEAF)
    s.rect(1280, 960, 450, 160, fill=CARD, stroke=LINE)
    s.text(1296, 984, "Wires", size=13, weight=700)
    for i, (col, dash, sw, name) in enumerate([(DAWN, None, 3, "Power rail"), (STOP, None, 3, "Valve pulse"),
                                               (SIGNAL, None, 2, "Digital"), (ANALOG, None, 2, "Analog"),
                                               (DAWN, "5 4", 2.5, "Hold-up (only when cells are gone)")]):
        y2 = 1008 + 22 * i
        s.path(f"M1296,{y2 - 4} L1340,{y2 - 4}", color=col, sw=sw, dash=dash)
        s.text(1352, y2, name, size=12)
    s.save(os.path.join(OUT, "02-node-board-blocks.svg"))


def hub_board():
    s = Svg(1800, 1060)
    s.text(40, 46, "DWL-HUB rev A – garden hub board", size=26, weight=800)
    s.text(40, 70, "Board 100 × 70 mm, 4 layers. Mains stays outside the box: only 5 V SELV comes in (HUB-18). "
           "Two modules, two antennas, apart.", size=14, color=QUIET)
    s.frame(30, 90, 1740, 950, "«block» DWL-HUB  (IP66 wall box)", color=LEAF, dash=None, fill="#FBFDFC")

    s.block(60, 140, 290, 128, "Power in · J101", ["cable gland M16, 2-wire", "F101 PTC 1.1 A, D101 SMAJ6.5A TVS",
                                               "Q101 reverse guard", "5 V from the outdoor adapter"], accent=DAWN, ref="J101")
    s.block(60, 310, 290, 110, "3.3 V regulator", ["U101 TI TLV62569, 2 A buck", "nRF7002 peaks ~260 mA in TX",
                                                 "C: 2 × 22 µF out, ferrite to RF"], accent=DAWN, ref="U101")
    s.block(60, 460, 290, 110, "USB-C service · J102", ["inside, behind the lid", "bench power, console, DFU",
                                                       "D102 ideal-diode OR with 5 V in"], accent=DAWN, ref="J102")
    s.block(60, 610, 290, 128, "Real-time clock", ["U204 Micro Crystal RV-3028-C7", "45 nA, I²C 0x52",
                                                 "C204 0.1 F backup: > 24 h (G5)", "summer time in firmware"], accent=SIGNAL, ref="U204")

    s.block(560, 140, 460, 360, "Host MCU + Bluetooth", [
        "U201 Raytac MDBT50Q-U1MV2 (nRF52840)",
        "u.FL → bulkhead RP-SMA → 3 dBi dipole",
        "BLE central: 18 nodes + probe + phone = 20",
        "Coded PHY to every node (HUB-14)",
        "",
        "QSPI → U203 8 MB flash (history, images)",
        "SPIM3 32 MHz → U202 nRF7002 (Wi-Fi)",
        "3-wire coexistence with the nRF7002",
        "TWIM0 → RTC, SHT40, expansion",
        "USBD → J102 (CDC console, DFU)",
        "Y201 32.768 kHz crystal",
    ], accent=LEAF, ref="U201", part="nRF52840 module")
    s.block(1260, 140, 470, 200, "Wi-Fi companion", [
        "U202 Raytac AN7002Q (nRF7002), chip antenna",
        "Wi-Fi 6, 2.4 + 5 GHz, WPA3, pre-certified",
        "at the opposite board edge from U201's",
        "antenna feed: ≥ 60 mm apart, cross-polarised",
        "IOVDD 3.3 V, VBAT 3.3 V, BUCKEN + IOVDD_EN",
        "from host GPIOs (Wi-Fi fully off when idle)",
    ], accent="#1F6F8B", ref="U202", part="nRF7002 module")
    s.block(1260, 380, 470, 110, "Flash", ["U203 Macronix MX25R6435F, 8 MB, QSPI",
                                          "2 years of history (G16) + 2 firmware slots (G8)"], accent=SIGNAL, ref="U203")
    s.block(1260, 530, 470, 110, "Outdoor air temperature", ["U205 Sensirion SHT40 on a board tongue",
                                                          "behind the vent: one more frost reading (HUB-19)"],
            accent=ANALOG, ref="U205")
    s.block(1260, 680, 470, 150, "User interface", ["SW401 STOP ALL, red, recessed, IP67 (G2)",
                                                   "   closes every valve within 10 s",
                                                   "SW402 pair · D401 RGB status LED, light pipe",
                                                   "BZ401 small buzzer for STOP and pairing"],
            accent=STOP, ref="SW401")
    s.block(560, 560, 460, 110, "Expansion · J403", ["I²C, UART, 3 × GPIO, 3.3 V, 5 V",
                                                    "rain gauge, pump relay board later (G18)"], accent=SIGNAL, ref="J403")
    s.block(560, 710, 460, 110, "Service", ["J201 Tag-Connect TC2030 SWD",
                                           "test points: 5 V, 3.3 V, VBAT_RTC, UART"], accent=SIGNAL, ref="J201")

    # wires
    s.path("M205,268 L205,310", color=DAWN, sw=3, arrow="dawn")
    s.label(205, 290, "5V_IN", color=DAWN, size=11, family=MONO)
    s.path("M350,515 L380,515 L380,290 L350,290", color=DAWN, sw=3, arrow="dawn")
    s.label(380, 400, "5V_USB", color=DAWN, size=11, family=MONO)
    s.path("M350,365 L560,365", color=DAWN, sw=3, arrow="dawn")
    s.label(455, 357, "3V3", color=DAWN, size=11, family=MONO)
    s.path("M450,365 L450,110 L1495,110 L1495,140", color=DAWN, sw=3, arrow="dawn")
    s.label(980, 102, "3V3 → nRF7002 VBAT + IOVDD", color=DAWN, size=11)
    s.path("M1020,200 L1260,200", color=SIGNAL, sw=2.4, arrow="sig", arrow_start=True)
    s.label(1140, 192, "SPI: SCK MOSI MISO CS", color=SIGNAL, size=11, family=MONO)
    s.path("M1020,240 L1260,240", color=SIGNAL, sw=2, arrow="sig", arrow_start=True)
    s.label(1140, 232, "IRQ, BUCKEN, IOVDD_EN", color=SIGNAL, size=11, family=MONO)
    s.path("M1020,280 L1260,280", color=SIGNAL, sw=2, arrow="sig", arrow_start=True)
    s.label(1140, 272, "COEX: REQ, STATUS0, GRANT", color=SIGNAL, size=11, family=MONO)
    s.path("M1020,430 L1260,430", color=SIGNAL, sw=2.4, arrow="sig", arrow_start=True)
    s.label(1140, 422, "QSPI ×6", color=SIGNAL, size=11, family=MONO)
    s.path("M1020,470 L1140,470 L1140,580 L1260,580", color=SIGNAL, sw=2, arrow="sig", arrow_start=True)
    s.label(1140, 520, "I²C", color=SIGNAL, size=11, family=MONO)
    s.path("M1260,750 L1200,750 L1200,490 L1020,490", color=SIGNAL, sw=2, arrow="sig", arrow_start=True)
    s.label(1200, 640, "BTN, LED, BZ", color=SIGNAL, size=11, family=MONO)
    s.path("M350,674 L470,674 L470,470 L560,470", color=SIGNAL, sw=2, arrow="sig", arrow_start=True)
    s.label(470, 690, "I²C + INT", color=SIGNAL, size=11, family=MONO)
    s.path("M790,500 L790,560", color=SIGNAL, sw=2, arrow="sig", arrow_start=True)
    s.path("M560,420 L525,420 L525,765 L560,765", color=SIGNAL, sw=2, arrow="sig", arrow_start=True)
    s.label(525, 790, "SWD", color=SIGNAL, size=11, family=MONO)

    # antennas
    s.block(560, 880, 460, 130, "Antennas", ["ANT1: BLE dipole on top of the box, vertical",
                                            "ANT2: Wi-Fi chip antenna inside, horizontal edge",
                                            "keep them 60 mm apart, ground edge between them",
                                            "measure RSSI to every main valve first (INS-10)"], accent=RF)
    s.block(60, 800, 430, 210, "Outside the box", ["5 V adapter, outdoor rated, on an RCD outlet",
                                                   "router in the house, Wi-Fi 2.4 GHz",
                                                   "nodes, main valves, probe over BLE",
                                                   "phone over BLE for setup",
                                                   "",
                                                   "Power: ~0.5 W average, 1.5 W peak (est.)"], accent=QUIET)
    s.rect(1260, 880, 470, 130, fill=CARD, stroke=LINE)
    s.text(1276, 904, "Wires", size=13, weight=700)
    for i, (col, dash, sw, name) in enumerate([(DAWN, None, 3, "Power rail"), (SIGNAL, None, 2, "Digital / bus"),
                                               (ANALOG, None, 2, "Analog"), (RF, "7 5", 2, "Radio")]):
        y2 = 928 + 22 * i
        s.path(f"M1276,{y2 - 4} L1320,{y2 - 4}", color=col, sw=sw, dash=dash)
        s.text(1332, y2, name, size=12)
    s.save(os.path.join(OUT, "03-hub-board-blocks.svg"))


if __name__ == "__main__":
    system()
    node_board()
    hub_board()
    try:
        import cairosvg
        for fn in sorted(os.listdir(OUT)):
            if fn.endswith(".svg") and fn[:2].isdigit():
                cairosvg.svg2png(url=os.path.join(OUT, fn), write_to=os.path.join(OUT, fn[:-4] + ".png"))
    except ImportError:
        print("cairosvg not installed: SVG only")
