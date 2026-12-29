# Dewly hardware – system, logical and physical architecture

> **Status:** rev A draft, 21 December 2026. Built on the approved decisions HW-D1 to HW-D13 and HW-D14 (hub module waiting for a yes) in [README.md](README.md).
> **Diagrams:** SysML in Mermaid, as [docs/05](../docs/05-sysml-diagrams.md) asks. Rendered overviews: [A1 system](renders/A1-system-architecture.png), [A2 logical](renders/A2-logical-architecture.png), [A3 physical](renders/A3-physical-architecture.png).

The three layers answer three questions, and each one traces to the one above:

| Layer | Question | Main elements | Traces to |
|---|---|---|---|
| **1. System (SA)** | What must the hardware do, and with what does it work? | System functions SF, external actors, system interfaces | docs/06 requirements (W, A, F, D) |
| **2. Logical (LA)** | Which jobs are there, independent of parts? | Logical components LC, logical flows, functional chains FC | SF, docs/08 (HUB, NOD, MVN, PRB) |
| **3. Physical (PA)** | Which boards, parts, cables and boxes do those jobs? | Physical components PC, physical links, interface table | LC, schematics, housing |

---

## 1. System architecture

### 1.1 Context

![System architecture](renders/A1-system-architecture.png)

```mermaid
---
title: "ibd [block] DewlyHardwareContext [System context]"
---
flowchart LR
    subgraph SYS["«block» DewlyHardware"]
        HUB["hub : GardenHub"]
        MVN["mainValve : MainValveNode [2..3]"]
        ZN["zone : ZoneNode [1..16]"]
        PRB["probe : SoilProbe"]
    end
    GARD(["«actor» Gardener"])
    PHONE["phone : PhoneApp"]
    HA["homeAssistant : HomeAssistant"]
    ROUTER["router : WiFiAccessPoint"]
    MAINS["socket : MainsOutletRCD"]
    WATER["supply : WaterSource"]
    SOIL["soil : GardenSoil"]
    AIR["air : Weather"]
    MAINS -->|"«flow» power : 230 V AC → 5 V SELV"| HUB
    ROUTER ---|"wifi : 802.11 2.4/5 GHz"| HUB
    HA ---|"mqtt : MQTT over Wi-Fi"| ROUTER
    PHONE ---|"ble : Bluetooth LE"| HUB
    HUB ---|"ble : Coded PHY"| MVN
    HUB ---|"ble : Coded PHY"| ZN
    HUB ---|"ble : Coded PHY"| PRB
    WATER -->|"«flow» water"| MVN
    MVN -->|"«flow» water"| ZN
    ZN -->|"«flow» water"| SOIL
    SOIL -->|"«flow» wetness, temperature"| ZN
    SOIL -->|"«flow» moisture, EC, pH"| PRB
    AIR -->|"«flow» temperature, frost"| ZN
    GARD -->|"«flow» cells, STOP, button"| SYS
```

### 1.2 System functions

| ID | The hardware shall… | From |
|---|---|---|
| SF1 | Open and close water to one zone on an order with litres and a time limit | A2, W5 |
| SF2 | End watering by itself at the litres or the time limit, without radio | A2, F5 |
| SF3 | Close every valve when cells are pulled, at every start-up, and on STOP ALL | F5, G2 |
| SF4 | Measure soil wetness and soil temperature per zone | A1, F1 |
| SF5 | Meter water per zone and per main valve | W3, A4 |
| SF6 | Measure air temperature for frost lockout and emptying | F2, F6 |
| SF7 | Analyse soil (moisture, temperature, EC, pH) on request | D5 |
| SF8 | Link up to 20 devices to the hub over 50 m and through the cellar wall | D2, D4, F7 |
| SF9 | Connect the hub to Home Assistant over Wi-Fi, and keep working without it | D3 |
| SF10 | Keep time, schedules and history through a power cut | D3, G5 |
| SF11 | Let the gardener act at the devices: pair, water 5 min, STOP ALL, see state | G1, G2 |
| SF12 | Run a year on two AA cells per battery device | D1 |
| SF13 | Survive outdoors: rain, sun, frost, ESD and surges on long wires | F4, G10 |

### 1.3 System modes

```mermaid
---
title: "stm [state machine] BatteryDevice [Hardware modes]"
---
stateDiagram-v2
    [*] --> SafeStart
    SafeStart --> Sleep : valve closed / reserve empty
    Sleep --> Measure : timer [hourly]
    Measure --> Sleep : reading sent
    Sleep --> Charging : order [V_RES < 8.8 V]
    Charging --> Watering : V_RES ≥ 8.8 V / open pulse
    Charging --> Sleep : timeout / alert
    Watering --> Sleep : litres or time reached / close pulse
    Watering --> HoldUp : cells pulled (LPCOMP)
    HoldUp --> [*] : close pulse from reserve
    Sleep --> FrostLock : T < 3 °C and outdoor
    FrostLock --> Sleep : T ≥ 3 °C or emptying order
```

---

## 2. Logical architecture

### 2.1 Logical components

![Logical architecture](renders/A2-logical-architecture.png)

| ID | Logical component | Job | Realises |
|---|---|---|---|
| LC1 | Energy source | Deliver energy from cells or 5 V; survive wrong polarity | SF12, SF13 |
| LC2 | Power conditioning | Make a stable 3.3 V rail from any cell state | SF12 |
| LC3 | Energy reserve | Store one open and one close pulse; know its charge | SF1, SF3 |
| LC4 | Hold-up | Keep the controller alive from the reserve when cells are gone | SF3 |
| LC5 | Valve actuation | Drive a latching coil both ways; sense coil current | SF1, SF2, SF3 |
| LC6 | Soil sensing | Wetness and soil temperature, powered only while read | SF4 |
| LC7 | Flow metering | Count pulses with the CPU asleep | SF5 |
| LC8 | Environment sensing | Air temperature and humidity | SF6 |
| LC9 | Device control | Orders, limits, time-outs, safe start, fault handling | SF1–SF3 |
| LC10 | Short-range radio | Bluetooth LE, Coded PHY, encrypted links | SF8 |
| LC11 | Local interface | Buttons, LEDs, buzzer | SF11 |
| LC12 | Protection | ESD, surge, over-current, reverse polarity | SF13 |
| LC13 | Garden coordinator (hub) | Rules, schedules, flow balance, frost logic | SF1, SF6, SF9 |
| LC14 | Home gateway (hub) | Wi-Fi, MQTT, Home Assistant | SF9 |
| LC15 | Timekeeping and storage (hub) | RTC with backup, history and firmware flash | SF10 |
| LC16 | Soil lab interface (probe) | 5 V and RS-485 to the soil sensor | SF7 |

```mermaid
---
title: "bdd [package] DewlyLogical [Logical components]"
---
classDiagram
    class BatteryDeviceLogic {
        <<block>>
    }
    class HubLogic {
        <<block>>
    }
    class LC1_EnergySource {
        <<block>>
    }
    class LC2_PowerConditioning {
        <<block>>
    }
    class LC3_EnergyReserve {
        <<block>>
    }
    class LC4_HoldUp {
        <<block>>
    }
    class LC5_ValveActuation {
        <<block>>
    }
    class LC6_SoilSensing {
        <<block>>
    }
    class LC7_FlowMetering {
        <<block>>
    }
    class LC8_EnvironmentSensing {
        <<block>>
    }
    class LC9_DeviceControl {
        <<block>>
    }
    class LC10_ShortRangeRadio {
        <<block>>
    }
    class LC11_LocalInterface {
        <<block>>
    }
    class LC12_Protection {
        <<block>>
    }
    class LC13_GardenCoordinator {
        <<block>>
    }
    class LC14_HomeGateway {
        <<block>>
    }
    class LC15_TimeAndStorage {
        <<block>>
    }
    class LC16_SoilLabInterface {
        <<block>>
    }
    BatteryDeviceLogic *-- LC1_EnergySource
    BatteryDeviceLogic *-- LC2_PowerConditioning
    BatteryDeviceLogic *-- LC3_EnergyReserve
    BatteryDeviceLogic *-- LC4_HoldUp
    BatteryDeviceLogic *-- LC5_ValveActuation
    BatteryDeviceLogic *-- LC6_SoilSensing
    BatteryDeviceLogic *-- LC7_FlowMetering
    BatteryDeviceLogic *-- LC8_EnvironmentSensing
    BatteryDeviceLogic *-- LC9_DeviceControl
    BatteryDeviceLogic *-- LC10_ShortRangeRadio
    BatteryDeviceLogic *-- LC11_LocalInterface
    BatteryDeviceLogic *-- LC12_Protection
    BatteryDeviceLogic *-- LC16_SoilLabInterface
    HubLogic *-- LC1_EnergySource
    HubLogic *-- LC2_PowerConditioning
    HubLogic *-- LC10_ShortRangeRadio
    HubLogic *-- LC11_LocalInterface
    HubLogic *-- LC12_Protection
    HubLogic *-- LC13_GardenCoordinator
    HubLogic *-- LC14_HomeGateway
    HubLogic *-- LC15_TimeAndStorage
    HubLogic *-- LC8_EnvironmentSensing
```

### 2.2 Logical flows in a battery device

```mermaid
---
title: "ibd [block] BatteryDeviceLogic [Energy, command and measurement flows]"
---
flowchart LR
    subgraph BD["«block» BatteryDeviceLogic"]
        LC1["lc1 : EnergySource"]
        LC2["lc2 : PowerConditioning"]
        LC3["lc3 : EnergyReserve"]
        LC4["lc4 : HoldUp"]
        LC5["lc5 : ValveActuation"]
        LC6["lc6 : SoilSensing"]
        LC7["lc7 : FlowMetering"]
        LC8["lc8 : EnvironmentSensing"]
        LC9["lc9 : DeviceControl"]
        LC10["lc10 : ShortRangeRadio"]
        LC11["lc11 : LocalInterface"]
        LC12["lc12 : Protection"]
    end
    LC1 -->|"«flow» raw energy"| LC2
    LC1 -->|"«flow» raw energy"| LC3
    LC2 -->|"«flow» 3.3 V"| LC9
    LC3 -->|"«flow» pulse energy"| LC5
    LC3 -.->|"«flow» only when cells are gone"| LC4
    LC4 -->|"«flow» hold-up energy"| LC2
    LC9 -->|"«flow» open, close"| LC5
    LC5 -->|"«flow» coil current"| LC9
    LC3 -->|"«flow» charge level"| LC9
    LC1 -->|"«flow» cells present"| LC9
    LC6 -->|"«flow» wetness, soil T"| LC9
    LC7 -->|"«flow» litres"| LC9
    LC8 -->|"«flow» air T, humidity"| LC9
    LC9 ---|"link : encrypted orders and reports"| LC10
    LC11 ---|"ui : button, LED"| LC9
    LC12 -.-|"guards every outside line"| LC5
```

### 2.3 Functional chains

| Chain | Steps (logical components in order) | Must hold |
|---|---|---|
| **FC1 Automatic watering** | LC6 wetness → LC9 → LC10 → hub LC13 decides → LC10 → LC9 order → LC3 charge → LC5 open → LC7 count → LC9 limit → LC5 close → LC10 report | HUB-3, HUB-4, NOD-1 to NOD-3, NOD-6 |
| **FC2 Cells pulled while watering** | LC1 cells gone → LC9 (LPCOMP) → LC4 hold-up → LC5 close from LC3 | NOD-4, F5 |
| **FC3 STOP ALL** | Hub LC11 button → LC13 → LC10 close to every device → LC9 → LC5 close; each device also closes on its own time limit | G2, NOD-2 |
| **FC4 Frost emptying** | LC8 air T → LC10 → hub LC13 trend + forecast (LC14) → main valve LC5 close and lock → zone LC5 open 30 min → close | HUB-19 to HUB-22, NOD-14, MVN-5 |
| **FC5 Soil analysis** | Probe LC11 button → LC16 5 V on → RS-485 reading → LC9 quality flag → LC10 → hub LC15 store → app | PRB-1 to PRB-4 |

```mermaid
---
title: "sd [interaction] FC2 [Cells pulled while watering]"
---
sequenceDiagram
    participant C as lc1 : EnergySource
    participant K as lc9 : DeviceControl
    participant H as lc4 : HoldUp
    participant R as lc3 : EnergyReserve
    participant V as lc5 : ValveActuation
    C-->>K: cells gone (VBAT_RAW → 0 V, LPCOMP)
    R->>H: VRES ≥ 6 V
    H->>K: 2.5 V hold-up keeps 3.3 V rail
    K->>V: close pulse 250 ms
    R->>V: pulse energy
    V-->>K: coil current seen (IPROPI)
    K->>K: store "closed on cell loss", sleep
```

---

## 3. Physical architecture

### 3.1 Physical components

![Physical architecture](renders/A3-physical-architecture.png)

```mermaid
---
title: "bdd [package] DewlyPhysical [Boards, modules and harness]"
---
classDiagram
    class NodeEnclosure {
        <<block>>
        +material : ASA
        +ip : IP66
        +size : 72 x 46 x 130 mm
    }
    class DWL_NODE {
        <<block>>
        +layers : 4
        +size : 80 x 50 mm
    }
    class MDBT50Q {
        <<block>>
        +chip : nRF52840
    }
    class DWL_STAKE {
        <<block>>
        +sensor : capacitive
        + NTC
    }
    class HubEnclosure {
        <<block>>
        +material : ASA
        +ip : IP66
    }
    class DWL_HUB {
        <<block>>
        +layers : 4
        +size : 100 x 70 mm
    }
    class AN02U53U {
        <<block>>
        +chips : nRF5340
        + nRF7002
    }
    class Valve458200 {
        <<block>>
        +coil : 4.8 ohm latching
    }
    class ReedFlowMeter {
        <<block>>
    }
    class SEN0604 {
        <<block>>
        +bus : RS-485 Modbus
    }
    class Adapter5V {
        <<block>>
        +output : 5 V 2 A SELV
    }
    NodeEnclosure *-- DWL_NODE
    NodeEnclosure *-- "2" AACell
    DWL_NODE *-- MDBT50Q
    DWL_NODE o-- DWL_STAKE : M8 cable
    DWL_NODE o-- ReedFlowMeter : M8 cable
    DWL_NODE o-- Valve458200 : 2-wire
    DWL_NODE o-- SEN0604 : variant P
    HubEnclosure *-- DWL_HUB
    DWL_HUB *-- AN02U53U
    DWL_HUB o-- Adapter5V : gland cable
```

### 3.2 Allocation: logical → physical

| LC | Battery device (DWL-NODE Z/M/P) | Hub (DWL-HUB) |
|---|---|---|
| LC1 Energy source | BT1 2 × AA, U103 LM66100 | J101, F101, D101, U102/U103 LM66100, 5 V adapter |
| LC2 Power conditioning | U101 TPS63900 | U101 TLV62569 |
| LC3 Energy reserve | U301 TPS61040, C301–C304, R307/R308 | – |
| LC4 Hold-up | U102 TPS70925, U104 LM66100 | – |
| LC5 Valve actuation | U302 DRV8876, R311, D301, J301, Hunter 458200 | – |
| LC6 Soil sensing | J401, Q401, R402–R403, DWL-STAKE (S1) | – |
| LC7 Flow metering | J402, R404, R405, C402, reed meter | – |
| LC8 Environment sensing | U401 SHT40 | U205 SHT40 |
| LC9 Device control | U201 nRF52840 (firmware), Y201 | – |
| LC10 Short-range radio | U201 radio, chip antenna or u.FL | U201 nRF5340 network core, ANT1 |
| LC11 Local interface | SW401, D401 | SW401 STOP, SW402, D401 Wi-Fi and D404 Nodes RGB, BZ401 |
| LC12 Protection | U402, D301, D102, LM66100 | U402, D101, F101, F102 |
| LC13 Garden coordinator | – | U201 nRF5340 app core (firmware) |
| LC14 Home gateway | – | U201 nRF7002, ANT2 |
| LC15 Time and storage | – | U204 RV-3028 + C204, U203 MX25R6435F |
| LC16 Soil lab interface | U501 TPS61023, U502 THVD1410, J501, SEN0604 (P only) | – |

### 3.3 Physical links and interfaces

| Link | From → to | Connector, cable | Signals or medium | Limits |
|---|---|---|---|---|
| PL1 Cells | Battery bay → DWL-NODE J101 | Spring contacts, 2-wire | VBAT_RAW, GND | 1.8–3.7 V |
| PL2 Valve | J301 → Hunter 458200 | 2-pin pluggable, 2 × 0.75–2.5 mm², via M12 gland | OUT1, OUT2 | 9 V, ~1.6 A, 250 ms; ≤ 10 m |
| PL3 Stake | J401 → DWL-STAKE | M8 4-pin A-coded, 1 m | VSTK, GND, WET, NTC | 3.3 V, 5 ms bursts |
| PL4 Flow | J402 → reed meter | M8 4-pin A-coded | FLOW, GND, VSW, spare | Contact, no power |
| PL5 Probe sensor | J501 → SEN0604 | 4-wire, inside the clamp | 5V_SENS, GND, A, B | 5 V, RS-485, 9600 baud (check) |
| PL6 Hub power | Adapter → DWL-HUB J101 | 2-wire through M16 gland | 5 V, GND | 5 V SELV only (HUB-18) |
| PL7 Service | USB-C J102 | USB 2.0 inside the lid | VBUS, D+, D− | Bench only |
| PL8 Hub antennas | U201 u.FL → ANT1 / ANT2 | 150 mm pigtail to RP-SMA; FPC antenna | 2.4 GHz BLE; 2.4/5 GHz Wi-Fi | ≥ 60 mm apart |
| RF1 Garden link | Hub ANT1 ↔ every node | Air | BLE Coded PHY, 125 kbit/s, +8 dBm | 50 m open view; 20 links |
| RF2 Home link | Hub ANT2 ↔ router | Air | Wi-Fi 6, WPA3, MQTT | Through the house wall |
| RF3 Setup | Phone ↔ hub | Air | BLE 1M PHY | Near the hub |

### 3.4 Deployment

```mermaid
---
title: "pkg [package] DewlyDeployment [Where each physical part is installed]"
---
flowchart TB
    subgraph HOUSE["«package» House"]
        R["router"]
        HA["Home Assistant"]
    end
    subgraph WALL["«package» Outside wall, under the eaves"]
        HUBX["DWL-HUB in hub box + BLE dipole"]
        ADP["5 V adapter on an RCD socket"]
    end
    subgraph CELLAR["«package» Cellar, frost-free"]
        M1["DWL-NODE-M + main valve MV1 (outdoor)"]
        M2["DWL-NODE-M + main valve MV2 (greenhouse)"]
    end
    subgraph GARDEN["«package» Garden"]
        Z["DWL-NODE-Z ×1..16 on 20 mm stakes, 30 cm high"]
        ST["DWL-STAKE in each bed"]
        D["spring drain valves at low points"]
    end
    subgraph SHED["«package» Shed or house"]
        P["DWL-NODE-P soil probe, carried to the beds"]
    end
    ADP -->|"«flow» 5 V"| HUBX
    HUBX -.-|"Wi-Fi"| R
    HUBX -.-|"BLE through the wall"| M1
    HUBX -.-|"BLE through the wall"| M2
    HUBX -.-|"BLE 50 m"| Z
    HUBX -.-|"BLE"| P
    Z ---|"M8"| ST
```

---

## 4. Traceability summary

| System function | Logical components | Physical realisation | Verified by |
|---|---|---|---|
| SF1 Water a zone | LC3, LC5, LC9, LC10 | N3, N2 | NOD-1/NOD-2 tests |
| SF2 End by itself | LC9, LC7 | U201 timers, J402 | NOD-2 test, no radio |
| SF3 Always close | LC1, LC3, LC4, LC5, LC11 | U103/U104, U102, C30x, U302, hub SW401 | NOD-4/NOD-5 fault injection |
| SF4 Soil | LC6 | S1, N4 | H-M5 |
| SF5 Flow | LC7 | J402, reed meter | NOD-6 bucket test |
| SF6 Frost | LC8, LC13 | U401, U205 | HUB-19, cold evening |
| SF7 Soil analysis | LC16 | N5, SEN0604 | PRB-1 |
| SF8 Garden radio | LC10 | MDBT50Q, AN02U53U, ANT1 | H-M4, HUB-13 soak |
| SF9 Home | LC14 | AN02U53U nRF7002, ANT2 | HUB-16 |
| SF10 Time and history | LC15 | U204, U203 | G5 power-cut test |
| SF11 At the device | LC11 | SW401/D401, hub SW401/402, D401, D404, BZ401 | G2 |
| SF12 A year on cells | LC1–LC4 | N1, N3 | H-M3, NOD-10 |
| SF13 Outdoors | LC12 | U402, D301, housings | F4, IP and ESD tests |
