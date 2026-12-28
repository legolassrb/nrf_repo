# System architecture – nRF52840 starter

> **Scope:** the firmware in `app/` as it is today (v0.1.0), running on the nRF52840 DK. This shows the hardware, the outside world and how they connect. For the parts inside the firmware, see [Software architecture](software-architecture.md).
>
> **Facts taken from:** `build/<preset>/app/zephyr/zephyr.dts` and `.config` (NCS v3.4.2). After a board or overlay change, re-check them there.

---

## 1. Context

```mermaid
---
title: "ibd [block] StarterSystem [Connections]"
---
flowchart LR
    DEV["mac : DeveloperMac<br/>west · cmake · nrfutil · tio"]
    subgraph DK["dk : NRF52840_DK (PCA10056)"]
        JL["probe : InterfaceMCU<br/>J-Link OB, USB J2"]
        SOC["soc : nRF52840<br/>Cortex-M4F 64 MHz<br/>1 MB flash · 256 KB RAM"]
        IO["ui : LedsAndButtons<br/>LED1 · LED2 · Button 1"]
        ANT["antenna : PcbAntenna<br/>2.4 GHz"]
    end
    PHONE["phone : Phone<br/>nRF Connect for Mobile"]

    DEV ---|"usb : USB<br/>SWD · VCOM · RTT"| JL
    JL ---|"swd : SWD<br/>flash, debug, RTT"| SOC
    JL ---|"uart0 : UART<br/>115200 8N1"| SOC
    SOC ---|"gpio : GPIO<br/>P0.13 · P0.14 · P0.11"| IO
    SOC ---|"rf : RF"| ANT
    ANT -.->|"«flow» advertising : BLE<br/>ble preset only"| PHONE
```

The DK has two MCUs. The **interface MCU** (J-Link OB) sits between the Mac and the nRF52840. It does three things over one USB cable:

| Channel | Used for | Preset |
|---|---|---|
| SWD | `west flash`, `west debug`, `nrfutil device recover` | all |
| Virtual COM port (`/dev/tty.usbmodem…`) bridged to UART0 | console and logs | `plain`, `ble` |
| RTT (SEGGER Real-Time Transfer) over SWD | console and logs, no UART | `rtt` |

---

## 2. Hardware used by the firmware

| Function | DK label | Devicetree | nRF52840 pin | Electrical |
|---|---|---|---|---|
| Heartbeat LED | LED1 | `led0` alias → `led_0` | P0.13 | active low |
| Toggle LED | LED2 | `led1` alias → `led_1` | P0.14 | active low |
| User input | Button 1 | `sw0` alias → `button_0` | P0.11 | active low, internal pull-up |
| Console UART | – | `uart0` @ 0x40002000 | TX P0.06, RX P0.08 | 115200 baud (set in the app overlay) |
| Radio | antenna | `radio` | – | 2.4 GHz, BLE 1M PHY advertising |
| Low-frequency clock | X2 | – | – | 32.768 kHz crystal (`CLOCK_CONTROL_NRF_K32SRC_XTAL`) |

The DK board files name these, not the firmware. The firmware asks for the aliases `led0`, `led1` and `sw0`. Moving a function to another pin is a change to `app/boards/nrf52840dk_nrf52840.overlay` only.

> Watch out: the DK silkscreen counts from 1 (LED1, Button 1), but devicetree counts from 0 (`led0`, `sw0`).

---

## 3. Memory

MCUboot is off (`sysbuild.conf`), so this is a **single image**: the app starts at flash address 0x0 and uses the whole chip. There are no partitions yet.

```mermaid
---
title: "bdd [block] nRF52840 [Memory, single image]"
---
classDiagram
    class nRF52840 {
        <<block>>
    }
    class Flash {
        <<block>>
        +base = 0x0000_0000
        +size = 1 MB
    }
    class RAM {
        <<block>>
        +base = 0x2000_0000
        +size = 256 KB
    }
    class AppImage {
        <<block>>
        +start = 0x0000_0000
        +file = zephyr.hex
        +sizePlain = 49 KB
        +sizeRtt = 50 KB
        +sizeBle = 120 KB
    }
    class AppData {
        <<block>>
        +contents = data, bss, stacks, heap
        +sizePlain = 11 KB
        +sizeRtt = 12 KB
        +sizeBle = 24 KB
    }
    nRF52840 *-- Flash : flash
    nRF52840 *-- RAM : ram
    Flash *-- AppImage : app
    RAM *-- AppData : appData
```

Baseline from the V3 run on 2026-12-20 (bytes):

| Preset | FLASH | RAM |
|---|---|---|
| plain | 49 248 | 10 816 |
| ble | 119 828 | 23 920 |
| rtt | 49 936 | 12 032 |

Compare every build with this table and note the difference in the merge request ([guidelines § 6](guidelines.md#6-build-and-check)).

---

## 4. Configurations (presets)

One source tree builds three variants. Each preset is the base `prj.conf` plus at most one overlay:

```mermaid
---
title: "bdd [package] app [Build configurations]"
---
classDiagram
    class StarterFirmware {
        <<block>>
        +kconfig = prj.conf
        +features = GPIO, logging, asserts, stack protection
        +console = UART0
    }
    class plain {
        <<block>>
        +overlay = none
        +logs = UART0
    }
    class ble {
        <<block>>
        +overlay = overlay-ble.conf
        +logs = UART0
        +bluetooth = broadcaster
        +deviceName = nRF52840-Starter
    }
    class rtt {
        <<block>>
        +overlay = overlay-rtt.conf
        +logs = RTT over SWD
        +uartConsole = off
    }
    StarterFirmware <|-- plain
    StarterFirmware <|-- ble
    StarterFirmware <|-- rtt
```

| Preset | Adds | Where to look at it |
|---|---|---|
| `plain` | – | `tio -b 115200 /dev/tty.usbmodem…` |
| `ble` | `CONFIG_BT`, broadcaster role, device name `nRF52840-Starter` | UART console + nRF Connect for Mobile scanner |
| `rtt` | RTT console and log backend; UART console and log backend off | `west rtt -d build/rtt -r jlink` |

The presets live in `app/CMakePresets.json` and build to `build/<preset>/`.

---

## 5. Build and delivery

```mermaid
---
title: "act [activity] BuildAndFlash [From source to the chip]"
---
flowchart LR
    I((" ")):::initial --> CFG
    SRC["app/ : Source<br/>src, conf, overlay"] --> CFG
    NCS["ncs/ : SDK v3.4.2<br/>nrf submodule, zephyr, modules"] --> CFG
    CFG("Configure<br/>sysbuild, cmake --preset") --> BLD("Build<br/>cmake --build")
    BLD --> HEX["zephyr.hex : Image<br/>build/#lt;preset#gt;/app/zephyr/"]
    HEX --> FL("Flash<br/>west flash, J-Link SWD")
    FL --> F(((" "))):::final
    classDef initial fill:#000,stroke:#000
    classDef final fill:#000,stroke:#000
```

- The toolchain (cmake, ninja, `arm-zephyr-eabi-gcc`, west) comes from the NCS v3.4.2 toolchain bundle. `scripts/env.sh` loads it.
- The SDK version is fixed by the `ncs/nrf` submodule pointer. Nothing else changes it.
- The image to program is `app/zephyr/zephyr.hex`. `merged.hex` only appears once MCUboot is on.

---

## 6. Limits and next steps (system level)

| Today | Consequence | When it changes |
|---|---|---|
| No bootloader | No over-the-air or serial firmware update; flashing needs the J-Link | MCUboot in `sysbuild.conf` + flash partitions |
| BLE advertising only, non-connectable | Phone can see the board, not talk to it | A GATT service and the peripheral role |
| No low-power design | UART and the LED loop keep the chip awake; this is not battery-ready | Needed for the irrigation nodes ([docs/07](../../docs/07-smart-irrigation-hub-architecture.md)) |
| One board target | Board pins come from the DK only | A custom board or a new overlay per board |
