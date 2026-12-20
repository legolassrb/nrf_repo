# System architecture – nRF52840 starter

> **Scope:** the firmware in `app/` as it is today (v0.1.0), running on the nRF52840 DK. This shows the hardware, the outside world and how they connect. For the parts inside the firmware, see [Software architecture](software-architecture.md).
>
> **Facts taken from:** `build/<preset>/app/zephyr/zephyr.dts` and `.config` (NCS v3.4.2). After a board or overlay change, re-check them there.

---

## 1. Context

```mermaid
flowchart LR
    DEV["Developer Mac<br/>west, cmake, nrfutil, tio"]
    subgraph DK["nRF52840 DK (PCA10056)"]
        JL["Interface MCU<br/>J-Link OB<br/>(USB J2)"]
        SOC["nRF52840 SoC<br/>Cortex-M4F 64 MHz<br/>1 MB flash · 256 KB RAM"]
        IO["LED1 · LED2<br/>Button 1"]
        ANT["PCB antenna<br/>2.4 GHz"]
    end
    PHONE["Phone<br/>nRF Connect for Mobile"]

    DEV <-->|"USB: SWD flash/debug<br/>+ virtual COM port<br/>+ RTT over SWD"| JL
    JL <-->|"SWD"| SOC
    JL <-->|"UART0 115200 8N1"| SOC
    SOC --- IO
    SOC --- ANT
    ANT -. "BLE advertising<br/>(ble preset only)" .-> PHONE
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

```text
Flash 1 MB  0x0000_0000 ┌────────────────────────────┐
                        │ app (zephyr.hex)           │ plain 49 KB · rtt 50 KB · ble 120 KB
                        ├────────────────────────────┤
                        │ free                       │
            0x0010_0000 └────────────────────────────┘
RAM 256 KB  0x2000_0000 ┌────────────────────────────┐
                        │ data, bss, stacks, heap    │ plain 11 KB · rtt 12 KB · ble 24 KB
                        ├────────────────────────────┤
                        │ free                       │
            0x2004_0000 └────────────────────────────┘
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
flowchart TB
    BASE["prj.conf<br/>GPIO · logging · UART console<br/>asserts · stack protection"]
    BASE --> PLAIN["plain<br/>logs → UART0"]
    BASE --> BLE["ble<br/>+ overlay-ble.conf<br/>logs → UART0, + BLE beacon"]
    BASE --> RTT["rtt<br/>+ overlay-rtt.conf<br/>logs → RTT, UART console off"]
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
flowchart LR
    SRC["app/<br/>src, conf, overlay"] --> SYS["Zephyr sysbuild<br/>(ncs/zephyr/share/sysbuild)"]
    NCS["ncs/nrf v3.4.2<br/>(submodule, west manifest)<br/>+ zephyr, modules"] --> SYS
    SYS --> HEX["build/&lt;preset&gt;/app/zephyr/zephyr.hex"]
    HEX -->|"west flash (J-Link, SWD)"| SOC["nRF52840"]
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
