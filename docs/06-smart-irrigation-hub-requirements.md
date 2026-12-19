# 06 – Smart irrigation hub: requirements

> **Status:** first agreed version, 19 December 2026. Top level only.
> **Goal of the first version:** Lazar's own garden. No cost target or product approval yet.
> **Related docs:** [07 – Architecture](07-smart-irrigation-hub-architecture.md) · [pitch (PDF)](irrigation-hub/pitch/smart-irrigation-hub-pitch.pdf)

**Origin** says who set the requirement. "Proposed" values are starting points from Claude and still need a yes.

## Water and zones

| ID | Requirement | Origin | Proven when |
|---|---|---|---|
| W1 | 1 to 16 zones, set in the app. A zone is a bed, a lawn part, or a greenhouse or pot group. | You | Add and remove zones without new firmware |
| W2 | Works on house mains and on a well or pump. Each main valve has one source; the two are never joined. | You; split proposed | Full run on each source |
| W3 | Node with a bed valve, and the same node with a larger lawn valve. | Proposed | Litres match a bucket within 10 % |
| W4 | A lawn over 100 m² is split into zones, each small enough for the supply. | You | Last sprinkler still reaches its full radius |
| W5 | One zone at a time. If the hours are too short, the hub carries zones over to the next day. | Proposed | 16 simulated zones in a 4 h window |

## Automatic watering

| ID | Requirement | Origin | Proven when |
|---|---|---|---|
| A1 | The hub starts water by itself when a zone is drier than its limit. | You | One week without a tap on the app |
| A2 | Every order has litres and a time limit. After watering the hub waits before it judges the soil again. | Proposed | No double watering in a soaked bed |
| A3 | Water only within allowed hours. Start value: 04:00 to 08:00. | You; hours proposed | No valve opens outside the window |
| A4 | Daily litre limit per zone and for the whole garden. | You | Stops at the limit and reports it |
| A5 | Rain forecast from Home Assistant can postpone a zone. Without a forecast, the soil decides. | You; fallback proposed | Forecast on, off and missing |

## Faults and frost

| ID | Requirement | Origin | Proven when |
|---|---|---|---|
| F1 | Wetness sensor silent or implausible: small daily dose and an alert. Start value: a quarter of the usual dose. | You; amount proposed | Pull the stake, short it, leave it in air |
| F2 | Frost lockout for outdoor zones. Start value: below 3 °C measured or forecast. | You; limit proposed | Cooled node refuses to open |
| F3 | The greenhouse runs all year, from its own frost-free branch with its own main valve. | You; branch proposed | Waters while outdoor zones are drained |
| F4 | Outdoor nodes can be drained and keep measuring all winter. | You | One winter outside |
| F5 | Every valve closes without hub, radio or cells. | Earlier design | Cut each one during watering |

## Devices and links

| ID | Requirement | Origin | Proven when |
|---|---|---|---|
| D1 | Nodes, main valves and probe run on two AA cells for at least a year. | You; one year proposed | Measured current, scaled to a year |
| D2 | Bluetooth reaches 50 m in open view, with the node close to the ground. | You | 24 h at 50 m, no lost order |
| D3 | Hub outside on mains, Wi-Fi to Home Assistant over MQTT. Keeps watering without Wi-Fi. | You | Router off for a day |
| D4 | 20 links at once: 16 zones, 2 main valves, the probe, 1 phone. | Worked out | All 20 open for 24 h next to Wi-Fi |
| D5 | The app guides soil probing and stores the details you add. | You | Someone new does it without help |

## What these requirements change in the design

1. **Second main valve.** Outdoor pipes are drained in frost, so the greenhouse needs its own frost-free branch, taken off before the outdoor main valve, with its own main valve node.
2. **16 zones is the real maximum.** 16 zones + 2 main valves + probe + 1 phone = 20 Bluetooth links, the limit of the stack.
3. **Two valve sizes, one board.** Lawn zones need far more water than a bed. The electronics stay the same.
4. **Mains and well stay apart.** Each main valve has one source. A mains connection to a garden needs backflow protection, so garden or well water can never reach the drinking water; check the local rules.
5. **Long-range Bluetooth (Coded PHY)** is the default for nodes. No repeater in the first version.

## Water check for a large lawn

- 10 mm of water on 100 m² is 1,000 litres.
- At an assumed 20 litres a minute that takes 50 minutes.
- A 4-hour window then allows about 4,800 litres for the whole garden, so big lawns and many beds will not all fit in one night.

## Open questions

1. What flow and pressure do the mains and the well give? Fill a bucket and time it. This sets the size of each lawn zone.
2. Does the pump start by itself when pressure drops, or must the hub switch it on?
3. Is there a frost-free pipe to the greenhouse already?
4. Which AA cells for outdoor nodes in winter? Alkaline cells get weak in frost. Fresh lithium AA cells together reach about 3.6 V, right at the limit of the chip's direct supply.
