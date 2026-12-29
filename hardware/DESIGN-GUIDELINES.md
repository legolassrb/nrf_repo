# Dewly hardware and housing: design guidelines

> **Status:** 29 December 2026. Written from the brand brochure, the product brochure and the design history (docs/06 to 10). **Owner decisions of 29 Dec are in:** water path, probe form, lid colour, hub lights, node button. The rest is a draft for review.
>
> **Used by:** [`nrf-hw`](../.claude/agents/nrf-hw.md) for boards and housings, and [`nrf-sales`](../.claude/agents/nrf-sales.md) for pictures and texts.
>
> **Differences today:** [concept-vs-hardware.md](../docs/irrigation-hub/brand/concept-vs-hardware.md) lists where the brochures and this hardware disagree, and what to fix.

The brochures promise what a gardener sees, touches and hears. The hardware must deliver exactly that, and the brochures must show only what the hardware does. These rules keep the two in step.

## 1. Which source wins

| Topic | Leading source | The other follows |
|---|---|---|
| Name, logo, colours, fonts, wording, tone | Brand brochure | Housings, labels, app |
| What the product does (functions, limits, safety) | docs/06 requirements | Brochures, hardware |
| How it is built (chips, power, valve, sensors, sizes) | `hardware/` | Brochures and renders, at the next update |
| What the user sees and touches (buttons, lights, labels, mounting) | **This file** | Both brochures and CAD |

When a hardware decision changes what the user sees, touches or is told, update the line here, then the brochure, in the same pull request or the next one. Never let a brochure show a part the hardware has dropped.

## 2. Product family look

All three devices must read as one family at three metres.

| Rule | Value |
|---|---|
| Body (shell) | Light, cool grey-white ASA, close to **Paper #F3F8F5**, UV-stable, matte |
| Front lid | **Leaf #2C7A4B** on hub and nodes (owner, 29 Dec). Battery door in the shell colour |
| Probe | **Dawn #FFB45C**-family orange body, so it is found in a bed. The only coloured body in the family |
| Corner radius | One family radius: 4 mm on node and probe, 6 mm on the hub, edges along the lid line |
| Split line | Lid on the front, screws in the four corners, flush or slightly recessed |
| Surface | Matte texture on the shell (e.g. MT-11010 or similar), smooth pad for the logo and labels |
| Fasteners | Stainless, visible, same head style on all devices |

## 3. Logo and text on the devices

| Item | Rule |
|---|---|
| Mark on every device | **Small mark** (sprout in a drop), at least 11 mm high, top left of the front lid. White on the Leaf lid, Night #10292B on the orange probe |
| Wordmark | "dewly" in Gabarito Bold plus the device word smaller: "dewly hub", "dewly node", "dewly probe". Same colour as the mark. Pad print or in-mould label, not a sticker |
| Main logo (ring) | Packaging, manual, app and brochures only. Not on the devices: too detailed below 32 px and on curved plastic |
| Control labels | Figtree, sentence case, at least 2.5 mm cap height, printed next to the control: "Press: close · Hold: pair" |
| Bed number | Every zone node has a recessed window for a white **number tile** (1 to 16) with a Leaf number. The main valve node shows **M**. The stake head shows the same number (S1, S2 …) |
| Rating and legal text | CE, WEEE bin, IP rating, model and serial on the back or inside the battery door, never on the front |
| Words | Short, plain, no codes on the front. Same words as the app and the manual |

## 4. Controls, lights and sound

The same gesture means the same thing on every device.

| Device | Control | Press | Hold 3 s |
|---|---|---|---|
| Zone node | One button | Measure now and report to the hub and app | Pair |
| Main valve node | One button | Measure now and report | Pair |
| Hub | **STOP ALL**, guarded | Close every valve | – |
| Hub | Pair button, small | – | Pair a new device |
| Probe | One button | Measure now and report | Pair |

Without a press, every device measures on its own schedule (owner, 29 Dec). A press never opens or closes water: that is done from the app, or with STOP ALL on the hub.

| Rule | Value |
|---|---|
| Normal buttons | Dark grey (Night #10292B family), round, 10 to 12 mm, 44 px-equivalent touch area with the surround |
| STOP ALL | The only red part of the family. Guarded, 24 mm, labelled "Stop all". Red is a safety colour here, not a brand colour |
| Brand colours on controls | No purple. The renders' purple buttons are not a brand colour and must go (D4) |
| Lights | Node and probe: one bi-colour light. Hub: **two RGB lights, "Wi-Fi" and "Nodes"** (owner, 29 Dec; D401, D404 on sheet H3). Meaning, on every device: **green** = fine, **blue blink** = pairing, **amber** = needs attention (cells low, no link), **red** = fault or valve stuck |
| Sound | Hub buzzer only, for STOP ALL and faults. Nodes stay silent |

If a device keeps two lights (as the brochures show for the hub, "Wi-Fi" and "Nodes"), the hardware must have two LEDs. One RGB light with labels for two is not allowed.

## 5. Mechanisms

| Topic | Rule |
|---|---|
| Valve and node, **rev A** | The node is an electronics box on a stake. Valve (Hunter 458200 coil on its valve body) and reed flow meter connect by cable (owner, 29 Dec) |
| Valve and node, **rev B2** | Water path inside the node: valve and flow meter in one water block under the box (owner, 29 Dec). Pictures of it carry "rev B2" until it exists |
| Mounting | Node clips to a 20 mm garden stake beside the bed. Hub hangs on the house wall under the eaves with two ears, cable down |
| Cells | Change through their own door, without opening the electronics. The door is on the front, bottom, with one coin or thumb screw |
| Cable entries | Point down, with a drip loop. No entry on top |
| Antennas | Node: no metal near the top end. Hub: external Bluetooth antenna on top, Wi-Fi inside. Pictures show the antenna |
| Probe | Hand-held body, 62 × 38 × 150 mm, waist on both sides, soft palm cap to push on. SEN0604 sensor in a collar below, so the body takes the force. Cells behind a back door. About 27 cm long in all. Neither the first compact box nor the T-handle (owner, 29 Dec) |
| Sealing | IP66 boxes, IP67 sockets, PTFE vent. Rubber and gaskets black or dark grey |

## 6. Pictures of the product

- Renders in brochures, pitch and app are made from, or checked against, the CAD in `hardware/housing/`. Sizes within 5 %.
- Every render that shows insides names the real main parts only.
- A picture of something not yet decided is labelled "concept".
- Every brochure keeps the line "All pictures are renders" until there is a prototype.

## 7. Change rule

1. The hardware changes something a user sees, touches or is told → update sections 3 to 5 here.
2. Open a row in `concept-vs-hardware.md`.
3. `nrf-sales` updates the brochure pages and renders, and closes the row.
4. Nothing goes to print, website or packaging while a row is open.
