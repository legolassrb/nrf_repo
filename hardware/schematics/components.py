"""Component description sheets for Dewly rev A: what each part does and why it was chosen.

Data only. make_component_sheets.py draws these into framed sheets (C1 to C7)
that are added to dewly-schematics-revA.pdf after the circuit sheets.
Figures marked "check" are not yet confirmed against the datasheet.
"""

# ------------------------------------------------------------------ radio choices
NODE_RADIO = {
    "id": "C1",
    "title": "Node radio: nRF52840 now, nRF54L15 as the next step",
    "intro": "The node is a Bluetooth device first. Z, M and P use the same board with the module at the top "
             "edge, under the antenna end of the box; everything else is arranged around it (see L1).",
    "cols": ["Option", "Radio", "Memory", "Software", "Verdict"],
    "widths": [0.17, 0.22, 0.15, 0.18, 0.28],
    "rows": [
        ["nRF52840 · Raytac MDBT50Q-1MV2 (chip antenna) or -U1MV2 (u.FL)",
         "+8 dBm, Coded PHY 125 kbit/s at −103 dBm", "1 MB flash, 256 KB RAM",
         "Zephyr / nRF Connect SDK, already running on the DK",
         "CHOSEN for rev A. Same chip as the DK, so the firmware carries over; certified modules; "
         "two antenna options on one footprint."],
        ["nRF52833", "+8 dBm, Coded PHY", "512 KB flash, 128 KB RAM", "Same SDK, same code",
         "Cost fallback. Tight with two firmware slots for updates (G8)."],
        ["nRF54L15 · e.g. Raytac AN54L…, Ezurio BL54L15",
         "+8 dBm, −106 dBm at 125 kbit/s on modules; 3.4 mA RX, 4.8 mA TX at 0 dBm",
         "1.5 MB NVM, 256 KB RAM", "Same SDK; new chip family",
         "Rev B candidate. Lower radio current cuts the largest share after the reserve. "
         "Move once rev A works."],
        ["Silicon Labs EFR32BG22C224", "+6 dBm, −106.7 dBm at 125 kbit/s; 1.4 µA deep sleep",
         "512 KB flash, 32 KB RAM", "Simplicity SDK: firmware rewrite",
         "Not chosen. Coded PHY only on the C224 parts, less RAM, a second toolchain."],
        ["ESP32-C6", "Wi-Fi 6 + BLE 5 on one radio", "SoC with external or in-package flash",
         "ESP-IDF", "Not for 2 × AA nodes: a Wi-Fi chip, other SDK. Kept as a hub option."],
    ],
    "chosen": 0,
}

HUB_RADIO = {
    "id": "C2",
    "title": "Hub radio: nRF5340 + nRF7002 in one module",
    "intro": "The hub runs Wi-Fi, MQTT, the watering rules and 20 Bluetooth links at once. Nordic advises the "
             "nRF5340 as host: the nRF52840 does not have enough RAM for Bluetooth and Wi-Fi together.",
    "cols": ["Option", "What it is", "Memory", "Bluetooth links", "Verdict"],
    "widths": [0.18, 0.22, 0.14, 0.16, 0.30],
    "rows": [
        ["Raytac AN02U53U (u.FL / u.FL), AN02C53C (chip)",
         "nRF5340 + nRF7002 combo module, Wi-Fi 6 2.4 + 5 GHz, 16.4 × 21 mm",
         "App core 1 MB flash, 512 KB RAM", "Net core runs the BLE controller; 20 links to prove (H-M6)",
         "CHOSEN. One certified module, two antenna ports, same SDK as the nodes. "
         "Prototype on the nRF7002 DK, which has the same chip pair."],
        ["Raytac MDBT53-U1M + AN7002Q-U", "Same chips as two modules", "Same",
         "Same", "Fallback if the combo module is short; more board space and routing."],
        ["Fanstel WT02E40E / WT02C40C", "nRF5340 + nRF7002 combo, u.FL or chip antennas", "Same",
         "Same", "Second source for the combo module."],
        ["nRF52840 + nRF7002 (rev A draft)", "Host with 256 KB RAM", "256 KB RAM",
         "20 links plus Wi-Fi do not fit", "Dropped: Nordic lists it as RAM-limited for BLE + Wi-Fi."],
        ["nRF54LM20 + nRF7002", "Newer host, nRF70 compatible", "Larger than nRF54L15 (check)",
         "To check", "Rev B candidate once the SDK support matures."],
        ["ESP32-C6", "Wi-Fi 6 + BLE 5 + 802.15.4, single chip", "Internal SRAM, external flash",
         "Many links in NimBLE; one shared radio path",
         "Not chosen: Wi-Fi and Bluetooth share one radio in time slices, other SDK. Cost-down option."],
        ["Silicon Labs SiWx917", "Wi-Fi 6 + BLE 5.4 SoC, very low Wi-Fi power", "Up to 672 KB RAM",
         "Few simultaneous BLE links", "Rejected: far fewer than the 20 links D4 needs."],
    ],
    "chosen": 0,
}

PART_COLS = ["Ref", "Part", "Does", "Key figures", "Why this part", "Alternatives / risk"]
PART_W = [0.06, 0.15, 0.16, 0.20, 0.25, 0.18]

NODE_POWER = {
    "id": "C3", "title": "Node power path: 2 × AA to 3.3 V, with hold-up",
    "intro": "Every part here is on all the time, so quiescent current decides the choice. Sum of always-on parts ≈ 0.7 µA.",
    "rows": [
        ["BT1", "2 × AA in a sealed bay, spring contacts", "Energy for a year", "Alkaline 1.8–3.2 V, lithium up to about 3.7 V fresh",
         "The owner's choice (D1); changed by hand with gloves", "Cold: alkaline weak below 0 °C; lithium for winter nodes"],
        ["U101", "TI TPS63900", "Buck-boost to V3 = 3.3 V", "1.8–5.5 V in, 75 nA quiescent, input current limit set by resistors",
         "One rail from fresh lithium to empty alkaline; current limit spares cold cells", "TPS63802 (more Iq); direct VDD supply fails above 3.6 V"],
        ["U103", "TI LM66100", "Ideal diode on the cell side", "1.5–5.5 V, 150 nA, blocks reverse voltage to −6 V",
         "Reversed cells do no harm; cell side drops to 0 V when cells are pulled, so firmware sees it", "P-MOSFET guard: cheaper, but back-feeds the bay"],
        ["U104", "TI LM66100", "ORs the hold-up into VSYS", "Same as U103",
         "Same part twice: one stock item", "Schottky: 0.3 V lost"],
        ["U102", "TI TPS70925", "2.5 V hold-up LDO from VRES", "Up to 30 V in, about 1 µA quiescent (check)",
         "Takes 6–9 V from the reserve; 2.5 V is below any live pair of cells, so it only acts when cells are gone", "Any 12 V+ low-Iq LDO"],
        ["R101/R102", "10 MΩ / 10 MΩ, 1 %", "Cell voltage to AIN3 and LPCOMP", "0.18 µA at 3.6 V",
         "Always on without a switch; C101 100 nF lets the ADC sample it", "Switched divider: more parts, pin over-voltage risk"],
        ["D102", "BAT54 Schottky", "Clamp on VBAT_SENSE", "Holds the pin above −0.3 V",
         "Reversed cells push −1.8 V into the divider", "–"],
    ],
}

NODE_VALVE = {
    "id": "C4", "title": "Node valve drive: why 0.25 F, why DRV8876",
    "intro": "The coil needs 6–9 V for 250 ms; the cells give 3 V. A reserve stores the pulse, and it must hold "
             "enough to close what it opened, even with the cells gone (F5).",
    "rows": [
        ["–", "Hunter 458200 DC latching solenoid", "Opens and closes the valve", "4.8 Ω, 6–9 V, 250 ms pulse",
         "Fits Hunter valves; latching uses no power while open", "A 3–6 V latching valve would shrink the reserve (open question 4)"],
        ["U301", "TI TPS61040", "Charges the reserve to 9 V", "1.8–6 V in, 400 mA switch, shutdown below 1 µA",
         "Simple, proven, EN from a GPIO; output set by R305/R306", "TPS61046; a supercap charger IC is overkill"],
        ["C301–C304", "4 × EDLC 1 F 2.7 V, Ø8–10 mm", "Energy reserve, 0.25 F at 10.8 V", "9 V into 5.8 Ω: 7.6 V after open, 6.4 V after close",
         "One fill covers open and close; balanced by R301–R304", "Electrolytics would need ~0.13 F: too big. Size waits for H-M1"],
        ["U302", "TI DRV8876", "H-bridge for the coil", "4.5–37 V, 3.5 A peak, 0.75 µA sleep, IPROPI current sense",
         "Runs down to 4.5 V as the reserve falls; current sense proves the coil is there", "DRV8871 (docs/07) stops at 6.5 V; DRV8837 too close to 1.8 A"],
        ["R311", "1.0 kΩ", "IPROPI to volts", "About 1.8 V at a 1.6 A pulse (A_IPROPI check)",
         "Fits the 3.3 V ADC range", "–"],
        ["D301", "SMAJ12CA", "Surge TVS on the valve wires", "12 V standoff, bidirectional",
         "Up to 10 m of wire in the garden", "SMBJ for more energy"],
        ["J301", "2-pin pluggable, 2.5 mm²", "Valve wires", "Through the M12 gland",
         "Gardeners can rewire without soldering", "Second M8 socket: costlier"],
    ],
}

NODE_IO = {
    "id": "C5", "title": "Node sensors and interfaces",
    "intro": "Everything outside the box goes through IP67 M8 sockets with ESD protection, and is powered only while read.",
    "rows": [
        ["DWL-STAKE", "Own potted PCB: Schmitt RC oscillator (74LVC1G14) at ~1 MHz, peak detector, 10 k NTC", "Soil wetness and temperature",
         "5 ms per reading on VSTK", "Capacitive: no corroding electrodes; one cable for both values", "Resistive stake: corrodes. Commercial probes: no NTC"],
        ["Q401, Q402", "DMG2305UX P-MOSFET", "Switch VSTK and VSW", "Low gate threshold, off by pull-up",
         "Sensors draw nothing between readings", "Load-switch IC: more Iq"],
        ["U401", "Sensirion SHT40", "Air temperature + humidity in the box", "I²C 0x44, ±0.2 °C typical (check), sub-µA idle",
         "Frost lockout (NOD-9) and a condensation alarm", "TMP117: temperature only"],
        ["J401, J402", "M8 4-pin A-coded panel sockets", "Stake and flow meter", "IP67",
         "Standard outdoor sensor plug, cheap cables", "Cable glands: no unplugging"],
        ["–", "Reed-contact flow meter", "Litres per zone", "Pulse per litre, no power",
         "Counted by GPIOTE → PPI → TIMER with the CPU asleep", "Hall meters draw mA all the time"],
        ["U402", "TI TPD4E05U06", "ESD on J401/J402 lines", "4 channels, low capacitance",
         "Every pin that leaves the box", "–"],
        ["SW401, D401", "Button + bi-colour LED, light pipe", "Press: measure and report now; hold: pair", "LED only after a press",
         "Usable without the app", "–"],
        ["Y201, J201", "32.768 kHz crystal; Tag-Connect TC2030", "Low-power timing; programming", "No connector fitted",
         "Accurate BLE sleep timing; no part cost for SWD", "Internal RC: more radio wake time"],
    ],
}

NODE_PROBE = {
    "id": "C6", "title": "Probe option (variant P)",
    "intro": "Fitted only on the probe. The sensor needs 5 V and RS-485 while measuring, then everything is off.",
    "rows": [
        ["–", "DFRobot SEN0604", "Moisture, temperature, EC, pH", "Modbus RTU over RS-485, 5–30 V, about 0.5 W",
         "Detailed soil analysis in one probe (PRB-1)", "Separate sensors: more pins in the soil"],
        ["U501", "TI TPS61023", "5 V for the sensor", "Boost from VSYS, EN from a GPIO",
         "Off between readings (PRB-3)", "Check output disconnect; add a load switch if needed"],
        ["U502", "TI THVD1410", "RS-485 transceiver", "3.3 V supply (check minimum), ESD rated bus pins",
         "Talks to the sensor at 3.3 V logic", "SN65HVD72"],
        ["J501", "4-pin terminal", "Sensor cable", "VCC, GND, A, B", "Sensor cable stays inside the clamp", "–"],
    ],
}

HUB_PARTS = {
    "id": "C7", "title": "Hub power, time, memory and controls",
    "intro": "The hub is on 5 V all the time; robustness matters more than microamps. Only 5 V SELV enters the box (HUB-18).",
    "rows": [
        ["F101, D101", "PTC 1.1 A + SMAJ6.5A", "Input protection", "Resets itself; clamps surges on the 5 V cable",
         "Long outdoor cable from the adapter", "Fuse: needs replacing"],
        ["U102, U103", "TI LM66100 × 2", "OR the adapter and USB-C", "Ideal diodes", "Same part as on the node", "Schottky OR"],
        ["U101", "TI TLV62569", "5 V → 3.3 V, 2 A buck", "2.5–5.5 V in", "Covers the 260 mA Wi-Fi peaks with margin", "TPS62A02"],
        ["U204", "Micro Crystal RV-3028-C7", "Real-time clock", "45 nA, I²C 0x52, own backup switchover and trickle charger",
         "Keeps time more than 24 h on C204 0.1 F (G5)", "Coin cell: needs changing"],
        ["U203", "Macronix MX25R6435F", "8 MB flash", "SPI, ultra-low-power family",
         "Two years of history (G16) and a second firmware image (G8)", "Larger NOR if photos are added"],
        ["U205", "Sensirion SHT40", "Outdoor air temperature", "On a board tongue behind the vent",
         "A third frost reading next to the forecast (HUB-19)", "–"],
        ["SW401", "Red IP67 push button with a guard", "STOP ALL (G2)", "Closes every valve within 10 s",
         "One action stops all water, even without the app", "–"],
        ["J102", "USB-C, 5.1 k on CC1/CC2", "Bench power, console, firmware update", "Inside the lid", "Service without opening the radio", "–"],
        ["ANT1, ANT2", "3 dBi BLE dipole on RP-SMA; dual-band FPC Wi-Fi antenna", "Two radios, two antennas", "60 mm apart",
         "Range to the cellar and the far zones; Wi-Fi through the house wall", "One shared antenna: worse coexistence"],
    ],
}

SHEETS = [NODE_RADIO, HUB_RADIO, NODE_POWER, NODE_VALVE, NODE_IO, NODE_PROBE, HUB_PARTS]
