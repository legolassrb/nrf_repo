# Dewly: concept and brochures compared with the hardware

> **Status:** 29 December 2026, before merging `feat/nrf-sales-agent` into `main`. Compares the brand brochure, the product brochure, their renders and the pitch with `hardware/` (rev A draft, 21 Dec) and the design history in docs/06 to 10.
>
> **Rules to follow when fixing:** [hardware/DESIGN-GUIDELINES.md](../../../hardware/DESIGN-GUIDELINES.md). Each row needs the owner's choice of which side changes, where marked.

## In short

The **ideas match**: hub on the wall, one battery node per bed, a stake in every bed, a carried orange probe, a main valve in the cellar, the valve closing from its own reserve, Bluetooth to the garden and Wi-Fi to the house.

The **look and the mechanics do not**. The brochures show a compact box that sits on its own pipe, with the valve and flow meter built in, a white lid with printed words, purple buttons and two hub lights. The CAD shows a box clipped to a stake, a separate valve and flow meter on cables, green lids, a blank blue logo disc, a red STOP button, a hub antenna and rain hood, and a probe on a 30 cm T-handle.

Fixed now: the hub chip text in both brochures and the hub parts render (nRF5340 + nRF7002 in one module).

**Owner decisions, 29 Dec:**

| # | Decision | Done in the hardware |
|---|---|---|
| 1 | Water path inside the node for **rev B2**; rev A connects valve and meter by cable | Guidelines section 5 |
| 2 | Probe: a new shape, neither the compact box nor the T-handle | New probe housing: hand-held body, palm cap, sensor collar |
| 3 | Lids **green** | Kept; logo and text in white |
| 4 | **Two** hub lights | H2, H3: D401 Wi-Fi and D404 Nodes; housing has two light pipes |
| 5 | Button = measure and report now; otherwise measure on schedule | Labels on node and probe; C5; guidelines section 4 |

**30 Dec:** every brochure picture is now rendered from the CAD (hub, node, probe, stake, the group, three taken-apart views, the opened node, the garden scenes and the cellar). Still open: **D8** pin count, **D13** pitch pictures, the design board's pictures, and **G1** below.

Also added to the CAD: small mark and wordmark on every device, bed number tile on the node, label areas, S1 on the stake head (D16–D18).

**Knock-on effect to confirm:** decision 5 removes "open a zone at the node" from **G1** (docs/09). Watering by hand is then from the app only, and closing from the app or STOP ALL. docs/09 is not changed yet.

## How the concept grew

| Date | Decision | Where it shows |
|---|---|---|
| 18–19 Dec | Hub on Wi-Fi, separate battery nodes on Bluetooth, outdoor hub on mains | Everything |
| 19 Dec | Two AA cells per node, user changes them; MQTT to Home Assistant; probe with guidance in the app; up to 20 connections, pictures for 4, 8 and 16 beds | Brochures, pitch |
| 19 Dec | Main valve added at the top of the system, first outside at the tap | Old pitch renders |
| 20 Dec | Emptying before frost; main valves moved to the cellar; 16 beds with 2 main valves | Brochures, new renders |
| 20 Dec | Name Dewly, logo ring of six leaves, small mark sprout in a drop | Brochures |
| 21 Dec | Hardware rev A: one node board in three variants, Hunter 458200 coil, 0.25 F reserve, capacitive stake, reed flow meter, two-chamber node box | `hardware/` |
| 21 Dec | Hub moved to nRF5340 + nRF7002 (HW-D14) | `hardware/`; brochures fixed 29 Dec |
| 28 Dec | First trademark screen: amber | `trademark-check.md` |

## Differences

Severity: **A** the brochure promises something the hardware does not do, **B** a visible mismatch, **C** detail.

### Function and electronics

| # | Topic | Brochures and renders | Hardware | Sev. | Fix |
|---|---|---|---|---|---|
| D1 | Water path | Valve and flow sensor inside one pipe under the node box; "Valve, litre counter and soil stake in one unit" | Separate Hunter 458200 coil on its valve body (cable through M12 gland, up to 10 m) and a separate reed flow meter on M8 | **A** | **Done 30 Dec: brochures show valve and meter on cables, and say they move inside the node later (rev B2)** |
| D2 | Node mounting | Node sits on its pipe at the bed | Node clips to a 20 mm stake | B | **Done 30 Dec: renders show the node on its stake** |
| D3 | Hub controls | One purple button: "Press: close all, Hold: pair" | Red guarded STOP ALL plus a small pair button | **A** | **Done 30 Dec: renders show Stop all and the pair button** |
| D4 | Hub lights | Two lights, "Wi-Fi" and "Nodes" | One RGB light and a buzzer | B | **Done: two lights in hardware and brochures** |
| D5 | Hub antenna | No antenna visible, no rain hood | External Bluetooth dipole on top, Wi-Fi inside, rain hood | B | **Done 30 Dec: antenna and rain hood in the renders** |
| D6 | Hub service port | Not shown | USB-C inside the lid | C | None, it is inside |
| D7 | Probe build | Compact orange box on five pins, cells on the board, stands in the bed | Orange head on a 30 cm shaft with a T-handle, cells in the handle, DFRobot SEN0604 sensor in a clamp | **A** | **Done 30 Dec: new hand-held probe in CAD and brochures** |
| D8 | Probe pins | "Five steel pins" | SEN0604 pins, count from its drawing (CAD placeholder shows four) | B | **Text fixed ("steel pins", no count). Pin count still to check on the SEN0604 drawing** |
| D9 | Node button | "Press: close, Hold: pair" | "pair / water 5 min" | B | **Done 30 Dec: "Press: measure now. Hold: pair" in brochures and on the devices** |
| D10 | Energy reserve | Two round capacitors | Four 1 F EDLC (0.25 F at 9 V) | C | **Done 30 Dec: renders come from the CAD** |
| D11 | Hub board | Two chips, PCB antennas | One module AN02U53U, u.FL to antennas | C | **Done 29–30 Dec** |
| D12 | Capacity | Hub label "Up to 20 devices"; brochure "Stop at sixteen" beds | 18 radio links, max 16 beds with 2 main valves plus probe | B | **Done 30 Dec: the hub shows no device count; brochures say 16 beds** |
| D13 | Pitch | Bench parts "Two nRF52840 kits, one nRF7002 Wi-Fi kit"; hub on nRF52840 | Hub prototype on the nRF7002 DK (nRF5340) | B | **Open: pitch still has the old pictures and bench parts** |
| D14 | Battery life | "Designed to last a year" | ≈ 600 mAh a year of 2,000 mAh, not measured (H-M3) | C | Keep "designed to" until H-M3 |

### Look, logo and text

| # | Topic | Brochures and renders | Hardware CAD | Sev. | Fix |
|---|---|---|---|---|---|
| D15 | Lid colour | Light grey-white lid on hub and node | Leaf green lids | B | **Done: green lids in CAD and brochures** |
| D16 | Logo on device | Printed small mark and wordmark "dewly hub / node / probe" | Blank Water-blue disc as a placeholder | B | **Done 30 Dec** |
| D17 | Labels | Printed button text and a short line on every device | No text | B | **Done 30 Dec** |
| D18 | Bed number | Green number tile "1" on each node, "M" on the main valve, "S1" on the stake | None | B | **Done 30 Dec (tile on node, S1 on stake)** |
| D19 | Button colour | Purple buttons | Dark buttons, red STOP | B | **Done 30 Dec: dark buttons, red Stop all only** |
| D20 | Stake head | Dark head, "S1", green blade | Light grey potted head, M8 plug, blue soil line | C | **Done 30 Dec: light head with Leaf "S1", blue soil line, as in the CAD** |
| D21 | Node shape | Near-cube box on the pipe, no visible battery door | Tall 72 × 46 × 130 mm box, separate battery door below | B | **Done 30 Dec: renders come from the CAD, with the battery door** |
| D22 | Hub mounting | Side tabs | Ears top and bottom, 2 × M5 | C | **Done 30 Dec: renders come from the CAD** |
| D23 | Probe colour | Bright Dawn orange | Darker orange (0.88, 0.48, 0.22) | C | **Done** |
| D24 | Fonts on devices | Gabarito and Figtree | Not set | C | **Done: Gabarito on the devices** |

## What has to be fixed

### Before merging to main

Nothing blocks the merge if these documents go in with it: they record the open differences and the rule that nothing goes to print while a row is open. The brochures already say the product is in design and the pictures are renders.

### Owner decisions

All five were taken on 29 Dec (top of this file). One knock-on effect is open: G1 in docs/09.

### Then, in this order

| Step | Who | Rows |
|---|---|---|
| ~~Logo, wordmark, labels, number tile, colours in the CAD~~ done 29 Dec | `nrf-hw` | D16–D18, D23 |
| ~~Two hub lights~~ done 29 Dec | `nrf-hw` | D4 |
| Stake head colour, fonts on devices | `nrf-hw` | D20, D24 |
| Check the SEN0604 drawing; fix the probe placeholder | `nrf-hw` | D8 |
| Render hub, node, probe and stake again **from the CAD**, then replace brochure and pitch pictures | `nrf-sales` | D2, D3, D5, D7, D10, D11, D19, D21, D22 |
| Fix texts: water path, hub button, probe pins, capacity, node button | `nrf-sales` | D1, D3, D8, D9, D12 |
| Update pitch bench parts and docs/07 build step 2 | `nrf-sales`, owner | D13 |
