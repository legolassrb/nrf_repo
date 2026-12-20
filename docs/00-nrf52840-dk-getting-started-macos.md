# 00 – nRF52840 DK: Getting Started & macOS Command-Line Development

> **Scope:** the Nordic Semiconductor nRF52840 Development Kit (PCA10056). The guide covers the board, which SDK and Zephyr version to pick, how to set up macOS, and a stable starter project that builds, flashes and debugs **from the command line**.
>
> **Status of information:** November 2026. Versions change, so check the links in [References](#13-references) before you pin anything.
>
> **Related doc:** [01 – Zephyr OS Getting Started](01-zephyr-os-getting-started.md)

---

## Table of contents

1. [TL;DR – the recommended stack](#1-tldr--the-recommended-stack)
2. [The board at a glance](#2-the-board-at-a-glance)
3. [Hardware details you will actually need](#3-hardware-details-you-will-actually-need)
4. [Software options and version recommendation](#4-software-options-and-version-recommendation)
5. [macOS setup (command line only)](#5-macos-setup-command-line-only)
6. [The stable starter project](#6-the-stable-starter-project)
7. [Build, flash, monitor, debug](#7-build-flash-monitor-debug)
8. [Making it reproducible (west manifest / CI)](#8-making-it-reproducible-west-manifest--ci)
9. [Testing with a phone (BLE)](#9-testing-with-a-phone-ble)
10. [Troubleshooting on macOS](#10-troubleshooting-on-macos)
11. [What to build next](#11-what-to-build-next)
12. [Cheat sheet](#12-cheat-sheet)
13. [References](#13-references)

---

## 1. TL;DR – the recommended stack

| Item | Recommendation | Why |
|---|---|---|
| SDK | **nRF Connect SDK (NCS) v3.4.x LTS**, at the latest patch (v3.4.2 at the time of writing) | First NCS long-term-support line (5 years). It is also **the last NCS branch that supports the nRF52 Series**. |
| Zephyr | **Zephyr 4.4 (Nordic fork)**, pulled in automatically by NCS 3.4 | NCS v3.4.0 is based on Zephyr 4.4; v3.4.1 moved to Zephyr 4.4.2. |
| Toolchain | NCS toolchain bundle (based on **Zephyr SDK v1.0.1**, GCC) | Installed and pinned by `nrfutil sdk-manager`. |
| Host | macOS on **Apple Silicon (arm64)** | Nordic tests on macOS 26 / arm64. The NCS toolchain on macOS x64 is listed as unsupported. |
| Programmer / debugger | On-board **SEGGER J-Link OB** + J-Link software (v9.82 or newer) + `nrfutil device` | No external probe needed. |
| Build system | `west` + CMake + Ninja + **sysbuild** (default in NCS) | Standard Zephyr flow, scriptable, CI friendly. |
| Board target | `nrf52840dk/nrf52840` | Hardware Model v2 (HWMv2) board name. |

> ⚠️ **Key peculiarity for the nRF52840:** NCS releases after the v3.4 branch will no longer support nRF52 devices. **Pin your projects to the v3.4.x LTS line** and update only within that line (3.4.2 → 3.4.3 …). Upstream (vanilla) Zephyr still supports `nrf52840dk/nrf52840` as a community board, if you ever need newer Zephyr features. See [section 4](#4-software-options-and-version-recommendation).

---

## 2. The board at a glance

The nRF52840 DK is a single-board kit for **Bluetooth LE, Bluetooth mesh, Thread, Zigbee, IEEE 802.15.4, ANT, NFC and proprietary 2.4 GHz** on the nRF52840 SoC. It can also be used for **Matter over Thread** (BLE for commissioning, Thread for transport) and **Amazon Sidewalk**. It can also be used for nRF52811 development.

### 2.1 SoC key figures (nRF52840)

| Feature | Value |
|---|---|
| CPU | Arm Cortex-M4F @ 64 MHz (FPU, DSP instructions) |
| Flash / RAM | 1 MB / 256 KB |
| Radio | 2.4 GHz multiprotocol: BLE 1M/2M/Coded PHY (Long Range), 802.15.4, ANT, proprietary |
| TX power | up to +8 dBm |
| Security | Arm CryptoCell-310 (AES, ECC, SHA, TRNG), ACL flash protection, APPROTECT |
| USB | Full-speed USB 2.0 device (native, separate from the debugger) |
| NFC | NFC-A tag (Type 2/Type 4) |
| Supply | 1.7 – 5.5 V (internal high-voltage regulator, can run directly from USB VBUS) |
| Peripherals | UARTE ×2, SPIM ×4 (one at 32 MHz), TWIM ×2, QSPI, I²S, PDM, PWM ×4, SAADC 12-bit (8 ch), COMP/LPCOMP, QDEC, TIMER ×5, RTC ×3, WDT, TEMP, RNG, PPI, GPIOTE, EGU |

### 2.2 Block diagram

```mermaid
---
title: "ibd [block] DevSetup [Mac and nRF52840 DK]"
---
flowchart LR
    subgraph PC["mac : MacHost"]
        WEST["build : west, CMake, Ninja"]
        JLINKSW["prog : J-Link SW, nrfutil device"]
        TERM["term : SerialTerminal<br/>screen / tio"]
    end
    subgraph DK["dk : NRF52840_DK (PCA10056)"]
        IMCU["probe : InterfaceMCU<br/>SEGGER J-Link OB, USB J2"]
        SOC["soc : nRF52840<br/>Cortex-M4F 64 MHz<br/>1 MB flash / 256 KB RAM"]
        QSPI["extFlash : QspiFlash<br/>MX25R6435F 64 Mbit"]
        IO["ui : LedsAndButtons<br/>4 LEDs / 4 buttons"]
        ARD["arduino : Headers<br/>Arduino Uno R3, GPIO"]
        ANT24["antenna : PcbAntenna<br/>2.4 GHz + SWF RF connector"]
        NFC["nfc : NfcConnector"]
        NUSB["nrfUsb : UsbPort<br/>J3, native"]
        PWR["power : PowerInput<br/>USB / Li-Po / CR2032 / external"]
    end
    WEST -->|"«flow» image : hex/elf"| JLINKSW
    JLINKSW ---|"usb : USB"| IMCU
    IMCU ---|"swd : SWD"| SOC
    IMCU ---|"uart : UART to VCOM"| SOC
    TERM ---|"vcom : /dev/tty.usbmodem*"| IMCU
    SOC ---|"qspi : QSPI"| QSPI
    SOC ---|"gpio : GPIO"| IO
    SOC ---|"gpio : GPIO"| ARD
    SOC ---|"rf : RF"| ANT24
    SOC ---|"nfct : NFC"| NFC
    SOC ---|"usbd : USB"| NUSB
    PWR -->|"«flow» supply : Power"| SOC
```

### 2.3 What is in the box

- nRF52840 DK board (PCA10056)
- NFC antenna (flex PCB)
- **No USB cable.** Most board revisions use **micro-USB**, so on a modern Mac you'll need a USB-C ↔ micro-USB cable.

---

## 3. Hardware details you will actually need

### 3.1 Connectors and switches

| Item | Purpose | Notes |
|---|---|---|
| **J2 – Interface MCU USB** | Power, programming, debugging, virtual COM port | Use this one for everyday development. |
| **J3 – nRF USB** | Native USB of the nRF52840 (HID, CDC-ACM, MSC, DFU) | Only active when your firmware enables USB. |
| **Power switch (SW8)** | Board on/off | — |
| **nRF power source switch** | Selects how the nRF is powered (VDD, Li-Po/VDDH, USB) | Leave in the default **VDD** position for normal development. |
| **SW6 – "nRF ONLY / DEFAULT"** | Disconnects the interface MCU and other on-board circuitry | Use **nRF ONLY** for accurate current measurement. |
| **Debug out (P20)** | Use the on-board J-Link to program an **external** nRF board | Handy later for custom PCBs. |
| **Current measurement header** | Measure SoC current with an ammeter or the Power Profiler Kit II | You must cut a solder bridge first (see the user guide for your board revision). |
| **NFC antenna connector** | NFC-A tag | — |
| **SWF RF connector** | Conducted RF measurements | — |

### 3.2 Default pin mapping (the ones used in samples)

| Function | Pin | Devicetree alias |
|---|---|---|
| LED1 / LED2 / LED3 / LED4 | P0.13 / P0.14 / P0.15 / P0.16 (active low) | `led0` … `led3` |
| Button1 / 2 / 3 / 4 | P0.11 / P0.12 / P0.24 / P0.25 (active low, pull-up) | `sw0` … `sw3` |
| UART0 TX / RX / RTS / CTS (→ VCOM) | P0.06 / P0.08 / P0.05 / P0.07 | `zephyr,console` |
| QSPI SCK / CSN / IO0–IO3 | P0.19 / P0.17 / P0.20–P0.23 | `mx25r64` |
| 32.768 kHz crystal | P0.00 / P0.01 | — (do not use as GPIO) |
| NFC antenna | P0.09 / P0.10 | Can be GPIO if NFC is disabled (`CONFIG_NFCT_PINS_AS_GPIOS` / DT `nfct-pins-as-gpios`) |
| Reset | P0.18 | Pin reset (configured by the build) |

> 💡 The authoritative source is the board devicetree: `zephyr/boards/nordic/nrf52840dk/nrf52840dk_nrf52840.dts` inside your NCS installation. After a build, the fully merged tree is in `build/<app>/zephyr/zephyr.dts`.

### 3.3 Power options

- USB (J2 or J3), 5 V
- External supply 1.7 – 5.0 V
- Li-Po battery connector
- CR2032 coin cell (on the back of the board)

For low-power work, combine **SW6 = nRF ONLY**, the current-measurement header and the **Power Profiler Kit II** (PPK2).

---

## 4. Software options and version recommendation

### 4.1 The landscape

| Option | Status (Nov 2026) | Use it when |
|---|---|---|
| **nRF Connect SDK v3.4.x LTS** (Zephyr 4.4 fork + Nordic libraries) | ✅ **Recommended.** Supported for 5 years. Last branch with nRF52 support. | New products and demos on the nRF52840. You get the full Nordic protocol stack set: SoftDevice Controller, Thread, Matter, Bluetooth mesh, NFC, ESB, MCUboot/DFU. |
| Upstream **Zephyr 4.5** (latest stable, released 2026-10-28) | ✅ Board supported upstream, community-maintained | You want the newest Zephyr features or plan to upstream code. You **lose** some Nordic-only parts (e.g. SoftDevice Controller as default, NCS libraries, Matter in NCS form). |
| Upstream **Zephyr 3.7 LTS3** | ✅ Supported until 2029-07 | Very conservative, safety-oriented work on vanilla Zephyr. Older APIs. |
| Upstream **Zephyr 4.6 = LTS4** (planned April 2027) | 🔜 | A future long-term base for vanilla Zephyr. |
| NCS v3.5+ / v4.x | ❌ **No nRF52 support** | Only for nRF54L / nRF54H / nRF53 / nRF91 / nRF70. |
| nRF5 SDK (legacy, bare-metal + SoftDevice) | ⚠️ Maintenance only | Maintaining legacy code. Not for new projects. |
| Arduino (Adafruit core), CircuitPython, Rust (Embassy) | Community | Quick hacks or a Rust-first team. Not covered here. |

### 4.2 Decision diagram

```mermaid
---
title: "act [activity] ChooseSdk [SDK for a new nRF52840 project]"
---
flowchart TD
    I((" ")):::initial --> A("Start a new<br/>nRF52840 project")
    A --> B{"Need Nordic stacks?<br/>Matter, Thread certified,<br/>SoftDevice Controller, ESB, NFC libs"}
    B -->|"[yes]"| C("Use nRF Connect SDK v3.4.x LTS<br/>Zephyr 4.4 fork")
    B -->|"[no]"| D{"Need newest Zephyr<br/>features or upstreaming?"}
    D -->|"[yes]"| E("Use upstream Zephyr 4.5<br/>board: nrf52840dk/nrf52840")
    D -->|"[no]"| G2{"Long-term vanilla<br/>Zephyr baseline?"}
    G2 -->|"[now]"| G("Use Zephyr 3.7 LTS3")
    G2 -->|"[from 2027]"| H("Use Zephyr 4.6 LTS4")
    C --> M{" "}
    E --> M
    G --> M
    H --> M
    M --> J("Pin the version in west.yml<br/>update only 3.4.x patches")
    J --> F(((" "))):::final
    classDef initial fill:#000,stroke:#000
    classDef final fill:#000,stroke:#000
```

### 4.3 Recommendation in one sentence

> Use **NCS v3.4.2 LTS** (or the newest 3.4.x patch), board target `nrf52840dk/nrf52840`. Pin it in a `west.yml` (section 8) and stay on the 3.4.x line for the life of nRF52840 projects. If you later want newer Zephyr on this board, port to upstream Zephyr, ideally **4.6 LTS4** once it is released.

### 4.4 Software stack diagram

```mermaid
---
title: "pkg [model] NcsStack [nRF Connect SDK layers]"
---
flowchart TB
    APP["«package» Application<br/>src/main.c, prj.conf, overlays"]
    subgraph NCS["«package» nRF Connect SDK v3.4.x"]
        NRFLIB["«package» Nordic libraries and samples<br/>sdk-nrf"]
        STACKS["«package» Protocol stacks<br/>SoftDevice Controller · Zephyr BT Host<br/>OpenThread · Matter · BT Mesh · ESB · NFC"]
        MCUBOOT["«package» MCUboot<br/>sysbuild image"]
        subgraph ZEPHYR["«package» Zephyr 4.4 (sdk-zephyr fork)"]
            KERNEL["Kernel: threads, scheduler,<br/>sync, timers, work queues"]
            SUBSYS["Subsystems: logging, shell,<br/>settings, FS, USB, net, PM"]
            DRIVERS["Device drivers<br/>devicetree-based"]
        end
        HAL["«package» nrfx HAL + MDK"]
    end
    HW["«block» nRF52840 SoC"]
    APP -.->|"«use»"| NRFLIB
    APP -.->|"«use»"| STACKS
    APP -.->|"«use»"| SUBSYS
    NRFLIB -.->|"«use»"| STACKS
    STACKS -.->|"«use»"| KERNEL
    SUBSYS -.->|"«use»"| KERNEL
    SUBSYS -.->|"«use»"| DRIVERS
    DRIVERS -.->|"«use»"| HAL
    KERNEL -.->|"«use»"| HAL
    HAL -.->|"«allocate»"| HW
    MCUBOOT -.->|"«allocate»"| HW
```

---

## 5. macOS setup (command line only)

Everything below happens in **Terminal** (zsh). There is no IDE requirement. If you want one later, VS Code with the *nRF Connect for VS Code* extension uses the same SDK install.

### 5.1 Setup flow

```mermaid
---
title: "act [activity] SetUpMac [Install steps 1 to 7]"
---
flowchart LR
    I((" ")):::initial --> S1("1. Xcode CLT<br/>+ Homebrew")
    S1 --> S2("2. SEGGER<br/>J-Link SW")
    S2 --> S3("3. nRF Util<br/>nrfutil")
    S3 --> S4("4. nrfutil install<br/>sdk-manager, device")
    S4 --> S5("5. sdk-manager install<br/>v3.4.2")
    S5 --> S6("6. Toolchain shell<br/>+ zephyr-env.sh")
    S6 --> S7("7. Build blinky<br/>west build / flash")
    S7 --> F(((" "))):::final
    classDef initial fill:#000,stroke:#000
    classDef final fill:#000,stroke:#000
```

### 5.2 Prerequisites

```bash
# Apple Silicon check (should print arm64)
uname -m

# Xcode command line tools (git, clang, make)
xcode-select --install

# Homebrew (optional, but handy for serial tools)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
brew install tio           # nicer serial terminal than `screen`
```

> You do **not** need to install CMake, Ninja, Python, dtc or GCC yourself. The NCS toolchain bundle ships pinned versions of all of them, and that is a big part of keeping the build stable.

### 5.3 SEGGER J-Link software

1. Download the **J-Link Software and Documentation Pack** for macOS (universal/arm64 `.pkg`) from segger.com. NCS 3.4 documentation asks for **v9.82**; newer versions usually work.
2. Install the `.pkg`.
3. Verify:

```bash
JLinkExe -CommanderScript /dev/null   # should print the J-Link version and exit
```

### 5.4 nRF Util (`nrfutil`)

1. Download the macOS **nRF Util** binary from Nordic's nRF Util page.
2. Install it on your `PATH`:

```bash
mkdir -p ~/bin
mv ~/Downloads/nrfutil ~/bin/
chmod +x ~/bin/nrfutil
xattr -d com.apple.quarantine ~/bin/nrfutil 2>/dev/null || true   # Gatekeeper
echo 'export PATH="$HOME/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc

nrfutil --version
nrfutil self-upgrade        # keep nrfutil itself current
```

3. Install the commands you need:

```bash
nrfutil install sdk-manager   # installs/pins SDK + toolchain
nrfutil install device        # programming backend used by `west flash`
nrfutil list                  # verify
```

### 5.5 Install NCS + toolchain

```bash
nrfutil sdk-manager search              # list available SDK versions
nrfutil sdk-manager install v3.4.2      # installs SDK + matching toolchain
nrfutil sdk-manager toolchain list      # verify the toolchain is installed
```

On macOS the SDK goes to **`/opt/nordic/ncs/v3.4.2`** and the toolchains to **`/opt/nordic/ncs/toolchains`**. These paths are fixed.

### 5.6 Enter the build environment

```bash
# Opens a sub-shell with the pinned toolchain on PATH (west, cmake, ninja, gcc, python…)
nrfutil sdk-manager toolchain launch --ncs-version v3.4.2 --shell

# Inside that shell: register ZEPHYR_BASE for freestanding apps
source /opt/nordic/ncs/v3.4.2/zephyr/zephyr-env.sh

# Sanity check
west --version
cmake --version
arm-zephyr-eabi-gcc --version
echo $ZEPHYR_BASE
```

> 💡 Optional: put custom variables (for example a default board) into `~/.zephyrrc`. `zephyr-env.sh` loads it automatically:
>
> ```bash
> # ~/.zephyrrc
> export BOARD=nrf52840dk/nrf52840
> ```

### 5.7 Smoke test: build and flash the stock blinky

Connect the DK to **J2**, power switch **ON**. Then:

```bash
cd /opt/nordic/ncs/v3.4.2/zephyr/samples/basic/blinky
west build -b nrf52840dk/nrf52840 -d /tmp/blinky-build -p
west flash -d /tmp/blinky-build
```

LED1 should blink. If it does, your toolchain, J-Link and board all work.

---

## 6. The stable starter project

> 📌 **This repository's setup:** the starter below lives in [`app/`](../app/). Here it is **not** built freestanding against `/opt/nordic/ncs`. The SDK is the git submodule `ncs/nrf` (sdk-nrf v3.4.2), which also serves as the west manifest, and the build uses CMake presets (`app/CMakePresets.json`) instead of the Makefile in §6.10. See [03 – Toolchain setup](03-toolchain-setup.md) for how it works and the exact commands.

This is a **freestanding application**: your repo lives anywhere, and the SDK stays in `/opt/nordic/ncs/v3.4.2`. It covers blinky, button input, logging over the serial console, and optional BLE advertising in a separate config overlay. That gives you a known-good baseline to branch every demo from.

### 6.1 Layout

```text
nrf52840-starter/
├── CMakeLists.txt
├── Kconfig                 # optional app-specific Kconfig symbols
├── prj.conf                # base configuration
├── overlay-ble.conf        # extra config: BLE advertising
├── overlay-rtt.conf        # extra config: log over RTT instead of UART
├── boards/
│   └── nrf52840dk_nrf52840.overlay   # board-specific devicetree tweaks
├── sysbuild.conf           # sysbuild options (e.g. MCUboot off/on)
├── src/
│   ├── main.c
│   └── ble.c               # compiled only when CONFIG_BT=y
├── Makefile                # thin wrapper around west (optional)
└── .gitignore
```

### 6.2 `CMakeLists.txt`

```cmake
cmake_minimum_required(VERSION 3.20.0)

find_package(Zephyr REQUIRED HINTS $ENV{ZEPHYR_BASE})
project(nrf52840_starter LANGUAGES C)

target_sources(app PRIVATE src/main.c)
target_sources_ifdef(CONFIG_BT app PRIVATE src/ble.c)
```

### 6.3 `prj.conf`

```ini
# --- Basics ---
CONFIG_GPIO=y
CONFIG_LOG=y
CONFIG_LOG_DEFAULT_LEVEL=3
CONFIG_SERIAL=y
CONFIG_CONSOLE=y
CONFIG_UART_CONSOLE=y

# --- Robustness / debugging aids ---
CONFIG_ASSERT=y
CONFIG_HW_STACK_PROTECTION=y
CONFIG_THREAD_NAME=y
CONFIG_MAIN_STACK_SIZE=2048
CONFIG_RESET_ON_FATAL_ERROR=n   # keep the fault visible while developing
```

### 6.4 `overlay-ble.conf`

```ini
CONFIG_BT=y
CONFIG_BT_DEVICE_NAME="nRF52840-Starter"
CONFIG_BT_BROADCASTER=y
```

### 6.5 `overlay-rtt.conf`

```ini
# Send logs over SEGGER RTT (via SWD) instead of the UART
CONFIG_UART_CONSOLE=n
CONFIG_USE_SEGGER_RTT=y
CONFIG_RTT_CONSOLE=y
CONFIG_LOG_BACKEND_RTT=y
CONFIG_LOG_BACKEND_UART=n
```

### 6.6 `sysbuild.conf`

```ini
# Keep it simple at first: application only, no bootloader.
# Set to y later when you add DFU / OTA (MCUboot).
SB_CONFIG_BOOTLOADER_MCUBOOT=n
```

### 6.7 `boards/nrf52840dk_nrf52840.overlay`

```dts
/* Example: make sure UART0 runs at 115200 baud (default, shown for reference).
 * Add your own sensors / pin changes here instead of editing the board files.
 */
&uart0 {
    current-speed = <115200>;
};
```

### 6.8 `src/main.c`

```c
#include <zephyr/kernel.h>
#include <zephyr/drivers/gpio.h>
#include <zephyr/logging/log.h>

LOG_MODULE_REGISTER(app, LOG_LEVEL_INF);

#define BLINK_PERIOD_MS 500

static const struct gpio_dt_spec led0 = GPIO_DT_SPEC_GET(DT_ALIAS(led0), gpios);
static const struct gpio_dt_spec led1 = GPIO_DT_SPEC_GET(DT_ALIAS(led1), gpios);
static const struct gpio_dt_spec btn0 = GPIO_DT_SPEC_GET(DT_ALIAS(sw0), gpios);

static struct gpio_callback btn_cb;

#if defined(CONFIG_BT)
int ble_start(void); /* src/ble.c */
#endif

static void button_pressed(const struct device *dev, struct gpio_callback *cb,
                           uint32_t pins)
{
    ARG_UNUSED(dev);
    ARG_UNUSED(cb);
    ARG_UNUSED(pins);

    gpio_pin_toggle_dt(&led1);
    LOG_INF("Button 1 pressed");
}

static int io_init(void)
{
    if (!gpio_is_ready_dt(&led0) || !gpio_is_ready_dt(&led1) ||
        !gpio_is_ready_dt(&btn0)) {
        LOG_ERR("GPIO device not ready");
        return -ENODEV;
    }

    gpio_pin_configure_dt(&led0, GPIO_OUTPUT_INACTIVE);
    gpio_pin_configure_dt(&led1, GPIO_OUTPUT_INACTIVE);
    gpio_pin_configure_dt(&btn0, GPIO_INPUT);
    gpio_pin_interrupt_configure_dt(&btn0, GPIO_INT_EDGE_TO_ACTIVE);

    gpio_init_callback(&btn_cb, button_pressed, BIT(btn0.pin));
    gpio_add_callback(btn0.port, &btn_cb);

    return 0;
}

int main(void)
{
    LOG_INF("nRF52840 starter on %s", CONFIG_BOARD_TARGET);

    if (io_init() != 0) {
        return 0;
    }

#if defined(CONFIG_BT)
    if (ble_start() != 0) {
        LOG_ERR("BLE start failed");
    }
#endif

    while (1) {
        gpio_pin_toggle_dt(&led0);
        k_msleep(BLINK_PERIOD_MS);
    }

    return 0;
}
```

### 6.9 `src/ble.c` (non-connectable beacon, minimal and robust)

```c
#include <zephyr/kernel.h>
#include <zephyr/bluetooth/bluetooth.h>
#include <zephyr/logging/log.h>

LOG_MODULE_REGISTER(ble, LOG_LEVEL_INF);

#define DEVICE_NAME     CONFIG_BT_DEVICE_NAME
#define DEVICE_NAME_LEN (sizeof(DEVICE_NAME) - 1)

static const struct bt_data ad[] = {
    BT_DATA_BYTES(BT_DATA_FLAGS, BT_LE_AD_NO_BREDR),
    BT_DATA(BT_DATA_NAME_COMPLETE, DEVICE_NAME, DEVICE_NAME_LEN),
};

int ble_start(void)
{
    int err = bt_enable(NULL);

    if (err) {
        LOG_ERR("bt_enable failed (%d)", err);
        return err;
    }

    err = bt_le_adv_start(BT_LE_ADV_NCONN, ad, ARRAY_SIZE(ad), NULL, 0);
    if (err) {
        LOG_ERR("Advertising failed (%d)", err);
        return err;
    }

    LOG_INF("Advertising as \"%s\"", DEVICE_NAME);
    return 0;
}
```

### 6.10 `Makefile` (optional convenience wrapper)

```makefile
BOARD     ?= nrf52840dk/nrf52840
BUILD_DIR ?= build
EXTRA     ?=            # e.g. make EXTRA=overlay-ble.conf

ifneq ($(strip $(EXTRA)),)
  EXTRA_ARGS := -- -DEXTRA_CONF_FILE="$(EXTRA)"
endif

.PHONY: build pristine flash erase-flash monitor menuconfig clean

build:
	west build -b $(BOARD) -d $(BUILD_DIR) . $(EXTRA_ARGS)

pristine:
	west build -b $(BOARD) -d $(BUILD_DIR) -p always . $(EXTRA_ARGS)

flash:
	west flash -d $(BUILD_DIR)

erase-flash:
	west flash -d $(BUILD_DIR) --erase

monitor:
	tio --baudrate 115200 $$(ls /dev/tty.usbmodem* | head -n1)

menuconfig:
	west build -d $(BUILD_DIR) -t menuconfig

clean:
	rm -rf $(BUILD_DIR)
```

### 6.11 `.gitignore`

```gitignore
build*/
.DS_Store
```

---

## 7. Build, flash, monitor, debug

All commands are run **inside the toolchain shell** (section 5.6), from the project root.

### 7.1 Build pipeline

```mermaid
---
title: "act [activity] Build [Inputs to a flashed board]"
---
flowchart LR
    I((" ")):::initial --> SYS
    subgraph Inputs["«partition» Inputs"]
        PRJ["prj.conf<br/>+ overlay-*.conf"]
        DTS["board DTS<br/>+ app .overlay"]
        SRC["src/*.c<br/>CMakeLists.txt"]
        SB["sysbuild.conf"]
    end
    SB --> SYS("Sysbuild<br/>multi-image orchestration")
    SYS --> CM("CMake configure")
    PRJ --> KC("Kconfig")
    KC --> KCO[".config<br/>autoconf.h"]
    DTS --> DT("Devicetree")
    DT --> DTO["zephyr.dts<br/>devicetree_generated.h"]
    KCO --> CM
    DTO --> CM
    SRC --> CM
    CM --> NJ("Compile and link<br/>Ninja + arm-zephyr-eabi-gcc")
    NJ --> OUT["zephyr.elf / zephyr.hex<br/>merged.hex with MCUboot"]
    OUT --> FL("west flash<br/>nrfutil device / J-Link")
    FL --> F(((" "))):::final
    classDef initial fill:#000,stroke:#000
    classDef final fill:#000,stroke:#000
```

### 7.2 Commands

```bash
# First (pristine) build
west build -b nrf52840dk/nrf52840 -p always .

# Incremental rebuild (board is remembered in the build dir)
west build

# Build with BLE enabled
west build -b nrf52840dk/nrf52840 -p always . -- -DEXTRA_CONF_FILE=overlay-ble.conf

# Several overlays (semicolon-separated, quoted)
west build -b nrf52840dk/nrf52840 -p always . -- -DEXTRA_CONF_FILE="overlay-ble.conf;overlay-rtt.conf"

# Flash (default runner on NCS: nrfutil; falls back to J-Link if configured)
west flash
west flash --erase           # full chip erase before programming
west flash -r jlink          # force the J-Link runner

# Recover a protected chip (APPROTECT) – erases everything
nrfutil device recover

# Inspect configuration
west build -t menuconfig     # terminal UI
west build -t guiconfig      # Tk GUI
west build -t rom_report     # flash usage per symbol
west build -t ram_report     # RAM usage per symbol
```

**Build outputs** (with sysbuild, which is the default):

| File | Meaning |
|---|---|
| `build/merged.hex` | Everything that gets flashed (app + bootloader if enabled) |
| `build/<app-dir-name>/zephyr/zephyr.elf` | ELF with symbols, used for debugging |
| `build/<app-dir-name>/zephyr/.config` | **Final** Kconfig values. Always check this when an option "doesn't work". |
| `build/<app-dir-name>/zephyr/zephyr.dts` | Final merged devicetree |

### 7.3 Serial console on macOS

The J-Link OB exposes a virtual COM port:

```bash
ls /dev/tty.usbmodem*                       # usually one or two entries
tio -b 115200 /dev/tty.usbmodem0010500XXXX1 # Ctrl-t q to quit
# or
screen /dev/tty.usbmodem0010500XXXX1 115200 # Ctrl-a k to quit
```

Expected output:

```text
*** Booting nRF Connect SDK v3.4.2 ***
*** Using Zephyr OS v4.4.x ***
[00:00:00.000,000] <inf> app: nRF52840 starter on nrf52840dk/nrf52840
```

### 7.4 Debugging from the command line

```bash
west debug          # builds if needed, starts JLinkGDBServer + GDB, halts at reset
west attach         # attach to the running target without reflashing
west debugserver    # only start the GDB server (connect from another tool)
```

Useful extras:

- **RTT logs** (with `overlay-rtt.conf`): `JLinkRTTViewer`, or `JLinkRTTLogger`, or `nrfutil device` RTT support.
- **Fault analysis:** keep `CONFIG_RESET_ON_FATAL_ERROR=n`, read the fault dump on the console, then look up the faulting PC:
  `arm-zephyr-eabi-addr2line -e build/nrf52840-starter/zephyr/zephyr.elf 0x<PC>`
- **Thread analysis:** `CONFIG_THREAD_ANALYZER=y` plus `CONFIG_THREAD_ANALYZER_AUTO=y` prints stack usage per thread.
- **Shell:** `CONFIG_SHELL=y` gives an interactive console (`kernel threads`, `device list`, …).

### 7.5 Edit → build → flash loop

```mermaid
---
title: "sd [interaction] BuildFlashDebug [Developer loop]"
---
sequenceDiagram
    actor Dev as Developer
    participant W as west : MetaTool
    participant B as build : CMakeNinja
    participant J as prog : JLink
    participant DK as dk : NRF52840_DK
    participant T as term : tio

    Dev->>W: west build
    W->>B: configure (Kconfig, DTS) + compile
    B-->>W: zephyr.hex (merged.hex with MCUboot) / zephyr.elf
    Dev->>W: west flash
    W->>J: program the hex
    J->>DK: SWD write + reset
    DK-->>T: boot banner + logs (UART 115200)
    T-->>Dev: output
    opt when needed
        Dev->>W: west debug
        W->>J: GDB server
        J->>DK: halt / step / inspect
        DK-->>J: registers / memory
    end
```

---

## 8. Making it reproducible (west manifest / CI)

> 📌 **This repository's setup:** instead of its own `west.yml` (below), this repo pins the SDK with a **git submodule** `ncs/nrf` and uses it directly as the west manifest (`west init -l ncs/nrf`). The workspace top dir is `ncs/`, and everything west fetches there is git-ignored. That leaves a single pin with nothing to drift. See [03 §1](03-toolchain-setup.md#1-how-this-repository-uses-the-sdk-submodule--west).

The freestanding setup depends on whatever is installed in `/opt/nordic/ncs`. For a **team or CI**, use a *workspace application*: your repo contains a `west.yml` that pins the exact NCS revision, and `west update` fetches it.

### 8.1 `west.yml` in your repository

```yaml
manifest:
  version: "1.2"
  self:
    path: nrf52840-starter
  remotes:
    - name: ncs
      url-base: https://github.com/nrfconnect
  projects:
    - name: nrf
      remote: ncs
      repo-path: sdk-nrf
      revision: v3.4.2          # ← the single place to change the SDK version
      import: true
```

### 8.2 Setting up the workspace

```bash
# Still use the pinned toolchain from sdk-manager
nrfutil sdk-manager toolchain launch --ncs-version v3.4.2 --shell

mkdir -p ~/work/starter-ws && cd ~/work/starter-ws
git clone <your-repo-url> nrf52840-starter
west init -l nrf52840-starter      # -l = use the local manifest
west update                        # fetches sdk-nrf v3.4.2 + zephyr + modules
west zephyr-export

cd nrf52840-starter
west build -b nrf52840dk/nrf52840 -p always .
```

```mermaid
---
title: "pkg [model] StarterWorkspace [west workspace]"
---
flowchart TB
    subgraph WS["«package» ~/work/starter-ws (west workspace)"]
        APPREPO["«package» nrf52840-starter/<br/>your repo, contains west.yml"]
        NRF["«package» nrf/<br/>sdk-nrf @ v3.4.2"]
        ZEP["«package» zephyr/<br/>sdk-zephyr, pinned by nrf/west.yml"]
        MOD["«package» modules/<br/>hal_nordic, mbedtls, openthread, mcuboot, …"]
    end
    APPREPO -.->|"«import» west.yml"| NRF
    NRF -.->|"«import» west.yml"| ZEP
    NRF -.->|"«import» west.yml"| MOD
```

### 8.3 Stability rules of thumb

1. **Pin everything:** the SDK tag in `west.yml` and the toolchain via `sdk-manager`. Never track `main`.
2. **Update only within the LTS line** (v3.4.x). Read the NCS release notes and migration notes first.
3. **Commit `prj.conf` and overlays.** Do not commit the build directory.
4. Use **pristine builds** (`-p always`) in CI and after changing the board, overlays or SDK.
5. Add a CI step that builds every configuration you support (plain, `overlay-ble.conf`, `overlay-rtt.conf`).
6. Treat `build/<app>/zephyr/.config` as the truth when debugging configuration.

---

## 9. Testing with a phone (BLE)

1. Build and flash with `overlay-ble.conf`.
2. Install **nRF Connect for Mobile** (iOS/Android).
3. Scan. You should see **"nRF52840-Starter"** advertising.
4. Next step: switch to connectable advertising and add a GATT service. Look at the NCS samples `peripheral_lbs` (LED Button Service) and `peripheral_uart` (Nordic UART Service).

---

## 10. Troubleshooting on macOS

| Symptom | Likely cause | Fix |
|---|---|---|
| `nrfutil` "cannot be opened because the developer cannot be verified" | Gatekeeper quarantine | `xattr -d com.apple.quarantine ~/bin/nrfutil` |
| `west: command not found` | Not in the toolchain shell | `nrfutil sdk-manager toolchain launch --ncs-version v3.4.2 --shell` |
| `Could not find a package configuration file provided by "Zephyr"` | `ZEPHYR_BASE` not set | `source /opt/nordic/ncs/v3.4.2/zephyr/zephyr-env.sh` |
| `west flash` cannot find the board | Wrong USB port, cable is power-only, or board off | Use **J2**, a data cable and power ON. Check `nrfutil device list`. |
| Flash fails with an "access port protection" message | APPROTECT enabled | `nrfutil device recover` (erases the chip) |
| No serial output | Wrong tty, wrong baud rate, or logs routed to RTT | `ls /dev/tty.usbmodem*`, 115200 8N1. Check that `CONFIG_UART_CONSOLE=y`. |
| Kconfig option "ignored" | Unmet dependency, so the symbol was silently dropped | Search `build/<app>/zephyr/.config` and use `menuconfig` to see the dependencies |
| `undefined reference to __device_dts_ord_NN` | Devicetree node is disabled or its driver is not enabled | Set `status = "okay"` in the overlay and enable the driver Kconfig option |
| Build used stale settings after changing overlays | Incremental build cache | `west build -p always …` |
| Toolchain errors after macOS upgrade | Xcode CLT reset | `xcode-select --install` again |

---

## 11. What to build next

Every demo below can be a new folder copied from the starter, with the same `west.yml` pin. Diagram:

```mermaid
---
title: "pkg [model] Demos [nRF52840 DK demo ideas]"
---
flowchart LR
    subgraph D["«package» nRF52840 DK demos"]
        subgraph BLE["«package» BLE"]
            B1["Beacon (done in starter)"]
            B2["LED Button Service"]
            B3["Nordic UART Service"]
            B4["HID keyboard / mouse"]
            B5["Long Range (Coded PHY)"]
        end
        subgraph MESH["«package» Mesh and smart home"]
            M1["Bluetooth Mesh light + switch"]
            M2["Thread CLI network"]
            M3["Matter light bulb over Thread"]
            M4["Zigbee light + switch"]
        end
        subgraph USB["«package» USB"]
            U1["CDC-ACM serial"]
            U2["HID device"]
            U3["Mass storage on QSPI flash"]
        end
        subgraph SIO["«package» Sensors and IO"]
            S1["I2C/SPI sensor to BLE"]
            S2["SAADC battery measurement"]
            S3["PDM microphone"]
        end
        subgraph ROB["«package» Robustness"]
            R1["MCUboot + DFU over BLE (SMP)"]
            R2["Settings / NVS persistence"]
            R3["Low-power + PPK2 profiling"]
        end
        subgraph TOOLS["«package» Tools"]
            T1["nRF Sniffer for BLE"]
            T2["802.15.4 sniffer"]
            T3["Thread RCP for a border router"]
        end
    end
```

Suggested order: **starter → LED Button Service → settings/NVS → MCUboot + DFU → Thread/Matter**.

---

## 12. Cheat sheet

```bash
# Enter environment
nrfutil sdk-manager toolchain launch --ncs-version v3.4.2 --shell
source /opt/nordic/ncs/v3.4.2/zephyr/zephyr-env.sh

# Build / flash / monitor
west build -b nrf52840dk/nrf52840 -p always .
west flash
tio -b 115200 /dev/tty.usbmodem*

# Variants
west build -b nrf52840dk/nrf52840 -p always . -- -DEXTRA_CONF_FILE=overlay-ble.conf

# Inspect
west build -t menuconfig
west build -t rom_report
west build -t ram_report

# Debug
west debug
nrfutil device list
nrfutil device recover
```

---

## 13. References

- nRF52840 DK product page & development tools – https://www.nordicsemi.com/Products/Development-hardware/nRF52840-DK
- nRF52840 DK product brief (PDF) – https://cd0.nordicsemi.com/-/media/Software-and-other-downloads/Product-Briefs/nRF52840-DK-product-brief.pdf
- nRF52840 DK Getting Started – https://www.nordicsemi.com/Products/Development-hardware/nRF52840-DK/GetStarted
- NCS v3.4.0 release notes (Zephyr 4.4 base, LTS, last nRF52 branch) – https://nrfconnectdocs.nordicsemi.com/ncs/latest/nrf/releases_and_maturity/releases/release-notes-3.4.0.html
- NCS v3.4.2 release notes – https://nrfconnectdocs.nordicsemi.com/ncs/latest/nrf/releases_and_maturity/releases/release-notes-3.4.2.html
- NCS long-term support releases – https://nrfconnectdocs.nordicsemi.com/ncs/latest/nrf/releases_and_maturity/ncs_release_model/lts_releases.html
- Installing the nRF Connect SDK (nRF Util / sdk-manager) – https://nrfconnectdocs.nordicsemi.com/ncs/latest/nrf/installation/install_ncs.html
- Zephyr board page: nRF52840 DK – https://nrfconnectdocs.nordicsemi.com/ncs/latest/zephyr/boards/nordic/nrf52840dk/doc/index.html
- Zephyr releases – https://docs.zephyrproject.org/latest/releases
- nRF Connect SDK Fundamentals (free course) – https://academy.nordicsemi.com
