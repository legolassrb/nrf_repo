# Dewly hardware – rev A draft

> **Status:** rev A draft, 21 December 2026. Decisions HW-D1 to HW-D13 **approved by the owner on 21 December 2026**; HW-D14 (hub on nRF5340 + nRF7002) follows the owner's direction and waits for a yes on the module. Nothing is built or ordered. Every value marked *open* waits for a measurement (H-M1 to H-M6).
>
> **Agent:** [`nrf-hw`](../.claude/agents/nrf-hw.md) · **Requirements:** [06](../docs/06-smart-irrigation-hub-requirements.md), [08](../docs/08-smart-irrigation-hub-requirement-decomposition.md) · **System design:** [07](../docs/07-smart-irrigation-hub-architecture.md) · **Gaps:** [09](../docs/09-smart-irrigation-hub-requirements-review.md)

Two board designs cover every Dewly device:

- **DWL-NODE**, one board in three assembly variants: **Z** zone node, **M** main valve node, **P** soil probe.
- **DWL-HUB**, the garden hub on 5 V, built around a stronger chip pair: nRF5340 + nRF7002 in one module.
- Plus **DWL-STAKE**, a small sensor board potted into the wetness stake.

**The water always stops.** Every valve closes from its own energy reserve, without hub, radio, firmware or cells (F5).

![System hardware view](renders/01-system-hardware.png)

---

## 1. Architecture

System, logical and physical architecture in SysML, with functions, components, functional chains, interfaces and traceability: [architecture.md](architecture.md). Rendered: [A1 system](renders/A1-system-architecture.png), [A2 logical](renders/A2-logical-architecture.png), [A3 physical](renders/A3-physical-architecture.png).

```mermaid
---
title: "bdd [package] DewlyHardware [Boards and variants]"
---
classDiagram
    class DWL_NODE {
        <<block>>
        +mcu : MDBT50Q-1MV2
        +supply : 2 x AA
        +size : 80 x 50 mm
    }
    class ZoneNode {
        <<block>>
    }
    class MainValveNode {
        <<block>>
    }
    class SoilProbe {
        <<block>>
    }
    class DWL_HUB {
        <<block>>
        +module : AN02U53U
        +chips : nRF5340 + nRF7002
        +supply : 5 V
    }
    class DWL_STAKE {
        <<block>>
        +sensor : capacitive + NTC
    }
    DWL_NODE <|-- ZoneNode
    DWL_NODE <|-- MainValveNode
    DWL_NODE <|-- SoilProbe
    ZoneNode *-- "1" DWL_STAKE : stake
    DWL_HUB o-- "1..18" ZoneNode : ble
    DWL_HUB o-- "2..3" MainValveNode : ble
    DWL_HUB o-- "1" SoilProbe : ble
```

| Variant | Fitted | Not fitted |
|---|---|---|
| **Z** zone node | Everything on sheets N1 to N4 | Probe option (N5) |
| **M** main valve node | N1 to N4 without the stake input; MDBT50Q-U1MV2 with an external antenna if the cellar wall needs it (INS-10) | Stake socket J401, Q401, probe option |

All three share **one layout** with the Bluetooth module as its anchor: top edge, centred, under the antenna end of the box. Only the fitted parts change ([floorplan L1](schematics/L1-node-floorplan.png)).
| **P** soil probe | N1, N2, N4 (no flow socket), N5 | Whole valve drive (N3), J401, J402 |

### Node board

![DWL-NODE blocks](renders/02-node-board-blocks.png)

```mermaid
---
title: "ibd [block] DWL_NODE [Power and valve path]"
---
flowchart LR
    subgraph NODE["«block» DWL_NODE"]
        BAT["bt1 : AACells x2"]
        U103["u103 : LM66100<br/>ideal diode"]
        U101["u101 : TPS63900<br/>3.3 V buck-boost"]
        MCU["u201 : MDBT50Q-1MV2<br/>nRF52840"]
        U301["u301 : TPS61040<br/>9 V charger"]
        RES["c301..304 : EDLC 0.25 F"]
        U302["u302 : DRV8876<br/>H-bridge"]
        U102["u102 : TPS70925<br/>hold-up LDO"]
        U104["u104 : LM66100"]
    end
    V["valve : Hunter458200"]
    BAT -->|"«flow» VBAT_RAW"| U103
    U103 -->|"«flow» VSYS"| U101
    U101 -->|"«flow» V3 : 3.3 V"| MCU
    U103 -->|"«flow» VSYS"| U301
    U301 -->|"«flow» VRES : 9 V"| RES
    RES -->|"«flow» VRES"| U302
    U302 -->|"«flow» pulse : 9 V, 250 ms"| V
    RES -.->|"«flow» only when cells are gone"| U102
    U102 -->|"«flow» VHOLD : 2.5 V"| U104
    U104 -->|"«flow» VSYS"| U101
    MCU ---|"gpio : IN1, IN2, nSLEEP"| U302
    MCU ---|"adc : IPROPI, VRES_SENSE, VBAT_SENSE"| U302
```

### Hub board

![DWL-HUB blocks](renders/03-hub-board-blocks.png)

---

## 2. Decisions

| # | Decision | Why | Requirement | Status |
|---|---|---|---|---|
| HW-D1 | One node board, three assembly variants, one layout around the BLE module | One layout, one test jig, one firmware board target | NOD-7, MVN-4 | Approved 21 Dec |
| HW-D2 | Certified modules, not chip-down. Nodes: Raytac MDBT50Q (nRF52840); alternatives compared on [sheet C1](schematics/C1-node-radio.png), nRF54L15 is the rev B candidate | No RF layout risk, existing radio approvals help G22, same chip as the DK | D2, G22 | Approved 21 Dec, nRF52840 first |
| HW-D3 | 3.3 V from a TPS63900 buck-boost, 75 nA quiescent | Fresh lithium cells reach about 3.6 V and more, empty alkaline 1.8 V: one rail for both, and the input current limit spares cold cells. Answers open question 4 of docs/06 | D1 | Approved 21 Dec |
| HW-D4 | LM66100 ideal diodes instead of a plain reverse-protection FET | Reversed cells do no harm (−6 V standoff), and the cell side drops to 0 V when cells are pulled, so the MCU sees it | D1, NOD-4 | Approved 21 Dec |
| HW-D5 | Valve drive: TPS61040 charges 4 × 1 F EDLC (0.25 F) to 9 V, DRV8876 H-bridge | 458200 coil is 4.8 Ω, 6–9 V, 250 ms ([Hunter](https://hunterindustries.com/irrigation-product/accessories/solenoids)). DRV8876 runs down to 4.5 V and has current sense. **Replaces DRV8871** from docs/07, which needs 6.5 V | F5, NOD-2 | Approved 21 Dec |
| HW-D6 | Hold-up LDO (TPS70925, 2.5 V) from the reserve | When cells are pulled mid-watering, the MCU runs on long enough to close | F5, NOD-4 | Approved 21 Dec |
| HW-D7 | Capacitive wetness stake with NTC on its own potted PCB, M8 4-pin | No corroding electrodes; soil temperature for free | A1, NOD-8, F4 | Approved 21 Dec |
| HW-D8 | Reed-contact flow meter on M8 4-pin, with a spare switched rail | Meters without power (docs/07); room for a powered sensor later | NOD-6, docs/06 | Approved 21 Dec |
| HW-D9 | SHT40 inside each node next to the vent | Air temperature for frost (NOD-9) and condensation inside the box | NOD-9, F6 | Approved 21 Dec |
| HW-D10 | Hub: external BLE dipole, internal dual-band Wi-Fi FPC antenna, 60 mm apart | Range to the cellar and to 50 m; coexistence | D2, INS-10 | Approved 21 Dec |
| HW-D11 | Hub RTC RV-3028 with a 0.1 F backup cap | Keeps time more than 24 h without power | G5 | Approved 21 Dec |
| HW-D12 | STOP ALL button on the hub, guarded | One action closes every valve | G2 | Approved 21 Dec |
| HW-D13 | Two-chamber node box: cells change through their own door | The electronics stay sealed for years | D1, G10 | Approved 21 Dec |
| HW-D14 | Hub on a stronger chip pair: Raytac AN02U53U, nRF5340 (host + BLE) + nRF7002 (Wi-Fi 6) in one module, two u.FL ports. Replaces nRF52840 + AN7002Q | Nordic advises the nRF5340 as host; the nRF52840 lacks RAM for BLE + Wi-Fi. 512 KB RAM app core, BLE on its own core. Alternatives on [sheet C2](schematics/C2-hub-radio.png) | D3, D4, HUB-13 | Direction approved; module waits for yes |
| HW-D15 | Hub has two RGB status lights, "Wi-Fi" (D401) and "Nodes" (D404), each with its own light pipe | Matches the brochures; one look tells which link is down | G2, HUB-13 | Owner, 29 Dec |
| HW-D16 | Node and probe button: press = measure and report now, hold = pair. Without a press, devices measure on schedule. Buttons never move water | One meaning on every device | G1 (changes it), D5 | Owner, 29 Dec |
| HW-D17 | Water path: rev A valve and flow meter on cables; **rev B2** puts them in a water block inside the node | Rev A uses parts that exist; B2 is the product in the brochures | NOD-2, NOD-6 | Owner, 29 Dec |
| HW-D18 | Probe: hand-held body with palm cap and sensor collar, between the compact box and the T-handle | Owner's form choice | PRB-1 | Owner, 29 Dec |

---

## 3. Energy

### Node, per year, watering every day

| Use | Assumption | mAh a year |
|---|---|---|
| Reserve | Charged 0 → 9 V once a day: ½ · 0.25 F · 81 V² = 10 J, 85 % efficient, from 3 V | ~400 |
| Bluetooth and sleep | 20 µA average, linked all the time (docs/07) | 175 |
| Sensors | Stake 5 ms and SHT40 once an hour | 10 |
| Always-on parts | TPS63900 75 nA, 2 × LM66100 150 nA, cell divider 180 nA, DRV8876 asleep with VM at 0 V | 6 |
| **Total** | | **≈ 600** |

NOD-10 asks for at most 1,000 mAh. Two alkaline AA cells are counted as 2,000 mAh.

**Reserve check.** 0.25 F at 9 V into 4.8 Ω coil plus about 1 Ω of driver and wire, time constant ≈ 1.45 s:

- after the 250 ms open pulse: 9 × e^(−0.25/1.45) ≈ **7.6 V**
- after the 250 ms close pulse: ≈ **6.4 V**, above the coil's 6 V minimum

So one fill covers open and close. Before opening, the firmware checks VRES ≥ 8.8 V (NOD-3).

### Link, 50 m in open view

| Item | Value |
|---|---|
| Transmit (nRF52840) | +8 dBm |
| Sensitivity, Coded PHY 125 kbit/s | −103 dBm ([module data](https://www.digikey.com/en/products/detail/raytac/MDBT50Q-1MV2/13677591)) |
| Budget | 111 dB |
| Free space, 50 m, 2.44 GHz | 74 dB |
| Near-ground, plants, antennas (estimate) | 20 to 25 dB |
| **Margin (estimate)** | **≈ 12 dB**, minus 10 to 20 dB through a cellar wall |

Measure before relying on it (H-M4).

---

## 4. Node pin map (proposed)

Check against the module pad list before layout. Keeps NFC pins and the DK's QSPI pins free; every analog signal sits on an AIN pin.

| nRF52840 | Net | Use |
|---|---|---|
| P0.02 / AIN0 | WET | Stake wetness |
| P0.03 / AIN1 | NTC | Soil temperature |
| P0.04 / AIN2 | VRES_SENSE | Reserve voltage (10 M / 3.3 M) |
| P0.05 / AIN3 | VBAT_SENSE | Cell voltage, LPCOMP for cells gone |
| P0.28 / AIN4 | IPROPI | Coil current |
| P0.29 / AIN5 | EXP_AIN | Expansion |
| P0.11 | FLOW_IN | Flow pulses, GPIOTE → PPI → TIMER |
| P0.12 | BTN | Button |
| P0.13, P0.14 | LED_G, LED_R | Bi-colour LED |
| P0.15 | VSTK_nEN | Stake power |
| P0.16 | CHG_EN | 9 V charger |
| P0.24, P0.25, P1.00 | HB_IN1, HB_IN2, HB_nSLEEP | H-bridge |
| P0.07 | nFAULT | H-bridge fault |
| P0.26, P0.27 | SDA, SCL | SHT40, expansion |
| P0.06, P0.08 | UART_TX, UART_RX | RS-485 (P) or console pads |
| P1.02, P1.04 | RS485_DE, 5V_EN | Probe option |
| P1.06, P1.07 | EXP_IO1, EXP_IO2 | Expansion, spare flow pin |
| P0.00, P0.01 | XL1, XL2 | 32.768 kHz crystal |

Hub: signal names on [sheet H2](schematics/H2-hub-radio.png). Pad numbers come from the AN02U53U datasheet. Hub firmware moves to the nRF5340; prototype it on the **nRF7002 DK**, which carries the same nRF5340 + nRF7002 pair (change to docs/07 build step 2).

---

## 5. Schematics

Initial sheets, net-label style, generated by [`schematics/make_schematics.py`](schematics/make_schematics.py). All 19 sheets in one PDF: [dewly-schematics-revA.pdf](schematics/dewly-schematics-revA.pdf).

| Sheet | Content |
|---|---|
| [N1](schematics/N1-node-power.png) | Cells, ideal diodes, 3.3 V buck-boost, cell monitor, hold-up |
| [N2](schematics/N2-node-mcu.png) | MCU module, crystal, SWD |
| [N3](schematics/N3-node-valve.png) | 9 V charger, 0.25 F reserve, H-bridge, valve output |
| [N4](schematics/N4-node-io.png) | Stake, flow, ESD, SHT40, button and LED, expansion |
| [N5](schematics/N5-node-probe.png) | Probe option: 5 V boost, RS-485 |
| [H1](schematics/H1-hub-power.png) | Hub power in, 3.3 V, RTC, buttons, USB-C |
| [N6](schematics/N6-node-test.png) | Node test points, mounting holes, fit table for Z / M / P |
| [S1](schematics/S1-stake.png) | DWL-STAKE: capacitive oscillator, peak detector, NTC |
| [H2](schematics/H2-hub-radio.png) | Hub combo module (nRF5340 + nRF7002), flash, temperature |
| [H3](schematics/H3-hub-ui.png) | Hub status lights (Wi-Fi, Nodes), buzzer, ESD, expansion header, antennas, test points |

**Component sheets** explain what each part does and why it was chosen, with the alternatives:

| Sheet | Content |
|---|---|
| [C1](schematics/C1-node-radio.png) | Node radio: nRF52840 now, nRF52833, nRF54L15, EFR32BG22, ESP32-C6 compared |
| [C2](schematics/C2-hub-radio.png) | Hub radio: nRF5340 + nRF7002 combo module and six alternatives |
| [C3](schematics/C3-node-power-parts.png) | Node power path parts |
| [C4](schematics/C4-node-valve-parts.png) | Valve drive: why 0.25 F, why DRV8876 |
| [C5](schematics/C5-node-io-parts.png) | Stake, sensors, sockets, ESD, UI |
| [C6](schematics/C6-probe-parts.png) | Probe option parts |
| [C7](schematics/C7-hub-parts.png) | Hub power, RTC, flash, controls, antennas |
| [L1](schematics/L1-node-floorplan.png) | Node floorplan: one layout around the BLE module |
| [L2](schematics/L2-hub-floorplan.png) | Hub floorplan: combo module under the antenna |

The component data lives in [`schematics/components.py`](schematics/components.py).

Next step: capture these in **KiCad 9**, with footprints and pin numbers, then ERC.

## 6. Housing

Look, logo, labels, controls and lights follow [DESIGN-GUIDELINES.md](DESIGN-GUIDELINES.md). Open differences to the brochures: [concept-vs-hardware.md](../docs/irrigation-hub/brand/concept-vs-hardware.md).

Parametric CadQuery models in [`housing/make_housing.py`](housing/make_housing.py), with STEP assemblies in [`housing/step/`](housing/step/) and STL parts in [`housing/stl/`](housing/stl/). First layout for size and fit: no draft, ribs or snap details yet.

| Zone node | Zone node, rear | Zone node, exploded |
|---|---|---|
| ![Node](housing/renders/node.png) | ![Node rear](housing/renders/node-back.png) | ![Exploded](housing/renders/node-exploded.png) |

| Hub | Soil probe | Wetness stake |
|---|---|---|
| ![Hub](housing/renders/hub.png) | ![Probe](housing/renders/probe.png) | ![Stake](housing/renders/stake.png) |

| Probe, rear |
|---|
| ![Probe rear](housing/renders/probe-back.png) |

| Part | Size (mm) | Material and sealing |
|---|---|---|
| Node | 72 × 46 × 130 | ASA, silicone gasket, PTFE vent, M8 sockets IP67, battery door with O-ring |
| Hub | 150 × 56 × 118, plus rain hood and antenna | ASA, gasket, M16 gland, vent, guarded STOP button |
| Probe | Body 62 × 38 × 150, palm cap, about 270 long with the sensor | ASA in Dawn orange, waist grip, cells behind a back door with O-ring; the collar takes the push force |
| Stake | Blade 22 × 6 × 150, head 30 × 22 × 34 | Conformally coated PCB blade, potted head |

**Known weak points of this layout:** side cable entries on the node should point down in rev B (drip loop), the stake clips need a test with a real stake and wind, and the probe's pin count and length are placeholders until the SEN0604 drawing is checked (its envelope, 127 × 45 × 15 mm, is from DFRobot).

---

## 7. Bill of materials, main parts

| Ref | Part | Z | M | P | Hub |
|---|---|---|---|---|---|
| U201 | Raytac MDBT50Q-1MV2 (chip antenna) | ✓ | ✓ or -U1MV2 | ✓ | |
| U201 | Raytac MDBT50Q-U1MV2 (u.FL) | | option | | |
| U201 | Raytac AN02U53U (nRF5340 + nRF7002, u.FL / u.FL) | | | | ✓ |
| U101 | TI TPS63900 | ✓ | ✓ | ✓ | |
| U101 | TI TLV62569 | | | | ✓ |
| U102 | TI TPS70925 | ✓ | ✓ | | |
| U103, U104 | TI LM66100 | ✓ | ✓ | U103 | U102, U103 |
| U301 | TI TPS61040 | ✓ | ✓ | | |
| C301–C304 | EDLC 1 F 2.7 V, Ø8–10 mm | ✓ | ✓ | | |
| U302 | TI DRV8876 | ✓ | ✓ | | |
| U401, U205 | Sensirion SHT40 | ✓ | ✓ | ✓ | ✓ |
| U402 | TI TPD4E05U06 | ✓ | ✓ | ✓ | ✓ |
| U501 | TI TPS61023 | | | ✓ | |
| U502 | TI THVD1410 | | | ✓ | |
| U203 | Macronix MX25R6435F 8 MB | | | | ✓ |
| U204 | Micro Crystal RV-3028-C7 | | | | ✓ |
| J401, J402 | M8 4-pin panel socket, A-coded, IP67 | J401, J402 | J402 | | |
| – | Hunter 458200 DC latching solenoid | ✓ | ✓ | | |
| – | DFRobot SEN0604 soil sensor | | | ✓ | |

Prices and second sources: next step, together with the cost target (G21).

---

## 8. Open measurements

| # | Measure | Decides |
|---|---|---|
| H-M1 | Shortest pulse and lowest voltage that latch and unlatch the 458200 at 1.5, 6 and 10 bar | Reserve size; maybe 2 × 1 F is enough |
| H-M2 | EDLC leakage at 9 V, 20 °C and 40 °C; charge time from cells at −10 °C | Charger current limit, C5 |
| H-M3 | Node sleep current, complete board, and average while linked | D1, NOD-10 |
| H-M4 | Coded PHY RSSI at 50 m, node 30 cm above ground, with summer plants; through the cellar wall | D2, INS-10, choice of -1MV2 or -U1MV2 for M |
| H-M5 | Stake dry and wet points in two soils, drift from 0 to 35 °C | A1, G13 |
| H-M6 | 20 BLE links on the nRF5340 network core next to Wi-Fi, on the nRF7002 DK; box temperature in July sun | HUB-13, docs/07 build step 2 |

## 9. Open questions for the owner

1. Approve the hub module, Raytac AN02U53U (HW-D14), or pick one from sheet C2.
2. Hand-built prototypes first (modules, hand soldering), or a small assembled batch?
3. Open hardware licence for these files (CERN-OHL-S, -W or -P); the licence choice is still open.
4. Keep Hunter 458200, or look for a 3–6 V latching valve that would shrink the reserve (docs/07)?
