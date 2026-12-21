"""Rendered overviews of the system (A1), logical (A2) and physical (A3) architecture.

    python3 hardware/renders/make_architecture.py

The SysML source of truth is hardware/architecture.md; these posters show the
same elements with every component and connection labelled.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from svgkit import (Svg, INK, QUIET, LEAF, WATER, DAWN, SIGNAL, ANALOG, RF, STOP, CARD, LINE, MONO)  # noqa: E402

OUT = os.path.dirname(os.path.abspath(__file__))
WIFI = "#1F6F8B"
ORANGE = "#E07B39"


def legend_row(s, x, y, items):
    for col, dash, sw, name in items:
        s.path(f"M{x},{y - 4} L{x + 40},{y - 4}", color=col, sw=sw, dash=dash)
        s.text(x + 48, y, name, size=12)
        x += 70 + int(len(name) * 6.7)


def a1():
    s = Svg(1900, 1160)
    s.text(40, 46, "A1 · System architecture: Dewly hardware and what it works with", size=26, weight=800)
    s.text(40, 70, "System of interest in green; external actors around it; every interface labelled with its link ID and the "
           "system function (SF) it serves.", size=14, color=QUIET)
    s.frame(420, 230, 900, 680, "«system» Dewly hardware", color=LEAF, dash=None, fill="#F1F7F3", size=16)
    s.block(735, 275, 270, 140, "Garden hub", ["DWL-HUB · nRF5340 + nRF7002", "rules, schedule, history", "STOP ALL"],
            ref="SF8–SF11", part="×1, outside wall")
    s.block(450, 560, 250, 140, "Main valve nodes", ["DWL-NODE-M", "main valve + flow meter", "in the cellar"],
            ref="SF1–SF3, SF5", part="×2–3")
    s.block(760, 560, 270, 140, "Zone nodes", ["DWL-NODE-Z + DWL-STAKE", "valve, flow, wetness,", "air temperature"],
            ref="SF1–SF6", part="×1–16")
    s.block(1065, 560, 230, 140, "Soil probe", ["DWL-NODE-P + SEN0604", "carried to the beds", "never moves water"],
            ref="SF7", part="×1", accent=ORANGE)
    s.text(445, 858, "SF12 a year on 2 × AA per battery device", size=13, color=QUIET)
    s.text(445, 882, "SF13 outdoors: IP66, UV, frost, ESD", size=13, color=QUIET)
    # externals
    s.block(690, 95, 360, 90, "Router + Home Assistant", ["Wi-Fi access point, MQTT broker, forecast"], accent=WIFI)
    s.block(1100, 95, 210, 90, "Mains socket", ["230 V, RCD 30 mA (G11)"], accent=DAWN)
    s.block(90, 280, 270, 90, "Phone app", ["iPhone, Android: setup, history"], accent=WIFI)
    s.block(90, 460, 270, 100, "Gardener", ["changes cells, presses STOP,", "pairs, waters 5 min"], accent=QUIET)
    s.block(90, 640, 270, 100, "Water source", ["house mains (backflow) or well;", "hand tap + filter (INS-6)"], accent=WATER)
    s.block(640, 985, 430, 90, "Garden soil", ["beds, lawn parts, greenhouse, pots"], accent=LEAF)
    s.block(1100, 985, 220, 90, "Weather", ["air temperature, frost, sun"], accent=ANALOG)
    # links
    s.path("M870,185 L870,275", color=WIFI, sw=2.4, dash="2 4", arrow="sig", arrow_start=True)
    s.label(870, 236, "RF2 Wi-Fi 6 · MQTT · SF9", color=WIFI, size=11)
    s.path("M1205,185 L1205,330 L1005,330", color=DAWN, sw=3, arrow="dawn")
    s.label(1205, 255, "PL6 5 V SELV", color=DAWN, size=11)
    s.path("M360,325 L735,325", color=RF, sw=2.2, dash="7 5", arrow="sig", arrow_start=True)
    s.label(550, 317, "RF3 BLE setup · SF8", color=RF, size=11)
    s.path("M360,510 L420,510", color=INK, sw=2.4, arrow="ink")
    s.label(390, 540, "SF11", color=INK, size=11)
    for x in (575, 895, 1180):
        s.path(f"M870,415 L870,480 L{x},480 L{x},560", color=RF, sw=2.2, dash="7 5", arrow="sig")
    s.label(870, 472, "RF1 BLE Coded PHY, 50 m, 20 links · SF8", color=RF, size=11)
    s.poly([(360, 690), (420, 690), (450, 690)], color=WATER, sw=7)
    s.poly([(440, 690), (450, 690)], color=WATER, sw=2, arrow="water")
    s.label(395, 720, "water", color=WATER, size=11)
    s.poly([(700, 630), (760, 630)], color=WATER, sw=7)
    s.label(730, 612, "water", color=WATER, size=11)
    s.poly([(850, 700), (850, 985)], color=WATER, sw=7)
    s.poly([(850, 975), (850, 985)], color=WATER, sw=2, arrow="water")
    s.label(850, 950, "water · SF1", color=WATER, size=11)
    s.path("M960,985 L960,700", color=ANALOG, sw=2.4, arrow="ana")
    s.label(960, 820, "wetness, soil T · SF4", color=ANALOG, size=11)
    s.path("M1050,985 L1050,760 L1120,760 L1120,700", color=ANALOG, sw=2.4, arrow="ana")
    s.label(1060, 780, "EC, pH · SF7", color=ANALOG, size=11, anchor="start")
    s.path("M1240,985 L1240,910", color=ANALOG, sw=2.4, arrow="ana")
    s.label(1240, 950, "frost · SF6", color=ANALOG, size=11)
    # SF panel
    s.rect(1360, 95, 510, 980, fill=CARD, stroke=LINE)
    s.text(1380, 125, "System functions", size=17, weight=800)
    sfs = [("SF1", "Water a zone on an order (litres + time)"), ("SF2", "End watering alone, without radio"),
           ("SF3", "Always close: cells pulled, start-up, STOP"), ("SF4", "Soil wetness and soil temperature"),
           ("SF5", "Meter water per zone and main valve"), ("SF6", "Air temperature: frost lockout, emptying"),
           ("SF7", "Soil analysis: moisture, T, EC, pH"), ("SF8", "20 garden links, 50 m, through the cellar wall"),
           ("SF9", "Home Assistant over Wi-Fi; work without it"), ("SF10", "Time, schedule, history through power cuts"),
           ("SF11", "At the device: pair, water 5 min, STOP, state"), ("SF12", "A year on two AA cells"),
           ("SF13", "Outdoors: rain, sun, frost, ESD, surges")]
    for i, (k, v) in enumerate(sfs):
        y = 165 + i * 66
        s.rect(1380, y - 22, 64, 30, fill=LEAF, stroke=LEAF, r=6)
        s.text(1412, y - 1, k, size=13, color="#FFFFFF", weight=700, anchor="middle")
        s.text(1456, y - 1, v, size=13)
        s.path(f"M1380,{y + 22} L1850,{y + 22}", color=LINE, sw=1)
    legend_row(s, 60, 1120, [(RF, "7 5", 2.2, "Bluetooth"), (WIFI, "2 4", 2.4, "Wi-Fi"), (WATER, None, 7, "Water"),
                             (DAWN, None, 3, "Power"), (ANALOG, None, 2.4, "Measured quantity"),
                             (INK, None, 2.4, "Human action")])
    s.save(os.path.join(OUT, "A1-system-architecture.svg"))


def lc(s, x, y, w, h, lid, name, lines, accent=LEAF, dash=None):
    s.block(x, y, w, h, name, lines, accent=accent, ref=lid)
    if dash:
        s.rect(x, y, w, h, fill="none", stroke=accent, sw=2, dash=dash)


def a2():
    s = Svg(2000, 1220)
    s.text(40, 46, "A2 · Logical architecture: what has to happen, independent of parts", size=26, weight=800)
    s.text(40, 70, "Logical components (LC) with their flows. The same logic runs in every battery device; the hub adds "
           "coordination, the home gateway and storage.", size=14, color=QUIET)
    s.frame(40, 110, 1240, 740, "«block» BatteryDeviceLogic  (zone node Z, main valve node M, soil probe P)", color=LEAF,
            dash=None, fill="#FBFDFC", size=15)
    W = 230
    lc(s, 70, 160, W, 90, "LC1", "Energy source", ["cells, reverse-safe", "reports cells present"], accent=DAWN)
    lc(s, 360, 160, W, 90, "LC2", "Power conditioning", ["any cell state → 3.3 V"], accent=DAWN)
    lc(s, 650, 160, 280, 380, "LC9", "Device control", ["orders from the hub only", "litres + time limit", "close at every start-up",
                                                         "open only if reserve can close", "frost lockout < 3 °C",
                                                         "cell, flow, sensor faults", "", "inputs: wetness, litres,",
                                                         "air T, coil current,", "reserve charge, cells present"],
       accent=LEAF)
    lc(s, 990, 160, 260, 90, "LC10", "Short-range radio", ["BLE Coded PHY, encrypted"], accent=RF)
    lc(s, 70, 310, W, 100, "LC3", "Energy reserve", ["one open + one close pulse", "reports its charge"], accent=STOP)
    lc(s, 360, 310, W, 100, "LC4", "Hold-up", ["keeps control alive", "when cells are gone"], accent=DAWN)
    lc(s, 990, 300, 260, 90, "LC8", "Environment sensing", ["air T, humidity in the box"], accent=ANALOG)
    lc(s, 70, 460, W, 100, "LC5", "Valve actuation", ["latching coil both ways", "senses coil current"], accent=STOP)
    lc(s, 990, 440, 260, 90, "LC6", "Soil sensing", ["wetness + soil T, 5 ms"], accent=ANALOG)
    lc(s, 990, 580, 260, 90, "LC7", "Flow metering", ["pulses, CPU asleep"], accent=ANALOG)
    lc(s, 650, 600, 280, 90, "LC11", "Local interface", ["button, LED"], accent=SIGNAL)
    lc(s, 990, 720, 260, 100, "LC16", "Soil lab interface", ["5 V + RS-485 to sensor", "probe P only"], accent=ORANGE,
       dash="8 6")
    lc(s, 70, 620, 520, 90, "LC12", "Protection", ["ESD on every outside line, surge on valve wires, reverse cells"],
       accent=QUIET)
    s.block(70, 750, 230, 80, "valve coil", ["outside, 4.8 Ω"], accent=QUIET)
    s.block(360, 750, 230, 80, "stake, flow meter", ["outside, M8"], accent=QUIET)

    # flows battery device
    s.path("M300,205 L360,205", color=DAWN, sw=3, arrow="dawn")
    s.label(330, 196, "energy", color=DAWN, size=10)
    s.path("M185,250 L185,310", color=DAWN, sw=3, arrow="dawn")
    s.label(185, 282, "energy", color=DAWN, size=10)
    s.path("M590,205 L650,205", color=DAWN, sw=3, arrow="dawn")
    s.label(620, 196, "3.3 V", color=DAWN, size=10)
    s.path("M185,410 L185,460", color=STOP, sw=3, arrow="stop")
    s.label(185, 437, "9 V pulse", color=STOP, size=10)
    s.path("M300,360 L360,360", color=DAWN, sw=2.5, dash="5 4", arrow="dawn")
    s.label(330, 350, "cells gone", color=DAWN, size=10)
    s.path("M475,310 L475,250", color=DAWN, sw=2.5, arrow="dawn")
    s.label(475, 282, "2.5 V", color=DAWN, size=10)
    s.path("M650,490 L300,490", color=SIGNAL, sw=2.4, arrow="sig")
    s.label(475, 482, "open / close", color=SIGNAL, size=11)
    s.path("M300,530 L650,530", color=ANALOG, sw=2.2, arrow="ana")
    s.label(475, 548, "coil current", color=ANALOG, size=11)
    s.path("M930,205 L990,205", color=RF, sw=2.4, arrow="sig", arrow_start=True)
    s.label(960, 196, "link", color=RF, size=10)
    s.path("M990,345 L930,345", color=ANALOG, sw=2.2, arrow="ana")
    s.path("M990,485 L930,485", color=ANALOG, sw=2.2, arrow="ana")
    s.path("M1120,580 L1120,560 L800,560 L800,540", color=ANALOG, sw=2.2, arrow="ana")
    s.label(960, 568, "litres", color=ANALOG, size=10)
    s.path("M700,600 L700,540", color=SIGNAL, sw=2.2, arrow="sig", arrow_start=True)
    s.path("M990,770 L960,770 L960,515 L930,515", color=ORANGE, sw=2.2, dash="6 4", arrow="sig", arrow_start=True)
    s.path("M185,560 L185,620", color=QUIET, sw=1.5, dash="3 4")
    s.path("M185,710 L185,750", color=STOP, sw=3, arrow="stop")
    s.label(185, 734, "OUT1/2", color=STOP, size=10)
    s.path("M475,750 L475,710", color=ANALOG, sw=2, arrow="ana")

    # hub
    s.frame(1330, 110, 630, 740, "«block» HubLogic", color=WIFI, dash=None, fill="#F7FBFC", size=15)
    lc(s, 1350, 160, 270, 90, "LC14", "Home gateway", ["Wi-Fi 6, MQTT, Home Assistant"], accent=WIFI)
    lc(s, 1660, 160, 280, 390, "LC13", "Garden coordinator", ["zones, schedules, limits", "start when dry, one zone",
                                                               "at a time", "flow balance main vs zones",
                                                               "frost trend + forecast", "emptying sequence",
                                                               "works without Wi-Fi", "",
                                                               "from LC14: orders, state",
                                                               "from LC11: STOP ALL, pair",
                                                               "with LC15: time, history",
                                                               "from LC8: air T"], accent=LEAF)
    lc(s, 1350, 300, 270, 90, "LC11", "Local interface", ["STOP ALL, pair, RGB, buzzer"], accent=STOP)
    lc(s, 1350, 440, 270, 90, "LC15", "Time and storage", ["RTC 24 h backup, 8 MB flash"], accent=SIGNAL)
    lc(s, 1350, 580, 270, 90, "LC8", "Environment sensing", ["outdoor air T at the hub"], accent=ANALOG)
    lc(s, 1660, 590, 280, 90, "LC10", "Short-range radio", ["20 links, Coded PHY"], accent=RF)
    lc(s, 1660, 730, 280, 90, "LC1 + LC2", "Energy and power", ["5 V SELV → 3.3 V"], accent=DAWN)
    lc(s, 1350, 730, 270, 90, "LC12", "Protection", ["PTC, TVS, ESD on buttons, USB"], accent=QUIET)
    for y, name in ((205, "orders, state"), (345, "STOP ALL, pair"), (485, "schedule, history, time")):
        s.path(f"M1620,{y} L1660,{y}", color=SIGNAL, sw=2.2, arrow="sig", arrow_start=True)
    s.path("M1620,625 L1640,625 L1640,535 L1660,535", color=ANALOG, sw=2.2, arrow="ana")
    s.path("M1800,550 L1800,590", color=SIGNAL, sw=2.2, arrow="sig", arrow_start=True)
    s.label(1800, 572, "orders / reports", color=SIGNAL, size=10)
    # cross link
    s.path("M1250,230 L1305,230 L1305,875 L1950,875 L1950,635 L1940,635", color=RF, sw=2.6, dash="8 6",
           arrow="sig", arrow_start=True)
    s.label(1620, 866, "RF1 · encrypted orders and reports over BLE Coded PHY", color=RF, size=12)

    # functional chains
    s.rect(40, 905, 1920, 290, fill=CARD, stroke=LINE)
    s.text(60, 938, "Functional chains (logical components in order)", size=17, weight=800)
    fcs = [("FC1 Automatic watering", "LC6 wetness → LC9 → LC10 → hub LC13 decides → LC10 → LC9 order → LC3 charge → LC5 open → LC7 litres → LC9 limit → LC5 close → report"),
           ("FC2 Cells pulled while watering", "LC1 cells gone (LPCOMP) → LC9 → LC4 hold-up 2.5 V → LC5 close from LC3"),
           ("FC3 STOP ALL", "hub LC11 → LC13 → LC10 close to every device → LC9 → LC5 close; each device also ends on its own time limit"),
           ("FC4 Frost emptying", "LC8 air T → hub LC13 trend + LC14 forecast → main valve LC5 close and lock → zone LC5 open 30 min → close"),
           ("FC5 Soil analysis", "probe LC11 → LC16 5 V on → RS-485 reading → LC9 quality flag → LC10 → hub LC15 store → app")]
    for i, (k, v) in enumerate(fcs):
        y = 978 + i * 44
        s.rect(60, y - 22, 300, 32, fill="#E3F1E8", stroke=LEAF, r=6)
        s.text(74, y, k, size=13, weight=700)
        s.text(380, y, v, size=13)
    s.save(os.path.join(OUT, "A2-logical-architecture.svg"))


def pc(s, x, y, w, h, title, part, lines, accent, alloc):
    s.block(x, y, w, h, title, lines, accent=accent, part=part)
    s.text(x + w - 10, y + 22, alloc, size=11, color=QUIET, anchor="end", family=MONO)


def a3():
    s = Svg(2000, 1240)
    s.text(40, 46, "A3 · Physical architecture: boards, parts, cables and boxes", size=26, weight=800)
    s.text(40, 70, "Physical components with the logical components they realise [LCn]; physical links PL and radio links RF "
           "with connector, cable and limits.", size=14, color=QUIET)
    # node enclosure
    s.frame(40, 110, 900, 820, "Node enclosure · ASA, IP66, 72 × 46 × 130 mm, two chambers", color=QUIET, dash=None,
            fill="#FAFBFA", size=15)
    s.frame(70, 150, 840, 600, "DWL-NODE PCB · 80 × 50 mm, 4 layers · builds Z / M / P", color=LEAF, dash=None,
            fill="#F1F7F3", size=14)
    pc(s, 340, 190, 300, 120, "MCU + radio", "U201 MDBT50Q-1MV2", ["nRF52840, chip antenna at", "the top edge, Y201 crystal"],
       LEAF, "[LC9 LC10]")
    pc(s, 90, 190, 230, 150, "Power path", "U101 U102 U103 U104", ["TPS63900, TPS70925,", "2 × LM66100, cell divider"],
       DAWN, "[LC1 LC2 LC4]")
    pc(s, 90, 370, 230, 160, "Valve drive", "U301 U302 C301–C304", ["TPS61040, 0.25 F EDLC,", "DRV8876, D301 TVS"],
       STOP, "[LC3 LC5]")
    pc(s, 340, 340, 300, 120, "Sensors + UI", "U401 Q401 Q402 U402", ["SHT40, load switches, ESD,", "SW401 + D401"],
       ANALOG, "[LC6–8 LC11 LC12]")
    pc(s, 340, 490, 300, 120, "Probe option (P)", "U501 U502", ["TPS61023 5 V, THVD1410", "RS-485"], ORANGE, "[LC16]")
    pc(s, 660, 490, 230, 120, "Connectors", "J301 J401 J402 J501", ["valve 2-pin, 2 × M8,", "probe 4-pin"], SIGNAL, "[LC12]")
    pc(s, 660, 620, 230, 110, "Service", "J201 TP301–TP316", ["Tag-Connect, test points", "for the jig"], SIGNAL, "")
    pc(s, 90, 780, 380, 120, "Battery chamber", "BT1 2 × AA, sealed door", ["spring contacts, O-ring,", "changed without opening"],
       DAWN, "[LC1]")
    pc(s, 500, 780, 410, 120, "Electronics chamber", "gasket, PTFE vent, M12 gland", ["M8 sockets left wall, gland right,",
                                                                                   "stake clips on the back"], QUIET,
       "[LC12]")
    s.path("M280,780 L280,750", color=DAWN, sw=3, arrow="dawn")
    s.label(205, 765, "PL1 cells → J101", color=DAWN, size=11)

    # externals of node
    pc(s, 70, 990, 230, 110, "Latching valve", "Hunter 458200", ["4.8 Ω, 6–9 V, 250 ms"], STOP, "[LC5]")
    pc(s, 330, 990, 230, 110, "Wetness stake", "DWL-STAKE", ["capacitive + NTC, potted"], ANALOG, "[LC6]")
    pc(s, 590, 990, 200, 110, "Flow meter", "reed contact", ["pulse per litre"], ANALOG, "[LC7]")
    pc(s, 810, 990, 200, 110, "Soil sensor (P)", "DFRobot SEN0604", ["moisture, T, EC, pH"], ORANGE, "[LC16]")
    for x0, x1, col, lab in ((185, 185, STOP, "PL2 2-wire, ≤ 10 m, via gland"), (445, 445, ANALOG, "PL3 M8 4-pin, 1 m"),
                             (690, 690, ANALOG, "PL4 M8 4-pin"), (910, 910, ORANGE, "PL5 4-wire RS-485")):
        s.path(f"M{x0},930 L{x1},990", color=col, sw=3)
        s.label(x0, 958, lab, color=col, size=11, anchor="start" if x0 < 900 else "end")

    # hub enclosure
    s.frame(1000, 110, 960, 650, "Hub enclosure · ASA, IP66, 150 × 56 × 118 mm, rain hood, wall ears", color=QUIET,
            dash=None, fill="#FAFBFA", size=15)
    s.frame(1030, 150, 900, 470, "DWL-HUB PCB · 100 × 70 mm, 4 layers", color=WIFI, dash=None, fill="#F4F9FB", size=14)
    pc(s, 1360, 190, 320, 150, "Combo module", "U201 Raytac AN02U53U", ["nRF5340: app core + BLE core", "nRF7002: Wi-Fi 6",
                                                                        "two u.FL ports"], LEAF, "[LC10 LC13 LC14]")
    pc(s, 1050, 190, 290, 150, "Power entry", "J101 F101 D101 U101–U103", ["PTC, TVS, LM66100 OR,", "TLV62569 3.3 V, USB-C J102"],
       DAWN, "[LC1 LC2 LC12]")
    pc(s, 1700, 190, 210, 150, "Time + storage", "U204 U203", ["RV-3028 + 0.1 F", "MX25R6435F 8 MB"], SIGNAL, "[LC15]")
    pc(s, 1050, 370, 290, 120, "Controls", "SW401 SW402 D401 BZ401", ["STOP ALL guarded, pair,", "RGB, buzzer, U402 ESD"],
       STOP, "[LC11 LC12]")
    pc(s, 1470, 370, 190, 120, "Outdoor sensor", "U205 SHT40", ["slotted tongue,", "at the vent"], ANALOG, "[LC8]")
    pc(s, 1700, 370, 210, 120, "Expansion", "J403 F102", ["I²C, UART, GPIO", "rain gauge later"], SIGNAL, "")
    s.block(1050, 520, 290, 80, "Service", ["J201 Tag-Connect, TP401–TP406"], accent=SIGNAL)
    pc(s, 1360, 640, 260, 100, "ANT1 BLE dipole", "3 dBi, RP-SMA, IP67", ["on top of the box"], RF, "[LC10]")
    pc(s, 1650, 640, 290, 100, "ANT2 Wi-Fi antenna", "dual-band FPC", ["inner wall, ≥ 60 mm from ANT1"], WIFI, "[LC14]")
    s.path("M1410,340 L1410,640", color=RF, sw=2.4)
    s.label(1410, 600, "PL8 u.FL pigtail", color=RF, size=11)
    s.path("M1675,340 L1675,560 L1795,560 L1795,640", color=WIFI, sw=2.4)
    s.label(1735, 552, "PL8 u.FL", color=WIFI, size=11)
    # hub externals
    pc(s, 1050, 830, 280, 110, "5 V adapter", "outdoor, 5 V 2 A SELV", ["on an RCD socket (G11)"], DAWN, "[LC1]")
    pc(s, 1360, 830, 260, 110, "Router + Home Assistant", "in the house", ["Wi-Fi AP, MQTT broker"], WIFI, "")
    pc(s, 1650, 830, 290, 110, "Phone app", "iPhone, Android", ["setup over BLE near the hub"], WIFI, "")
    s.path("M1190,830 L1190,760", color=DAWN, sw=3, arrow="dawn")
    s.label(1190, 790, "PL6 2-wire, M16 gland", color=DAWN, size=11)
    s.path("M1800,740 L1800,790 L1490,790 L1490,830", color=WIFI, sw=2.4, dash="2 4", arrow="sig", arrow_start=True)
    s.label(1560, 782, "RF2 Wi-Fi 6, WPA3", color=WIFI, size=11)
    s.path("M1610,740 L1610,770 L1700,770 L1700,830", color=RF, sw=2.2, dash="7 5", arrow="sig", arrow_start=True)
    s.label(1700, 812, "RF3", color=RF, size=11)
    # garden link
    s.path("M640,250 L970,250 L970,775 L1450,775 L1450,740", color=RF, sw=2.8, dash="8 6", arrow="sig", arrow_start=True)
    s.label(805, 240, "RF1 BLE Coded PHY", color=RF, size=12)
    s.label(805, 272, "50 m open view;", color=RF, size=11)
    s.label(805, 294, "cellar wall for M", color=RF, size=11)

    # interface table
    s.rect(1030, 990, 930, 210, fill=CARD, stroke=LINE)
    s.text(1050, 1020, "Physical link limits", size=16, weight=800)
    rows = [("PL1", "cells", "1.8–3.7 V, spring contacts"), ("PL2", "valve", "9 V, ~1.6 A, 250 ms, ≤ 10 m"),
            ("PL3/PL4", "stake, flow", "M8 A-coded IP67, 3.3 V bursts"), ("PL5", "soil sensor", "5 V, RS-485 Modbus"),
            ("PL6", "hub power", "5 V SELV only (HUB-18)"), ("PL8", "antennas", "u.FL, ≥ 60 mm apart"),
            ("RF1–RF3", "radio", "20 BLE links; Wi-Fi 6; phone setup")]
    for i, (a, b, c) in enumerate(rows):
        col = i // 4
        y = 1050 + (i % 4) * 36
        x = 1050 + col * 460
        s.text(x, y, a, size=13, weight=700, family=MONO)
        s.text(x + 90, y, b, size=13, weight=600)
        s.text(x + 200, y, c, size=13, color=QUIET)
    s.save(os.path.join(OUT, "A3-physical-architecture.svg"))


if __name__ == "__main__":
    a1()
    a2()
    a3()
    import cairosvg
    for fn in ("A1-system-architecture", "A2-logical-architecture", "A3-physical-architecture"):
        cairosvg.svg2png(url=os.path.join(OUT, fn + ".svg"), write_to=os.path.join(OUT, fn + ".png"))
