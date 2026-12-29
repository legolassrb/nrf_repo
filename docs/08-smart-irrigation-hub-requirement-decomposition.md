# 08 – Smart irrigation hub: requirement decomposition

> **Status:** draft for review, December 2026. Derived from [06 – Requirements](06-smart-irrigation-hub-requirements.md).
>
> **Related docs:** [07 – Architecture](07-smart-irrigation-hub-architecture.md) · [09 – Review and gaps](09-smart-irrigation-hub-requirements-review.md)

The 22 system requirements (W, A, F, D) are split into 65 requirements, each owned by one part of the system. Values in `[brackets]` are proposals that still need a yes.

```mermaid
---
title: "req [package] IrrigationHub [System requirements to part requirements]"
---
requirementDiagram
    requirement SYS {
        id: "W, A, F, D"
        text: "22 system requirements, docs/06"
    }
    requirement HUB {
        id: "HUB-1 to HUB-23"
        text: "Garden hub"
    }
    requirement NOD {
        id: "NOD-1 to NOD-14"
        text: "Zone node"
    }
    requirement MVN {
        id: "MVN-1 to MVN-5"
        text: "Main valve node"
    }
    requirement PRB {
        id: "PRB-1 to PRB-4"
        text: "Soil probe"
    }
    requirement APP {
        id: "APP-1 to APP-7"
        text: "Phone app"
    }
    requirement HAS {
        id: "HAS-1 to HAS-2"
        text: "Home Assistant interface"
    }
    requirement INS {
        id: "INS-1 to INS-10"
        text: "Installation and water"
    }
    HUB - derives -> SYS
    NOD - derives -> SYS
    MVN - derives -> SYS
    PRB - derives -> SYS
    APP - derives -> SYS
    HAS - derives -> SYS
    INS - derives -> SYS
```

## Garden hub (HUB)

Decides, schedules, connects. nRF52840 + nRF7002, mains power.

| ID | Requirement | From | Verify by |
|---|---|---|---|
| HUB-1 | Store 1 to 16 zones with type (bed, lawn, greenhouse, pots), source and limits; change them at run time. | W1 | Test |
| HUB-2 | Assign every zone to exactly one main valve, and every main valve to exactly one source. | W2, F3 | Test |
| HUB-3 | Start a zone when its wetness is below its start limit, and end automatic watering of it once above its stop limit. | A1 | Test |
| HUB-4 | Send every order with litres, time limit and a unique order number. | A2 | Test |
| HUB-5 | After a watering, wait [60 min] before judging that zone again. | A2 | Test |
| HUB-6 | Water one zone at a time; order waiting zones by dryness and by days waited. | W5 | Simulation |
| HUB-7 | Start no order that cannot end inside the allowed hours; carry it over. | A3, W5 | Simulation |
| HUB-8 | Count litres per zone and for the garden per day; refuse automatic orders above the limit. | A4 | Test |
| HUB-9 | Postpone outdoor zones when forecast rain is at least [5 mm in 24 h]; ignore a forecast older than [12 h]. | A5 | Test |
| HUB-10 | Mark a wetness reading invalid when missing for [6 h], out of range, or unchanged after a watering. | F1 | Fault injection |
| HUB-11 | With an invalid reading, give [25 %] of the usual daily dose once a day and raise an alert. | F1 | Test |
| HUB-12 | Lock outdoor zones when the measured or forecast temperature is below [3 °C]; leave greenhouse zones open. | F2, F3 | Test |
| HUB-13 | Hold 20 Bluetooth links while Wi-Fi is connected. | D4 | 24 h soak test |
| HUB-14 | Use the long-range mode (Coded PHY) to every device that needs it. | D2 | Field test |
| HUB-15 | Keep schedule, limits and history in flash; run all rules without Wi-Fi and without internet. | D3 | Test |
| HUB-16 | Publish state and accept orders over MQTT; appear in Home Assistant by discovery. | D3 | Test |
| HUB-17 | Compare main valve litres with zone litres, after allowing for the learned volume that refills an emptied pipe; on a difference above [10 %] close both and raise an alert. | F5, A4 | Test |
| HUB-18 | Run outdoors on a mains adapter, with only low voltage inside the box. | D3 | Inspection |
| HUB-19 | Every [15 min], take the lowest valid outdoor temperature from the nodes and its trend over the last [3 h]. | F6, F2 | Simulation |
| HUB-20 | Start emptying when the trend or the forecast reaches 0 °C within 6 h, or when 2 °C is measured. | F6 | Simulation, cold evening |
| HUB-21 | Empty in this order: stop watering, close and lock the outdoor main valves, confirm no flow, then open the outdoor zone valves for [30 min] to release the pressure. | F6, F5 | Test |
| HUB-22 | If a main valve does not confirm, or no valid temperature is left, keep outdoor water off and alert the user to shut the hand tap. | F6, F2 | Fault injection |
| HUB-23 | Refill only after 24 h above 5 °C, inside the allowed hours, slowly, with a leak check. | F6, A3 | Test |

## Zone node (NOD)

One per zone. Opens, meters, closes, measures wetness. Two AA cells.

| ID | Requirement | From | Verify by |
|---|---|---|---|
| NOD-1 | Open only for an encrypted order from the paired hub, with a new order number, litres and time limit. | A2, F5 | Test |
| NOD-2 | Close at the litres or at the time limit, whichever comes first, without any radio contact. | A2, F5 | Test |
| NOD-3 | Open only when the energy reserve can also close the valve. | F5, D1 | Fault injection |
| NOD-4 | Close from the reserve when the cells are removed during watering. | F5 | Fault injection |
| NOD-5 | Close the valve at every start-up, before any radio contact. | F5 | Test |
| NOD-6 | Meter [1 to 15 L/min] for a bed and [5 to 30 L/min] for a lawn, within ±10 %. | W3, W4 | Bench, bucket |
| NOD-7 | Use the same board for the bed valve and the lawn valve. | W3 | Inspection |
| NOD-8 | Measure soil wetness every [60 min] and send it with a validity flag. | A1, F1 | Test |
| NOD-9 | Measure its own temperature and refuse to open below [3 °C], except for an emptying order or when set as a greenhouse node. Report the temperature to the hub. | F2, F6 | Climate chamber |
| NOD-10 | Use at most [1,000 mAh] a year from two AA cells. | D1 | Current measurement |
| NOD-11 | Keep its link to the hub over 50 m in open view, mounted [30 cm] above ground. | D2 | Field test |
| NOD-12 | Survive a winter outdoors when drained, and keep reporting. | F4 | Field test |
| NOD-13 | Report cell voltage, and warn [4 weeks] before the cells are empty. | D1 | Test |
| NOD-14 | On an emptying order, open for the ordered time and then close alone. The hub sends it only after the main valve is locked. | F6, F5 | Test |

## Main valve node (MVN)

Same board as a zone node, without the wetness stake. One per source or branch.

| ID | Requirement | From | Verify by |
|---|---|---|---|
| MVN-1 | Open only while a zone behind it is being watered; close when the last one ends or at its own time limit. | W2, F5 | Test |
| MVN-2 | Pass and meter the full flow of the largest zone behind it. | W3, W4 | Bench |
| MVN-3 | Serve the greenhouse branch independently of the outdoor branch. | F3 | Test |
| MVN-4 | Meet NOD-1 to NOD-5, NOD-10, NOD-11 and NOD-13. | F5, D1, D2 | As those |
| MVN-5 | Once locked for frost, stay closed through restarts and cell changes until the hub orders a refill. | F6, F5 | Fault injection |

## Soil probe (PRB)

Standalone, carried from bed to bed. Two AA cells.

| ID | Requirement | From | Verify by |
|---|---|---|---|
| PRB-1 | Measure moisture, temperature, EC and pH on request, within [60 s]. | D5 | Bench, reference soil |
| PRB-2 | Send each reading with time, cell state and a quality flag. | D5 | Test |
| PRB-3 | Run at least [1 year at 4 readings a day] from two AA cells. | D1 | Current measurement |
| PRB-4 | Never start or stop water. | D5, F5 | Inspection |

## Phone app (APP)

iPhone and Android.

| ID | Requirement | From | Verify by |
|---|---|---|---|
| APP-1 | Add, name, change and remove zones, and pair devices. | W1 | Test |
| APP-2 | Guide a soil measurement: choose bed, place probe, measure, add details. | D5 | User test |
| APP-3 | Store plant, soil type, fertiliser, notes and photos per bed. | D5 | Test |
| APP-4 | Set allowed hours, litre limits, frost limit and start and stop limits. | A1, A3, A4, F2 | Test |
| APP-5 | Show alerts: sensor fault, flow fault, frost, low cells, device out of reach. | F1, F2, D1 | Test |
| APP-6 | Work over the home network, and over Bluetooth near the hub when Wi-Fi is down. | D3 | Test |
| APP-7 | Show that the pipes are emptied, when and why. Offer "empty now" and "refill". | F6 | User test |
| APP-9 | Log every app start, screen, tap on a control and call to the hub with its answer, as one JSON line each (JSON Lines), on the phone only, with no personal data, at most [1.5 MB]. Added 29 Dec 2026 at the owner's request. | D3, F1 | Test |

## Home Assistant interface (HAS)

MQTT. Optional for watering, required for the forecast.

| ID | Requirement | From | Verify by |
|---|---|---|---|
| HAS-1 | Supply rain and temperature forecast to the hub at least every [3 h]. | A5, F2 | Test |
| HAS-2 | Orders from Home Assistant pass the same limits as automatic ones. | A3, A4 | Test |

## Installation and water (INS)

Pipes, valves, mounting. Not firmware, but the system fails without it.

| ID | Requirement | From | Verify by |
|---|---|---|---|
| INS-1 | Each main valve has one source. Mains and well pipes are never connected to each other. | W2 | Inspection |
| INS-2 | The mains side has backflow protection that meets local rules. | W2 | Inspection |
| INS-3 | Each lawn zone needs no more than [80 %] of the measured supply flow. | W4 | Bucket test |
| INS-4 | The greenhouse branch is frost-free and leaves the supply before the outdoor main valve. | F3 | Inspection |
| INS-5 | Outdoor pipes slope to low points, each with a spring drain valve. Water that stands before or after a zone valve has a low point of its own, and air can enter at the top. | F6, F4 | Inspection |
| INS-6 | Each source has a hand tap and a filter before the first valve. | F5, W3 | Inspection |
| INS-7 | All main valves, and all pipe before them, are in the cellar or another frost-free place. | F7, F6 | Inspection, coldest night |
| INS-8 | Zone valves and flow sensors survive freezing with the water that is left after emptying. | F6, F4 | Freezer test, 20 cycles |
| INS-9 | The outdoor pipe falls away from the cellar to a drain valve outside. If it has to rise to the garden, the low point in the cellar drains into a floor drain. | F7, F6 | Inspection |
| INS-10 | The hub hangs where it reaches every main valve through the cellar wall or ceiling with [10 dB] to spare. | F7, D2 | Signal measurement |

## Trace: system to parts

Every system requirement has at least one owner.

| System requirement | Text | Covered by |
|---|---|---|
| W1 | 1 to 16 zones, set in the app; up to 15 with three main valves. A zone is a bed, a lawn part, or a greenhouse or pot group. | HUB-1, APP-1 |
| W2 | Works on house mains and on a well or pump. Each main valve has one source; the two are never joined. | HUB-2, MVN-1, INS-1, INS-2 |
| W3 | Node with a bed valve, and the same node with a larger lawn valve. | NOD-6, NOD-7, MVN-2, INS-6 |
| W4 | A lawn over 100 m² is split into zones, each small enough for the supply. | NOD-6, MVN-2, INS-3 |
| W5 | One zone at a time. If the hours are too short, the hub carries zones over to the next day. | HUB-6, HUB-7 |
| A1 | The hub starts water by itself when a zone is drier than its limit. | HUB-3, NOD-8, APP-4 |
| A2 | Every order has litres and a time limit. After watering the hub waits before it judges the soil again. | HUB-4, HUB-5, NOD-1, NOD-2 |
| A3 | Water only within allowed hours. Start value: 04:00 to 08:00. | HUB-7, HUB-23, APP-4, HAS-2 |
| A4 | Daily litre limit per zone and for the whole garden. | HUB-8, HUB-17, APP-4, HAS-2 |
| A5 | Rain forecast from Home Assistant can postpone a zone. Without a forecast, the soil decides. | HUB-9, HAS-1 |
| F1 | Wetness sensor silent or implausible: small daily dose and an alert. Start value: a quarter of the usual dose. | HUB-10, HUB-11, NOD-8, APP-5 |
| F2 | Frost lockout for outdoor zones. Start value: below 3 °C measured or forecast. | HUB-12, HUB-19, HUB-22, NOD-9, APP-4, APP-5, HAS-1 |
| F3 | The greenhouse runs all year, from its own frost-free branch with its own main valve. | HUB-2, HUB-12, MVN-3, INS-4 |
| F4 | Outdoor nodes stay in place when the pipes are empty, and keep measuring all winter. | NOD-12, INS-5, INS-8 |
| F5 | Every valve closes without hub, radio or cells. | HUB-17, HUB-21, NOD-1, NOD-2, NOD-3, NOD-4, NOD-5, NOD-14, MVN-1, MVN-4, MVN-5, PRB-4, INS-6 |
| F6 | When the temperature falls toward 0 °C, the system empties the outdoor pipes by itself and locks the outdoor main valve. Starts when 0 °C is expected within 6 h, or 2 °C is measured. Refills after 24 h above 5 °C. | HUB-19, HUB-20, HUB-21, HUB-22, HUB-23, NOD-9, NOD-14, MVN-5, APP-7, INS-5, INS-7, INS-8, INS-9 |
| F7 | The main valves sit in the cellar or another frost-free place. | INS-7, INS-9, INS-10 |
| D1 | Nodes, main valves and probe run on two AA cells for at least a year. | NOD-3, NOD-10, NOD-13, MVN-4, PRB-3, APP-5 |
| D2 | Bluetooth reaches 50 m in open view, with the node close to the ground. | HUB-14, NOD-11, MVN-4, INS-10 |
| D3 | Hub outside on mains, Wi-Fi to Home Assistant over MQTT. Keeps watering without Wi-Fi. | HUB-15, HUB-16, HUB-18, APP-6 |
| D4 | 20 links at once: zones and main valves together at most 18, the probe and 1 phone. So 16 zones with 2 main valves, or 15 with 3. | HUB-13 |
| D5 | The app guides soil probing and stores the details you add. | PRB-1, PRB-2, PRB-4, APP-2, APP-3 |
