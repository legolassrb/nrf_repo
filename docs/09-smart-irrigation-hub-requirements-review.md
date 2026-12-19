# 09 – Smart irrigation hub: requirements review and gaps

> **Status:** review of [06 – Requirements](06-smart-irrigation-hub-requirements.md), December 2026. Nothing in 06 has been changed by this review.
>
> **Related docs:** [08 – Decomposition](08-smart-irrigation-hub-requirement-decomposition.md) · [10 – Market analysis](10-smart-irrigation-hub-market-analysis.md)

**Result:** the 20 requirements describe the right product, but they are not ready for firmware. Five conflicts must be settled first, and 24 gaps are open, 9 of them before the first firmware.

---

## 1. Conflicts between requirements

| # | Conflict | Why it matters | Proposed way out |
|---|---|---|---|
| C1 | **F2 frost lock against F4 draining.** A frost-locked node refuses to open, but draining needs open valves. | A closed valve traps water, which then freezes and cracks it. | Add a drain mode: main valve closed and locked, outdoor valves opened and left open. Enter it only from the app or a node button. |
| C2 | **W2 + F3 against D4.** One source per main valve, two sources and a separate greenhouse branch can need three main valves. With 16 zones that is 21 links, not 20. | The full system does not fit the Bluetooth stack. | Limit the total, not the zones: zones + main valves ≤ 18. With three main valves, 15 zones. |
| C3 | **D1 cell life against D2 range.** The energy estimate (20 µA for the radio) does not include the long-range mode, which sends much longer packets. | Cells may last far less than a year on distant nodes. | Measure current at 50 m in long-range mode before fixing D1. Use that mode only where needed. |
| C4 | **W4 lawn against A3 hours and A4 limits.** A lawn over 100 m² needs about 1,000 litres per 100 m² at 10 mm. | Carried-over zones may never catch up in a hot week. | Give carry-over a maximum age, and tell the user when hours and limits are too tight for the garden. |
| C5 | **F5 always closes against D1 energy.** The reserve must stay charged during a long lawn watering. The estimate assumes one fill a day. | A lawn running for 50 minutes may need refills that are not in the energy budget. | Add reserve leakage and refills to the estimate, then test with the longest zone. |

## 2. Review of each requirement

**OK** can be built as written. **Sharpen** needs a number or a definition. **Conflict** see section 1.

| ID | Result | Finding |
|---|---|---|
| W1 | Sharpen | Mixes beds, lawn, greenhouse and pots without saying what differs. Each type needs its own defaults. |
| W2 | Conflict C2 | No pressure range. Does not say whether the hub must control the pump. |
| W3 | Sharpen | No flow range. The 10 % accuracy appears only in the test, not in the requirement. |
| W4 | Conflict C4 | "Small enough for the supply" cannot be tested without a measured supply flow. |
| W5 | Conflict C4 | No rule for which zone goes first, and no limit on waiting. |
| A1 | Sharpen | Only a start limit. Without a stop limit, watering may switch on and off around one value. No accuracy for the wetness stake, and no calibration per soil. |
| A2 | Sharpen | Waiting time not given. |
| A3 | Sharpen | Does not say what happens to a zone still running at the end of the hours, or whether a manual start is allowed outside them. |
| A4 | Sharpen | No start values. Does not say whether manual watering counts. |
| A5 | Sharpen | No rain amount, no look-ahead time, no maximum age of the forecast. |
| F1 | Sharpen | "Implausible" is not defined. A new zone has no "usual dose" yet. |
| F2 | Conflict C1 | No temperature sensor is assigned to any device in the design. |
| F3 | Sharpen | Assumes the greenhouse itself stays above freezing. |
| F4 | Conflict C1 | "Can be drained" needs a procedure and a valve position. |
| F5 | Conflict C5 | Good and testable. Needs a maximum time to close. |
| D1 | Conflict C3 | No battery type and no temperature. Alkaline cells lose capacity in frost. |
| D2 | Sharpen | "Open view" changes over the year: plants grow and leaves hold water. Needs a margin in dB. |
| D3 | Sharpen | No statement on MQTT security, or on what happens when Home Assistant is down. |
| D4 | Conflict C2 | No spare link for a second phone or for replacing a node in a full system. |
| D5 | Sharpen | No accuracy and no measuring depth for the probe. |

## 3. Gaps: what is missing

### Before the first firmware

| # | Gap | Proposed requirement |
|---|---|---|
| G1 | **Manual watering** | A person can open a zone from the app or at the node for a limited time, also without Home Assistant. Frost lock and litre limit still apply. |
| G2 | **Emergency stop** | One action in the app and one button on the hub close every valve within [10 s]. The hand tap at the source always works. |
| G3 | **Temperature source** | Each node measures temperature. The hub uses the lowest valid outdoor value. |
| G4 | **Drain mode** | See C1. The app guides draining in autumn and refilling in spring. |
| G5 | **Time** | The hub keeps time through a power cut of [24 h] and handles summer time. Without a valid time it does not water automatically. |
| G6 | **Response times** | An order reaches a node within [5 s]. A flow fault closes both valves within [10 s]. |
| G7 | **Pairing and security** | Devices pair only after a button press. All links are encrypted. MQTT uses a login, and TLS if the broker leaves the home network. |
| G8 | **Firmware update** | Hub, nodes and probe update over the air with signed images, never while water runs, and return to the old version if the new one fails. |
| G9 | **Pressure and flow range** | Works from [1 to 6 bar]. Smallest metered flow [1 L/min], so that pots and drip lines are seen. |

### Before the garden test

| # | Gap | Proposed requirement |
|---|---|---|
| G10 | **Enclosure** | Nodes and probe at least IP65, hub IP65, UV-resistant, working from [−20 to +50 °C], drained in frost. |
| G11 | **Electrical safety** | Outdoor outlet behind a 30 mA residual current device. Adapter rated for outdoor use. |
| G12 | **Lawn and mower** | A wetness stake and a node in a lawn survive mowing, or sit outside the mown area. |
| G13 | **Calibration** | The app sets a dry and a wet point per zone, if possible with the soil probe as reference. |
| G14 | **Device replacement** | A broken node can be replaced without losing the settings and history of its zone. |
| G15 | **Alerts** | Which alerts reach the phone, how fast, and how they are repeated. Flow faults within [1 min]. |
| G16 | **History** | [2 years] of readings and litres per zone stay on the hub and can be exported. |
| G17 | **Several main valves** | Rules for two sources: which zones use which, and what happens if the well runs dry. |
| G18 | **Pump** | Start, stop and dry-run protection, if the pump does not handle them itself. |
| G19 | **Water hammer and filter** | Closing time or pipe layout that avoids pressure shocks. A reminder to clean the filter when flow drops. |
| G20 | **Household users** | Who may change limits and who may only water. Guests and children. |

### Before selling it to anyone

| # | Gap | Proposed requirement |
|---|---|---|
| G21 | **Cost target** | Price per zone. The [market analysis](10-smart-irrigation-hub-market-analysis.md) suggests about €67 for valve, flow and wetness together. |
| G22 | **Approvals** | Radio, EMC, electrical safety, cybersecurity, battery and waste rules for each country of sale. To be checked with a specialist. |
| G23 | **Drinking water** | Parts on the mains side suit drinking water, and backflow protection is part of the product or its manual. |
| G24 | **Support life** | How long updates and spare parts are promised. |

## 4. Suggested order

1. Settle C1 to C5. C1 and C2 are decisions; C3, C4 and C5 need a measurement.
2. Agree the `[bracketed]` values in [08](08-smart-irrigation-hub-requirement-decomposition.md).
3. Add G1 to G9 to 06 as new requirements.
4. Start build step 1 (hub and one node on two DKs). It already answers part of C3 and G6.
