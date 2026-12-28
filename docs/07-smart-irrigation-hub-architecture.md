# 07 – Smart irrigation hub: top-level architecture

> **Status:** first draft, December 2026. Nothing has been built yet. All pictures are renders.
>
> **Update, 28 December 2026:** the product hub moves to the nRF5340 + nRF7002 module (HW-D14, [hardware](../hardware/README.md)). The nRF52840 below stays the firmware prototype until the firmware design is verified ([docs/11](11-smart-irrigation-hub-firmware-plan.md)).
>
> **Requirements:** [06 – Requirements](06-smart-irrigation-hub-requirements.md) · **Pitch:** [PDF](irrigation-hub/pitch/smart-irrigation-hub-pitch.pdf)
>
> **Live versions** (private to the owner): [design board](https://claude.ai/artifact/1SVhJ6nqs9grztRs1RLBU3) · [pitch](https://claude.ai/artifact/WyKvkvaG552rYboA6eusGT)

A hub in the garden, on mains power, talks over Bluetooth LE to devices that each run on two AA cells: one node per zone, main valve nodes, and one soil probe that is carried from bed to bed. Over Wi-Fi it joins Home Assistant through MQTT.

**The hub decides when to water. The node alone guarantees that the water stops.**

![Garden with hub, main valve and four beds](irrigation-hub/renders/garden-4-beds.jpg)

*The renders still show one main valve, outside at the tap. The design now has at least two, in the cellar or another frost-free place.*

---

## 1. System

```mermaid
---
title: "ibd [block] IrrigationSystem [Devices and links]"
---
flowchart LR
    subgraph GARDEN["garden : Garden"]
        MV["mainOutdoor : MainValveNode<br/>outdoor pipe"]
        MG["mainGreenhouse : MainValveNode<br/>greenhouse branch"]
        N1["zone1 : ZoneNode"]
        N2["zone2..16 : ZoneNode"]
        SP["probe : SoilProbe<br/>moves from bed to bed"]
        HUB["hub : GardenHub<br/>nRF52840 + nRF7002<br/>mains power"]
    end
    subgraph HOUSE["house : House"]
        RT["router : WiFiRouter"]
        HA["ha : HomeAssistant"]
        APP["app : PhoneApp<br/>iPhone and Android"]
    end
    MV ---|"ble : Bluetooth LE"| HUB
    MG ---|"ble : Bluetooth LE"| HUB
    N1 ---|"ble : Bluetooth LE"| HUB
    N2 ---|"ble : Bluetooth LE"| HUB
    SP ---|"ble : Bluetooth LE"| HUB
    HUB ---|"wifi : Wi-Fi, MQTT"| RT
    RT ---|"lan : IP"| HA
    RT ---|"lan : IP"| APP
    APP -.->|"ble : Bluetooth<br/>setup, and when Wi-Fi is down"| HUB
```

Link budget: zones and main valves together at most 18, plus probe and 1 phone = **20 Bluetooth links**, the limit of the stack. That is 16 zones with 2 main valves, or 15 zones with 3.

### Water

```mermaid
---
title: "ibd [block] WaterSystem [Water path]"
---
flowchart LR
    SRC["source : WaterSource<br/>mains or well, hand tap, filter"]
    MV["mainOutdoor : MainValveNode<br/>outdoor pipe, in the cellar"]
    PIPE["pipe : OutdoorPipe<br/>empties before frost"]
    DR["drains : SpringDrainValve [*]<br/>at every low point"]
    Z1["bed : ZoneNode<br/>bed sprinkler"]
    Z2["lawn : ZoneNode<br/>larger valve"]
    MG["mainGreenhouse : MainValveNode<br/>greenhouse, in the cellar"]
    Z3["greenhouse : ZoneNode"]
    SRC -->|"«flow» water"| MV
    MV -->|"«flow» water"| PIPE
    PIPE -->|"«flow» water"| DR
    PIPE -->|"«flow» water"| Z1
    PIPE -->|"«flow» water"| Z2
    SRC -->|"«flow» water<br/>frost-free branch"| MG
    MG -->|"«flow» water"| Z3
```

One source per main valve: mains and well water are never joined, and the mains side needs backflow protection.

| Part | What it does |
|---|---|
| Garden hub | On the wall, with a mains adapter; Bluetooth to all devices, Wi-Fi to the house |
| Supply | Filter and hand tap before everything else |
| Main valve node (M) | In the cellar or another frost-free place; opens only while a bed is watered; meters the total flow |
| Shared pipe | Runs past every bed; under pressure only while watering |
| Node, one per bed | Opens its own valve, counts the litres, reads soil wetness |
| Sprinkler | Passive: runs while its node is open |
| Soil probe (orange) | Battery device; moisture, temperature, EC and pH in the bed where you put it |

### Garden sizes

| 4 beds | 8 beds | 16 beds |
|---|---|---|
| ![4 beds](irrigation-hub/renders/size-4-beds.jpg) | ![8 beds](irrigation-hub/renders/size-8-beds.jpg) | ![16 beds](irrigation-hub/renders/size-16-beds.jpg) |

| Garden | 4 beds | 8 beds | 16 beds | 16 + greenhouse valve |
|---|---|---|---|---|
| Battery devices | 6 | 10 | 18 | 19 |
| AA cells | 12 | 20 | 36 | 38 |
| Bluetooth links, with one phone | 7 | 11 | 19 | 20 |
| One round, 10 min a bed, one by one | 40 min | 1 h 20 min | 2 h 40 min | 2 h 40 min |

Larger views: [8 beds](irrigation-hub/renders/garden-8-beds.jpg), [16 beds](irrigation-hub/renders/garden-16-beds.jpg).

---

## 2. Garden hub

```mermaid
---
title: "ibd [block] GardenHub [Outdoor box]"
---
flowchart LR
    subgraph BOX["«block» GardenHub"]
        subgraph SOC["soc : nRF52840"]
            RAD["radio : Radio2G4"]
            SPI["spi : SPIM"]
            QSPI["qspi : QSPI"]
            GPIO["gpio : GPIO"]
            EXP["spare : I²C, UART"]
        end
        ANT["ant : BluetoothAntenna"]
        WIFI["wifi : nRF7002<br/>Wi-Fi 6"]
        FL["flash : QspiFlash<br/>8 MB, history, updates"]
        BTN["ui : ButtonAndLeds<br/>one button, two status LEDs"]
        CON["exp : ExpansionConnector"]
        REG["reg : Regulator<br/>5 V to 3.3 V"]
    end
    DEV["devices : Node, MainValveNode, SoilProbe"]
    RT["router : WiFiRouter"]
    PSU["psu : MainsAdapter<br/>5 V"]
    RAD ---|"rf : RF"| ANT
    ANT ---|"ble : Bluetooth LE"| DEV
    SPI ---|"spi : SPI"| WIFI
    WIFI ---|"wifi : Wi-Fi"| RT
    QSPI ---|"qspi : QSPI"| FL
    GPIO ---|"gpio : GPIO"| BTN
    EXP ---|"i2c, uart"| CON
    PSU -->|"«flow» power : 5 V"| REG
    REG -->|"«flow» power : 3.3 V"| SOC
```

<img src="irrigation-hub/renders/hub.jpg" alt="Garden hub render" width="480">

**Responsibilities**

- Holds the schedule, the limits and the history of every bed.
- Decides how many litres a bed gets, and lets one bed water at a time.
- Opens the main valve only for that time.
- Appears in Home Assistant by itself, through MQTT discovery.
- Works on without internet and without Wi-Fi.

**To check early**

- **Memory.** Wi-Fi, secure MQTT and Bluetooth must share 256 KB of RAM. Every bed adds a link, so measure it with all 20 open.
- **One QSPI bus.** It serves the flash, so the Wi-Fi chip is drawn on SPI.
- **Two radios in one box.** Bluetooth and 2.4 GHz Wi-Fi share the band: connect the coexistence lines and keep the antennas apart.
- **Mains outside.** Use an outdoor-rated adapter on a protected outlet, so only 5 V enters the box. An electrician should fit the outlet.

---

## 3. Zone node and main valve node

```mermaid
---
title: "ibd [block] ZoneNode [Node internals]"
---
flowchart LR
    subgraph BOX["«block» ZoneNode"]
        subgraph SOC["soc : nRF52840<br/>fed by the cells"]
            ADC["adc : SAADC"]
            CNT["counter : PulseCounter"]
            G1["drive : GPIO x2"]
            G2["enable : GPIO"]
            RAD["radio : Radio2G4"]
        end
        HB["bridge : HBridge<br/>TI DRV8871"]
        BST["boost : Booster9V<br/>energy reserve"]
        ANT["ant : Antenna"]
    end
    ST["stake : SoilWetnessStake"]
    FS["flow : FlowSensor<br/>reed contact"]
    V["valve : LatchingValve<br/>Hunter 458200 coil"]
    BAT["cells : AACells x2"]
    HUB["hub : GardenHub"]
    ST -->|"«flow» wetness : analog"| ADC
    FS -->|"«flow» pulses"| CNT
    G1 -->|"in1, in2 : GPIO"| HB
    HB -->|"«flow» pulse : 9 V"| V
    G2 -->|"en : GPIO"| BST
    BST -->|"«flow» power : 9 V"| HB
    BAT -->|"«flow» power"| BST
    BAT -->|"«flow» power"| SOC
    RAD ---|"rf : RF"| ANT
    ANT ---|"ble : Bluetooth LE"| HUB
```

| Node on a bed | Opened up |
|---|---|
| ![Node](irrigation-hub/renders/node.jpg) | ![Inside the node](irrigation-hub/renders/node-inside.jpg) |

**Energy per year, first estimate.** All currents are assumptions, to be measured.

| Use | Assumed | mAh a year |
|---|---|---|
| Energy reserve | Filled to 9 V once a day: 14 J, 85 % efficient | 650 |
| Bluetooth and sleep | 20 µA on average, linked all the time | 175 |
| Flow and wetness | Reed contact; a short wetness reading every hour | 10 |
| **Total** | Watering every single day | **about 835** |

- Two alkaline AA cells hold [about 2,900 mAh](https://assets.rs-online.com/v1698850132/Datasheets/e0e1ff2c2f142732124e4f596b28b11a.pdf) at low drain. We count on 2,000.
- On paper that is over two years. The target is one change a year, in spring, with margin for cold and ageing.
- The valve takes most of it. A latching valve made for 3 to 6 V would shrink the booster and the reserve, so look for one first.

**Rules that keep it low**

- Fill the reserve right before watering, never overnight.
- Keep a slow radio rhythm, and a faster one only while water runs. An order may take a few seconds to arrive.
- Light the LED only after a press.
- Survive a battery change: settings stay stored, cells put in the wrong way do no harm, and a running valve still closes from the reserve.

**Main valve node**

- Same board and box, also on two AA cells; no wetness stake. A second one serves the frost-free branch to the greenhouse.
- Its valve and flow sensor must pass the full flow of the thirstiest zone, usually a lawn.
- It opens once for a whole round of beds and closes at the end, so it needs about as much energy as a bed node, with 4 beds or with 16.
- This works because the reed contact meters without power. A powered flow sensor would have emptied these cells first.

---

## 4. Soil probe

```mermaid
---
title: "ibd [block] SoilProbe [Probe internals]"
---
flowchart LR
    subgraph BOX["«block» SoilProbe"]
        subgraph SOC["soc : nRF52840<br/>fed by the cells"]
            UART["uart1 : UART<br/>Modbus"]
            RAD["radio : Radio2G4"]
            G["enable : GPIO"]
        end
        RS["xcvr : RS485Transceiver"]
        B5["boost : Booster5V<br/>switched"]
        PR["protect : ReversePolarityProtection"]
    end
    SEN["sensor : SoilSensor<br/>DFRobot SEN0604"]
    BAT["cells : AACells x2"]
    HUB["hub : GardenHub"]
    SEN ---|"rs485 : Modbus RTU"| RS
    RS ---|"uart : UART"| UART
    G -->|"en : GPIO"| B5
    B5 -->|"«flow» power : 5 V while measuring"| SEN
    BAT -->|"«flow» power"| PR
    PR -->|"«flow» power"| SOC
    RAD ---|"ble : Bluetooth LE"| HUB
```

<img src="irrigation-hub/renders/soil-probe.jpg" alt="Soil probe render" width="480">

It measures moisture, temperature, EC (salt level) and pH. The app guides each measurement:

1. **Choose the bed.** The app asks, so every reading lands in the right history.
2. **Place the probe.** The app shows where, how deep, and to wait after watering.
3. **Measure.** The probe reads four values and the app shows them in plain words.
4. **Add details.** Plant, soil type, fertiliser, a note or a photo.

Notes:

- **pH and salt** change slowly, so one probe can serve all beds in turn.
- **Moisture** from this sensor helps to calibrate the simple wetness stakes.
- It never starts or stops water.
- **Energy.** The sensor takes [about half a watt, from 5 V up](https://wiki.dfrobot.com/SEN0604). At 10 seconds a reading that is about 0.6 mAh, so some 3,000 readings from one pair of cells. Measure how long it really needs to settle.
- The box is pushed and pulled by hand: the pins must be held by the housing, not by the board.

---

## 5. Control and safety

```mermaid
---
title: "sd [interaction] WaterOneZone [Order, open, close]"
---
sequenceDiagram
    participant N as zone : ZoneNode
    participant H as hub : GardenHub
    participant M as main : MainValveNode
    participant A as ha : HomeAssistant
    N->>H: soil wetness
    H->>H: dry? allowed hours, litre limits, rain, frost
    H->>N: order: litres, time limit, order number
    H->>M: order: litres, time limit, order number
    par zone node
        N->>N: check order, fill reserve, open
    and main valve node
        M->>M: check order, fill reserve, open
    end
    Note over N,M: Both close alone at their limit, with or without radio
    N->>H: closed, litres used
    H->>M: close
    H->>A: result
```

**A node opens only if all are true**

- The order came encrypted, from the hub it is paired with.
- The order number is new, so a repeat can't water twice.
- Litres and minutes are within the node's own limits.
- The energy reserve is full enough to open and to close.
- No fault is active.

**What flow metering adds**

- Doses in litres, not only in minutes.
- **Too much flow:** a hose came off. Both valves close.
- **No flow:** the tap is shut, a filter is blocked or a valve is stuck.
- **Main valve meters more than the bed:** the shared pipe leaks.
- **Bed valve stuck open:** the main valve still stops the water.

**When something goes wrong**

| Event | What the system does | What you notice |
|---|---|---|
| Internet is down | Nothing changes; the hub works locally | Nothing at home; no access from outside |
| Wi-Fi is down | Hub keeps the schedule and the nodes | App connects to the hub over Bluetooth, nearby; Home Assistant waits |
| Hub loses power | Running nodes finish and close; nothing new starts | Home Assistant shows the hub as offline |
| Bluetooth to a node drops | Node finishes and closes; hub retries | That bed is marked out of reach |
| Node battery is low | Node refuses to open; closes early if it drops during watering | Alert with the bed number |
| Node restarts | Closes the valve first, then connects | Watering is recorded as interrupted |
| Hose comes off after the node | High flow: bed node and main valve close within seconds | Alert: check bed |
| Shared pipe leaks | Main valve meters more than the bed node; both close | Alert: check the pipe |
| Main valve node is out of reach or empty | No bed can be watered; a running one still closes | Alert: main valve. This node matters most |
| Leak before the main valve | Not seen by any node | Only the hand tap helps |
| Cells taken out during watering | The energy reserve closes the valve | Watering is recorded as interrupted |
| Wetness sensor fails | Small daily dose instead of automatic watering | Alert: check the stake in that zone |
| Temperature falls toward 0 °C | Outdoor main valve locked, outdoor pipes emptied; the greenhouse runs on its own branch | Message: pipes emptied |
| Emptying not confirmed | Outdoor water stays off | Alert: shut the hand tap |

**Emptying before frost**

```mermaid
---
title: "act [activity] FrostProtection [Empty the outdoor pipe]"
---
flowchart LR
    I((" ")):::initial --> T("Read lowest outdoor<br/>temperature and trend")
    T --> Q{"0 °C within 6 h,<br/>or 2 °C now?"}
    Q -->|"[no]"| T
    Q -->|"[yes]"| L("Close and lock<br/>outdoor main valve")
    L --> C{"No flow?"}
    C -->|"[yes]"| O("Open zone valves 30 min,<br/>pressure falls")
    O --> D("Drain valves open<br/>by spring")
    D --> W("Stay locked until<br/>24 h above 5 °C")
    W --> R("Refill slowly,<br/>leak check")
    R --> F(((" "))):::final
    C -->|"[no]"| A("Alert: shut<br/>the hand tap")
    A --> F
    classDef initial fill:#000,stroke:#000
    classDef final fill:#000,stroke:#000
```

- The start values are agreed; they stay adjustable in the app.
- Spring drain valves open [below about 0.2 bar](https://www.gardena.com/au/products/watering/pipeline/drain-valve/901015901.html) and need no electronics. Opening the zone valves only releases the pressure: the planned Hunter valves are [made for 1.5 to 10 bar](https://hunterindustries.com/en-metric/print/pdf/node/920).
- The system knows that the valve is locked and no water flows. It cannot see whether the pipe is empty, so slope and drain valves are checked once by hand.

---

## 6. Evaluation

Verdict: **worth prototyping.** The open risks are the hub's memory with 20 links next to Wi-Fi, the energy of the valve pulse, and the cost of one box per zone. For a few beds along one wall, the single-unit design is cheaper and simpler.

### Compared with the first design (one wired unit)

| Topic | First design: one unit | This design: hub and nodes | So |
|---|---|---|---|
| Reach | As far as valve and probe cables go | As far as Bluetooth goes; up to 16 zones | Better for larger gardens |
| Installation | Cable and pipe to every zone | One shared pipe; no cables to the beds | Easier |
| Flow | None, place reserved | Measured in every bed | Litres and fault alerts |
| Soil detail | Full probe in every bed | Wetness in every bed, one movable full probe | Detail where you want it, not everywhere at once |
| Access | Phone nearby | Phone, Home Assistant, schedule | From the sofa; more software |
| Electronics | One board, one battery | Hub, main valve, probe and one node per bed, each on 2 AA | Costs more; cells to change once a year |
| Leak risk | Pipes are empty when idle | Pressure only while watering; two valves in a row | Solved by the main valve |

### Hub chip

| Option | For | Against | Use |
|---|---|---|---|
| **nRF52840 + nRF7002** | Supported by Nordic; the Wi-Fi kit plugs onto your board | Tight memory; Nordic lists no Matter over Wi-Fi for it; last SDK line with nRF52 | **Prototype** |
| nRF54LM20 + nRF7002 | Same SDK; Nordic lists Matter over Wi-Fi | New board to buy and bring up | Product candidate |
| ESP32 with Wi-Fi and Bluetooth | One cheap chip | Second toolchain; hub and node share less code | Fallback if memory fails |
| Small Linux board | Most room and the easiest software | Cost, power, start-up time, updates | If the hub must do much more |

The Matter entries come from Nordic's [hardware requirements](https://nrfconnectdocs.nordicsemi.com/addons/ncs-matter/latest/matter/getting_started/hw_requirements.html). Matter already has device types for [water valves](https://developer.apple.com/forums/thread/844622) and, since version 1.5, [soil sensors](https://csa-iot.org/newsroom/matter-1-5-introduces-cameras-closures-and-enhanced-energy-management-capabilities/). But one developer reports that Apple Home still rejects both. Home Assistant takes MQTT today, so that comes first.

### What already exists

[LinkTap](https://www.openhab.org/addons/bindings/linktap/) sells a gateway with battery tap timers, flow alerts and local control. [Gardena](https://homey.app/en-gb/best-buy-guide/irrigation-controllers/) pairs valve control with a soil sensor. The reason to build this one is the combination per bed: valve, litres and wetness in one node, closed loop, local, plus a movable soil probe.

---

## 7. Build order

| Step | Build | Proven when |
|---|---|---|
| 1. Link | Hub and one node on two DKs, an LED as the valve | The LED goes off on time with the hub unplugged |
| 2. Wi-Fi | nRF7002 EK on the hub, Home Assistant, memory measured | Wi-Fi and 20 Bluetooth links run for a day with memory to spare. Otherwise change the hub chip here. |
| 3. Node | Valve, flow and wetness on the bench | It stops at a set number of litres, closes when the cells are pulled, and the measured current fits one year. |
| 4. Four beds | Schedule, app, main valve, soil probe | One lost node never disturbs the others, and a stuck bed valve is stopped by the main valve. |
| 5. Garden | Boxes, mains outlet, real water | One week of daily use |
