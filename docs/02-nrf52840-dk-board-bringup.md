# 02 – nRF52840 DK: Complete Board Bring-up Guide

> **Scope:** a step-by-step, repeatable process that takes an nRF52840 DK (PCA10056) from *"just unboxed"* to *"verified, characterized and ready for development"*. Every subsystem is checked: power, debug link, clocks, GPIO, UART, QSPI flash, ADC, temperature sensor, NFC, USB, radio and low-power current. Results go into a sign-off report.
>
> The same flow, test firmware and report template are meant to be **reused for your own nRF52840-based PCBs** (see [Appendix A](#appendix-a--from-the-dk-to-a-custom-nrf52840-board)).
>
> **Baseline:** nRF Connect SDK **v3.4.x LTS** (Zephyr 4.4), board target `nrf52840dk/nrf52840`, macOS command line, as set up in doc 00.
>
> **Status of information:** November 2026.
>
> **Related docs:** [00 – nRF52840 DK Getting Started (macOS)](00-nrf52840-dk-getting-started-macos.md) · [01 – Zephyr OS Getting Started](01-zephyr-os-getting-started.md)

---

## Table of contents

1. [What "bring-up" means here](#1-what-bring-up-means-here)
2. [Bring-up flow overview](#2-bring-up-flow-overview)
3. [Equipment and prerequisites](#3-equipment-and-prerequisites)
4. [Phase 0 – Inspection and default configuration](#4-phase-0--inspection-and-default-configuration)
5. [Phase 1 – First power-up](#5-phase-1--first-power-up)
6. [Phase 2 – Debug link and chip identification](#6-phase-2--debug-link-and-chip-identification)
7. [Phase 3 – First firmware: clocks, reset, console](#7-phase-3--first-firmware-clocks-reset-console)
8. [Phase 4 – The bring-up test firmware](#8-phase-4--the-bring-up-test-firmware)
9. [Phase 5 – Peripheral verification](#9-phase-5--peripheral-verification)
10. [Phase 6 – Radio verification](#10-phase-6--radio-verification)
11. [Phase 7 – Power and current consumption](#11-phase-7--power-and-current-consumption)
12. [Phase 8 – Automation](#12-phase-8--automation)
13. [Phase 9 – Bring-up report and sign-off](#13-phase-9--bring-up-report-and-sign-off)
14. [Troubleshooting](#14-troubleshooting)
15. [Appendix A – From the DK to a custom nRF52840 board](#appendix-a--from-the-dk-to-a-custom-nrf52840-board)
16. [Appendix B – Register and address quick reference](#appendix-b--register-and-address-quick-reference)
17. [References](#references)

---

## 1. What "bring-up" means here

Bring-up is complete when you can **prove**, with recorded evidence, that:

1. The board powers up correctly and the supply rails are within spec.
2. The debugger can connect, identify the chip and erase/program it reliably.
3. The CPU boots our firmware with the correct clock sources and reset behavior.
4. Every on-board peripheral we rely on works: LEDs, buttons, UART/VCOM, QSPI flash, ADC, temperature sensor, NFC, native USB, GPIO headers.
5. The radio transmits and receives at the expected levels.
6. Low-power modes reach the expected current.
7. The process is **repeatable**: the same script and firmware produce the same report on the next board.

On a DK most of this "just works", which is exactly why it is the right place to **build and debug the bring-up process itself** before the first custom PCB arrives.

---

## 2. Bring-up flow overview

```mermaid
---
title: "act [activity] BringUp [Phases 0 to 9]"
---
flowchart TD
    I((" ")):::initial --> P0("Phase 0<br/>Inspection and switch defaults")
    P0 --> P1("Phase 1<br/>First power-up<br/>rails, LEDs, factory FW")
    P1 -->|"[pass]"| P2("Phase 2<br/>Debug link<br/>nrfutil, J-Link, FICR/UICR")
    P2 -->|"[pass]"| P3("Phase 3<br/>First firmware<br/>hello_world, clocks, reset")
    P3 -->|"[pass]"| P4("Phase 4<br/>Bring-up test firmware<br/>shell + self-tests")
    P4 --> P5("Phase 5<br/>Peripheral verification<br/>GPIO, QSPI, ADC, TEMP, NFC, USB")
    P5 -->|"[pass]"| P6("Phase 6<br/>Radio verification<br/>BLE RSSI, radio_test")
    P6 -->|"[pass]"| P7("Phase 7<br/>Power profiling<br/>System ON idle, System OFF")
    P7 -->|"[pass]"| P8("Phase 8<br/>Automation script")
    P8 --> P9("Phase 9<br/>Report and sign-off")
    P9 --> F(((" "))):::final

    P1 -.->|"[fail]"| T("Troubleshoot<br/>section 14")
    P2 -.->|"[fail]"| T
    P3 -.->|"[fail]"| T
    P5 -.->|"[fail]"| T
    P6 -.->|"[fail]"| T
    P7 -.->|"[fail]"| T
    T -.->|"[fixed]"| P1
    classDef initial fill:#000,stroke:#000
    classDef final fill:#000,stroke:#000
```

Rule: **don't skip ahead.** Every phase relies on the ones before it. A radio problem on a board with a bad 32 MHz crystal is a clock problem, not a radio problem.

---

## 3. Equipment and prerequisites

### 3.1 Required

| Item | Purpose |
|---|---|
| nRF52840 DK (PCA10056) + NFC antenna | Device under test (DUT) |
| USB-C ↔ micro-USB **data** cable | Power, debug, VCOM |
| Mac with the doc-00 setup (NCS v3.4.x, `nrfutil`, J-Link) | Build, flash, test host |
| Smartphone with **nRF Connect for Mobile** | BLE and NFC checks |
| Digital multimeter | Supply rail checks |

### 3.2 Recommended

| Item | Purpose |
|---|---|
| **Second nRF52840 DK** (or any Nordic DK) | Radio TX/RX and packet-error-rate tests |
| **Power Profiler Kit II (PPK2)** | Current consumption from µA to mA |
| Logic analyzer (e.g. Saleae) | UART/SPI/I²C/GPIO timing |
| Jumper wires (female-female) | GPIO loopback on the Arduino headers |
| Any I²C sensor breakout (e.g. BME280) | I²C bus check |
| CR2032 coin cell | Battery operation check |
| Spectrum analyzer + SMA/SWF cable (optional) | Conducted RF measurements |

### 3.3 Bench setup

```mermaid
---
title: "ibd [block] BringUpBench [Test setup]"
---
flowchart LR
    MAC["mac : MacHost<br/>west / nrfutil / tio / python"]
    subgraph DUT["dut : NRF52840_DK"]
        J2["j2 : DebuggerUsb"]
        J3["j3 : NrfUsb"]
        HDR["hdr : ArduinoHeaders"]
        CUR["cur : CurrentHeader"]
        NFCA["nfcAnt : NfcAntenna"]
    end
    REF["ref : NRF52840_DK<br/>radio_test peer"]
    PPK["ppk : PPK2"]
    PHONE["phone : Phone<br/>nRF Connect"]
    LA["la : LogicAnalyzer"]
    SENS["sensor : I2cSensor"]

    MAC ---|"usb : SWD + VCOM"| J2
    MAC ---|"usb : CDC-ACM test"| J3
    MAC ---|"usb : USB"| REF
    MAC ---|"usb : USB"| PPK
    PPK -->|"«flow» supply : source / ammeter"| CUR
    HDR ---|"probe : GPIO"| LA
    HDR ---|"i2c : I2C"| SENS
    PHONE -. "rf : BLE" .- DUT
    PHONE -. "nfc : NFC" .- NFCA
    REF -. "rf : 2.4 GHz" .- DUT
```

### 3.4 Software

Done in doc 00:

```bash
nrfutil sdk-manager toolchain launch --ncs-version v3.4.2 --shell
source /opt/nordic/ncs/v3.4.2/zephyr/zephyr-env.sh
export NCS=/opt/nordic/ncs/v3.4.2     # used throughout this document
```

---

## 4. Phase 0 – Inspection and default configuration

### 4.1 Visual inspection

- [ ] No visible damage: cracked components, bent headers, scratched traces near the antenna.
- [ ] Note the **board revision** printed on the sticker (e.g. `PCA10056 3.0.x`) and the **serial number**. The serial number is also the J-Link serial reported by `nrfutil device list`.
- [ ] Note the **nRF52840 marking** (top of the chip): the build code tells you the silicon revision, which matters for errata and debug-protection behavior.
- [ ] Attach the **NFC antenna** to the NFC connector.
- [ ] Use ESD precautions (wrist strap or at least touch ground first).

### 4.2 Switch and jumper defaults

| Control | Default for bring-up | Why |
|---|---|---|
| Power switch (SW8) | **OFF** while connecting, then ON | Clean power-up |
| nRF power source switch | **VDD** | Board powered through the on-board regulator |
| SW6 "nRF ONLY / DEFAULT" | **DEFAULT** | Interface MCU active (needed for debug and VCOM) |
| Current-measurement solder bridge | **Uncut** (until Phase 7) | Normal operation |
| Coin cell | **Removed** | Avoid unexpected supply paths |

> Record every deviation from the defaults in the report. "It worked yesterday" is often a switch.

---

## 5. Phase 1 – First power-up

### 5.1 Procedure

1. Connect the USB cable to **J2** (the debugger USB), switch **ON**.
2. Observe:
   - The interface MCU status LED (near J2) lights up or blinks during USB enumeration.
   - The **factory firmware** runs. Typically LED activity, plus an NFC tag: hold a phone over the NFC antenna and it should open the *Getting started with the nRF52840 DK* page.
3. On the Mac, check USB enumeration:

```bash
system_profiler SPUSBDataType | grep -A6 -i "J-Link"
ls /dev/tty.usbmodem*          # VCOM port(s) of the interface MCU
ls /Volumes | grep -i JLINK    # MSD drive (drag-and-drop programming), if enabled
```

### 5.2 Rail check with a multimeter

Measure against GND (use the test points or header pins, and check the schematic of *your* board revision):

| Rail | Expected | Pass criteria |
|---|---|---|
| USB VBUS (J2) | ~5.0 V | 4.75 – 5.25 V |
| nRF VDD | ~3.0 V on a stock DK (check the schematic) | Within ±5 % of the nominal value |
| Arduino 5 V / 3.3 V pins | Per schematic | Present, stable |

> 💡 Why bother on a DK? Because you'll do exactly the same on a custom board. The DK gives you **reference values** to compare against.

### 5.3 (Optional) Back up the factory firmware

Before the first erase, save the factory image. It is useful for comparisons and to restore the "out of the box" demo:

```bash
JLinkExe -device nRF52840_xxAA -if SWD -speed 4000 -autoconnect 1
J-Link> savebin factory_flash.bin 0x0 0x100000      # 1 MB internal flash
J-Link> savebin factory_uicr.bin 0x10001000 0x1000  # UICR page
J-Link> exit
```

If the factory image is read-protected (APPROTECT), the read returns garbage or fails. That is fine; just record it.

---

## 6. Phase 2 – Debug link and chip identification

### 6.1 Discover the probe and the chip

```bash
nrfutil device list
nrfutil device device-info                  # add --serial-number <SN> if several boards are attached
```

Expected: one J-Link entry with the DK's serial number, traits such as `jlink`, `seggerUsb`, `serialPorts`, and device family **NRF52**, device name **nRF52840**.

### 6.2 Read the chip identity (FICR) with J-Link Commander

```bash
JLinkExe -device nRF52840_xxAA -if SWD -speed 4000 -autoconnect 1
```

```text
J-Link> mem32 0x10000100 1   # FICR.INFO.PART     → 0x00052840
J-Link> mem32 0x10000104 1   # FICR.INFO.VARIANT  → ASCII code, e.g. "AAD0"/"AAF0" (build code)
J-Link> mem32 0x10000108 1   # FICR.INFO.PACKAGE  → 0x2004 = QI (aQFN73)
J-Link> mem32 0x1000010C 1   # FICR.INFO.RAM      → 0x100 = 256 KB
J-Link> mem32 0x10000110 1   # FICR.INFO.FLASH    → 0x400 = 1024 KB
J-Link> mem32 0x10000060 2   # FICR.DEVICEID[0..1] → unique 64-bit ID (record it)
J-Link> mem32 0x100000A4 2   # FICR.DEVICEADDR[0..1] → factory BLE address
```

### 6.3 Check the UICR (user configuration)

```text
J-Link> mem32 0x10001200 2   # PSELRESET[0..1] → 0x00000012 = P0.18 as pin reset (after Zephyr has run)
J-Link> mem32 0x10001208 1   # APPROTECT        → 0xFFFFFFFF/0x5A = open, 0x00 = protected (revision-dependent)
J-Link> mem32 0x1000120C 1   # NFCPINS          → bit0 = 1 → P0.09/P0.10 used for NFC
J-Link> mem32 0x10001304 1   # REGOUT0          → VDD output voltage when powered from VDDH (0xFFFFFFFF = default 1.8 V)
J-Link> exit
```

> ⚠️ **UICR is only rewritten by a full erase.** Many "mystery" issues on reused boards come from stale UICR values: reset pin, NFC pins as GPIO, REGOUT0, APPROTECT. When in doubt, recover the chip (next step).

### 6.4 Erase / recover and the first programming cycle

```bash
nrfutil device recover          # full erase incl. UICR, removes access-port protection
nrfutil device reset
```

After `recover`, the factory firmware is gone and the chip is blank. Phase 2 passes when **recover → program → reset** works three times in a row without errors:

```bash
cd $NCS/zephyr/samples/hello_world
for i in 1 2 3; do
  west build -b nrf52840dk/nrf52840 -d /tmp/hello -p always -- -DCONFIG_BOOT_BANNER=y >/dev/null && \
  west flash -d /tmp/hello --erase && echo "cycle $i OK"
done
```

### 6.5 (Optional) Update the interface MCU (J-Link OB) firmware

J-Link Commander usually offers this automatically when it connects. With nRF Util:

```bash
nrfutil device x-update-debug-probe-firmware --help
```

---

## 7. Phase 3 – First firmware: clocks, reset, console

### 7.1 hello_world on the VCOM

```bash
tio -b 115200 /dev/tty.usbmodem*1     # open the console first (pick the right port)
# in another terminal:
west flash -d /tmp/hello
```

Expected output:

```text
*** Booting nRF Connect SDK v3.4.2 ***
*** Using Zephyr OS v4.4.x ***
Hello World! nrf52840dk/nrf52840
```

✅ This proves: CPU runs, flash is OK, the UART TX path to the interface MCU works and the VCOM is OK.

### 7.2 Clock sources

| Clock | DK hardware | Zephyr default on this board | Check |
|---|---|---|---|
| HFCLK 64 MHz (from 32 MHz HFXO) | 32 MHz crystal | HFXO started on demand (always for radio) | Radio works (Phase 6), UART baud correct |
| LFCLK 32.768 kHz | 32.768 kHz crystal (P0.00/P0.01) | **LFXO** (`CONFIG_CLOCK_CONTROL_NRF_K32SRC_XTAL`) | Timing accuracy test below |

**LFCLK timing test:** the bring-up firmware's `bringup uptime` command (section 8) prints `k_uptime_get()` every 10 s. Compare 10 minutes of board time against the Mac clock. With a crystal, drift should be well below 0.01 % (< 60 ms per 10 min). A much larger drift points to a missing or broken LFXO. In that case the firmware may have silently fallen back to, or be configured for, the RC oscillator.

### 7.3 Reset sources

Use the bring-up firmware's `hwinfo reset_cause` command (section 8) after each action:

| Action | Expected reset cause |
|---|---|
| Power cycle (SW8) | `POR` / power-on |
| Press **RESET** button | `PIN` |
| `west flash` / `nrfutil device reset` | `DEBUG` or `SOFTWARE` (depends on reset kind) |
| `kernel reboot cold` in the shell | `SOFTWARE` |
| Watchdog test (optional) | `WATCHDOG` |

Clear the cause after reading it (`hwinfo reset_cause clear`) so the next test starts clean.

---

## 8. Phase 4 – The bring-up test firmware

A dedicated **bring-up application** gives you an interactive shell with generic Zephyr shells (GPIO, flash, I²C, sensor, hwinfo, device) plus **self-tests with PASS/FAIL output**. Phase 8 uses that output for automation.

### 8.1 Architecture

```mermaid
---
title: "pkg [model] BringupFirmware [Shell commands and drivers]"
---
flowchart TB
    subgraph FW["«package» bringup firmware (Zephyr / NCS 3.4)"]
        SHELL["Zephyr shell<br/>UART VCOM"]
        subgraph CUSTOM["«package» Custom bringup commands"]
            C1["leds"]
            C2["buttons"]
            C3["qspi"]
            C4["vdd"]
            C5["temp"]
            C6["info"]
            C7["uptime"]
            C8["auto: runs all non-interactive tests"]
        end
        subgraph GENERIC["«package» Generic Zephyr shells"]
            G1["gpio"]
            G2["flash"]
            G3["i2c"]
            G4["sensor"]
            G5["hwinfo"]
            G6["device / kernel"]
        end
        DRV["«package» Drivers<br/>GPIO, QSPI NOR, SAADC,<br/>TEMP, I2C (TWIM), HWINFO"]
    end
    HOST["«block» Mac: tio or bringup.py"]
    HOST -.->|"«use» 115200 8N1"| SHELL
    SHELL -.->|"«use»"| CUSTOM
    SHELL -.->|"«use»"| GENERIC
    CUSTOM -.->|"«use»"| DRV
    GENERIC -.->|"«use»"| DRV
```

### 8.2 Project layout

```text
nrf52840-bringup/
├── CMakeLists.txt
├── prj.conf
├── boards/
│   └── nrf52840dk_nrf52840.overlay
├── scripts/
│   └── bringup.py            # Phase 8 automation
└── src/
    └── main.c
```

### 8.3 `CMakeLists.txt`

```cmake
cmake_minimum_required(VERSION 3.20.0)
find_package(Zephyr REQUIRED HINTS $ENV{ZEPHYR_BASE})
project(nrf52840_bringup LANGUAGES C)

target_sources(app PRIVATE src/main.c)
```

### 8.4 `prj.conf`

```ini
# --- Console & shell ---
CONFIG_SERIAL=y
CONFIG_CONSOLE=y
CONFIG_UART_CONSOLE=y
CONFIG_SHELL=y
CONFIG_SHELL_BACKEND_SERIAL=y
CONFIG_SHELL_STACK_SIZE=4096
CONFIG_KERNEL_SHELL=y
CONFIG_DEVICE_SHELL=y
CONFIG_REBOOT=y

# --- Logging (kept quiet so test output is easy to parse) ---
CONFIG_LOG=y
CONFIG_LOG_DEFAULT_LEVEL=2

# --- GPIO ---
CONFIG_GPIO=y
CONFIG_GPIO_SHELL=y

# --- QSPI NOR flash (MX25R6435F) ---
CONFIG_FLASH=y
CONFIG_FLASH_JESD216_API=y
CONFIG_FLASH_SHELL=y

# --- ADC (VDD measurement) ---
CONFIG_ADC=y

# --- Die temperature sensor ---
CONFIG_SENSOR=y
CONFIG_SENSOR_SHELL=y

# --- I2C (Arduino header) ---
CONFIG_I2C=y
CONFIG_I2C_SHELL=y

# --- Unique ID & reset cause ---
CONFIG_HWINFO=y
CONFIG_HWINFO_SHELL=y

# --- Robustness ---
CONFIG_ASSERT=y
CONFIG_HW_STACK_PROTECTION=y
CONFIG_MAIN_STACK_SIZE=2048
```

### 8.5 `boards/nrf52840dk_nrf52840.overlay`

```dts
/*
 * VDD measurement through the SAADC internal VDD input.
 * NOTE: the SAADC devicetree constants changed over Zephyr versions. If this
 * include or NRF_SAADC_VDD does not resolve, copy the include/channel syntax from
 *   $NCS/zephyr/samples/drivers/adc/adc_dt/boards/nrf52840dk_nrf52840.overlay
 */
#include <zephyr/dt-bindings/adc/nrf-saadc.h>

/ {
    zephyr,user {
        io-channels = <&adc 7>;
    };
};

&adc {
    #address-cells = <1>;
    #size-cells = <0>;
    status = "okay";

    channel@7 {
        reg = <7>;
        zephyr,gain = "ADC_GAIN_1_6";
        zephyr,reference = "ADC_REF_INTERNAL";      /* 0.6 V → full scale 3.6 V */
        zephyr,acquisition-time = <ADC_ACQ_TIME_DEFAULT>;
        zephyr,input-positive = <NRF_SAADC_VDD>;
        zephyr,resolution = <12>;
        zephyr,oversampling = <4>;
    };
};

/* The QSPI flash (mx25r64), i2c0 and the TEMP peripheral are already enabled
 * in the board devicetree. Add sensors on the Arduino I2C bus here, e.g.:
 *
 * &arduino_i2c {
 *     bme280@76 { compatible = "bosch,bme280"; reg = <0x76>; };
 * };
 */
```

### 8.6 `src/main.c`

```c
/*
 * nRF52840 DK bring-up firmware
 * Shell commands: bringup {info|leds|buttons|qspi|vdd|temp|uptime|auto}
 * Every test prints a line "TEST <name>: PASS|FAIL [details]" for automation.
 */
#include <zephyr/kernel.h>
#include <zephyr/shell/shell.h>
#include <zephyr/drivers/gpio.h>
#include <zephyr/drivers/flash.h>
#include <zephyr/drivers/adc.h>
#include <zephyr/drivers/sensor.h>
#include <zephyr/drivers/hwinfo.h>
#include <stdlib.h>
#include <string.h>

/* ---------- Devicetree handles ---------- */
static const struct gpio_dt_spec leds[] = {
    GPIO_DT_SPEC_GET(DT_ALIAS(led0), gpios),
    GPIO_DT_SPEC_GET(DT_ALIAS(led1), gpios),
    GPIO_DT_SPEC_GET(DT_ALIAS(led2), gpios),
    GPIO_DT_SPEC_GET(DT_ALIAS(led3), gpios),
};

static const struct gpio_dt_spec buttons[] = {
    GPIO_DT_SPEC_GET(DT_ALIAS(sw0), gpios),
    GPIO_DT_SPEC_GET(DT_ALIAS(sw1), gpios),
    GPIO_DT_SPEC_GET(DT_ALIAS(sw2), gpios),
    GPIO_DT_SPEC_GET(DT_ALIAS(sw3), gpios),
};

static const struct device *const qspi_flash = DEVICE_DT_GET(DT_NODELABEL(mx25r64));
static const struct device *const die_temp   = DEVICE_DT_GET_ONE(nordic_nrf_temp);
static const struct adc_dt_spec vdd_adc      = ADC_DT_SPEC_GET_BY_IDX(DT_PATH(zephyr_user), 0);

/* ---------- Test limits (adjust for your board) ---------- */
#define VDD_MIN_MV          2850
#define VDD_MAX_MV          3150
#define TEMP_MIN_C          10
#define TEMP_MAX_C          50
#define QSPI_TEST_OFFSET    0x7FF000    /* last 4 KB sector of 8 MB */
#define QSPI_SECTOR_SIZE    4096
#define BUTTON_TIMEOUT_MS   10000

static const uint8_t mx25r6435f_jedec[3] = { 0xC2, 0x28, 0x17 };

#define RESULT(sh, ok, name, fmt, ...) \
    shell_print(sh, "TEST %s: %s " fmt, name, (ok) ? "PASS" : "FAIL", ##__VA_ARGS__)

/* ---------- Tests ---------- */
static int test_info(const struct shell *sh)
{
    uint8_t id[8];
    ssize_t len = hwinfo_get_device_id(id, sizeof(id));
    uint32_t cause = 0;

    hwinfo_get_reset_cause(&cause);

    shell_fprintf(sh, SHELL_NORMAL, "device_id=");
    for (ssize_t i = 0; i < len; i++) {
        shell_fprintf(sh, SHELL_NORMAL, "%02x", id[i]);
    }
    shell_print(sh, " reset_cause=0x%08x board=%s", cause, CONFIG_BOARD_TARGET);
    RESULT(sh, len > 0, "info", "");
    return len > 0 ? 0 : -EIO;
}

static int test_leds(const struct shell *sh)
{
    for (size_t i = 0; i < ARRAY_SIZE(leds); i++) {
        if (!gpio_is_ready_dt(&leds[i]) ||
            gpio_pin_configure_dt(&leds[i], GPIO_OUTPUT_INACTIVE)) {
            RESULT(sh, false, "leds", "LED%u not ready", (unsigned)i + 1);
            return -ENODEV;
        }
    }
    shell_print(sh, "Walking LED1..LED4 three times - observe the board");
    for (int round = 0; round < 3; round++) {
        for (size_t i = 0; i < ARRAY_SIZE(leds); i++) {
            gpio_pin_set_dt(&leds[i], 1);
            k_msleep(200);
            gpio_pin_set_dt(&leds[i], 0);
        }
    }
    /* Visual check: the operator confirms in the report */
    RESULT(sh, true, "leds", "(visual confirmation required)");
    return 0;
}

static int test_buttons(const struct shell *sh)
{
    int failures = 0;

    for (size_t i = 0; i < ARRAY_SIZE(buttons); i++) {
        if (!gpio_is_ready_dt(&buttons[i]) ||
            gpio_pin_configure_dt(&buttons[i], GPIO_INPUT)) {
            RESULT(sh, false, "buttons", "BUTTON%u not ready", (unsigned)i + 1);
            return -ENODEV;
        }
    }

    for (size_t i = 0; i < ARRAY_SIZE(buttons); i++) {
        int64_t deadline = k_uptime_get() + BUTTON_TIMEOUT_MS;
        bool pressed = false;

        shell_print(sh, "Press BUTTON%u (timeout %d s)...", (unsigned)i + 1,
                    BUTTON_TIMEOUT_MS / 1000);
        while (k_uptime_get() < deadline) {
            if (gpio_pin_get_dt(&buttons[i]) == 1) {
                pressed = true;
                break;
            }
            k_msleep(10);
        }
        shell_print(sh, "  BUTTON%u: %s", (unsigned)i + 1, pressed ? "ok" : "TIMEOUT");
        failures += pressed ? 0 : 1;
        /* wait for release */
        while (gpio_pin_get_dt(&buttons[i]) == 1) {
            k_msleep(10);
        }
    }
    RESULT(sh, failures == 0, "buttons", "failures=%d", failures);
    return failures ? -EIO : 0;
}

static int test_qspi(const struct shell *sh)
{
    uint8_t jedec[3] = { 0 };
    static uint8_t wbuf[256], rbuf[256];
    int err;

    if (!device_is_ready(qspi_flash)) {
        RESULT(sh, false, "qspi", "device not ready");
        return -ENODEV;
    }

    err = flash_read_jedec_id(qspi_flash, jedec);
    shell_print(sh, "JEDEC ID: %02x %02x %02x", jedec[0], jedec[1], jedec[2]);
    if (err || memcmp(jedec, mx25r6435f_jedec, sizeof(jedec)) != 0) {
        RESULT(sh, false, "qspi", "unexpected JEDEC ID (err %d)", err);
        return -EIO;
    }

    for (size_t i = 0; i < sizeof(wbuf); i++) {
        wbuf[i] = (uint8_t)(i ^ 0xA5);
    }

    err = flash_erase(qspi_flash, QSPI_TEST_OFFSET, QSPI_SECTOR_SIZE);
    err = err ? err : flash_write(qspi_flash, QSPI_TEST_OFFSET, wbuf, sizeof(wbuf));
    err = err ? err : flash_read(qspi_flash, QSPI_TEST_OFFSET, rbuf, sizeof(rbuf));

    bool ok = (err == 0) && (memcmp(wbuf, rbuf, sizeof(wbuf)) == 0);

    flash_erase(qspi_flash, QSPI_TEST_OFFSET, QSPI_SECTOR_SIZE); /* leave it clean */
    RESULT(sh, ok, "qspi", "erase/write/verify @0x%06x (err %d)", QSPI_TEST_OFFSET, err);
    return ok ? 0 : -EIO;
}

static int test_vdd(const struct shell *sh)
{
    int16_t raw = 0;
    int32_t mv;
    struct adc_sequence seq = {
        .buffer = &raw,
        .buffer_size = sizeof(raw),
    };

    if (!adc_is_ready_dt(&vdd_adc) || adc_channel_setup_dt(&vdd_adc)) {
        RESULT(sh, false, "vdd", "ADC not ready");
        return -ENODEV;
    }
    adc_sequence_init_dt(&vdd_adc, &seq);
    if (adc_read_dt(&vdd_adc, &seq)) {
        RESULT(sh, false, "vdd", "ADC read failed");
        return -EIO;
    }
    mv = raw;
    adc_raw_to_millivolts_dt(&vdd_adc, &mv);

    bool ok = (mv >= VDD_MIN_MV) && (mv <= VDD_MAX_MV);
    RESULT(sh, ok, "vdd", "%d mV (limits %d..%d)", mv, VDD_MIN_MV, VDD_MAX_MV);
    return ok ? 0 : -ERANGE;
}

static int test_temp(const struct shell *sh)
{
    struct sensor_value val;

    if (!device_is_ready(die_temp) || sensor_sample_fetch(die_temp) ||
        sensor_channel_get(die_temp, SENSOR_CHAN_DIE_TEMP, &val)) {
        RESULT(sh, false, "temp", "sensor error");
        return -EIO;
    }
    bool ok = (val.val1 >= TEMP_MIN_C) && (val.val1 <= TEMP_MAX_C);
    RESULT(sh, ok, "temp", "%d.%02d C (limits %d..%d)", val.val1,
           abs(val.val2) / 10000, TEMP_MIN_C, TEMP_MAX_C);
    return ok ? 0 : -ERANGE;
}

/* ---------- Shell glue ---------- */
static int cmd_info(const struct shell *sh, size_t argc, char **argv)    { return test_info(sh); }
static int cmd_leds(const struct shell *sh, size_t argc, char **argv)    { return test_leds(sh); }
static int cmd_buttons(const struct shell *sh, size_t argc, char **argv) { return test_buttons(sh); }
static int cmd_qspi(const struct shell *sh, size_t argc, char **argv)    { return test_qspi(sh); }
static int cmd_vdd(const struct shell *sh, size_t argc, char **argv)     { return test_vdd(sh); }
static int cmd_temp(const struct shell *sh, size_t argc, char **argv)    { return test_temp(sh); }

static int cmd_uptime(const struct shell *sh, size_t argc, char **argv)
{
    int count = (argc > 1) ? atoi(argv[1]) : 6;

    for (int i = 0; i < count; i++) {
        shell_print(sh, "UPTIME %lld ms", k_uptime_get());
        k_sleep(K_SECONDS(10));
    }
    return 0;
}

static int cmd_auto(const struct shell *sh, size_t argc, char **argv)
{
    int fails = 0;

    fails += test_info(sh) ? 1 : 0;
    fails += test_qspi(sh) ? 1 : 0;
    fails += test_vdd(sh)  ? 1 : 0;
    fails += test_temp(sh) ? 1 : 0;
    shell_print(sh, "BRINGUP RESULT: %s (%d failing)", fails ? "FAIL" : "PASS", fails);
    return fails ? -EIO : 0;
}

SHELL_STATIC_SUBCMD_SET_CREATE(sub_bringup,
    SHELL_CMD(info,    NULL, "Device ID, reset cause, board",             cmd_info),
    SHELL_CMD(leds,    NULL, "Walk LED1..LED4 (visual)",                  cmd_leds),
    SHELL_CMD(buttons, NULL, "Press BUTTON1..4 in order",                 cmd_buttons),
    SHELL_CMD(qspi,    NULL, "QSPI flash JEDEC ID + erase/write/verify",  cmd_qspi),
    SHELL_CMD(vdd,     NULL, "Measure VDD via SAADC",                     cmd_vdd),
    SHELL_CMD(temp,    NULL, "Read die temperature",                      cmd_temp),
    SHELL_CMD(uptime,  NULL, "Print uptime every 10 s [count]",           cmd_uptime),
    SHELL_CMD(auto,    NULL, "Run all non-interactive tests",             cmd_auto),
    SHELL_SUBCMD_SET_END
);
SHELL_CMD_REGISTER(bringup, &sub_bringup, "Board bring-up tests", NULL);

int main(void)
{
    printk("nRF52840 bring-up firmware ready - type 'bringup' + TAB\n");
    return 0;
}
```

### 8.7 Build and run

```bash
cd nrf52840-bringup
west build -b nrf52840dk/nrf52840 -p always .
west flash
tio -b 115200 /dev/tty.usbmodem*1
```

```text
uart:~$ bringup auto
device_id=xxxxxxxxxxxxxxxx reset_cause=0x00000002 board=nrf52840dk/nrf52840
TEST info: PASS
JEDEC ID: c2 28 17
TEST qspi: PASS erase/write/verify @0x7ff000 (err 0)
TEST vdd: PASS 2996 mV (limits 2850..3150)
TEST temp: PASS 27.25 C (limits 10..50)
BRINGUP RESULT: PASS (0 failing)
```

*(Values are illustrative. Record your real ones.)*

---

## 9. Phase 5 – Peripheral verification

Run these with the bring-up firmware unless another sample is named.

### 9.1 Checklist with expected results

| # | Peripheral | How | Expected / pass criteria |
|---|---|---|---|
| 5.1 | UART / VCOM | Shell prompt appears, typing echoes | Clean characters at 115200 8N1 |
| 5.2 | LEDs 1–4 | `bringup leds` | Each LED lights in order, no dead or stuck LED |
| 5.3 | Buttons 1–4 | `bringup buttons` | All four detected within the timeout |
| 5.4 | QSPI flash | `bringup qspi` | JEDEC `C2 28 17` (Macronix MX25R6435F), verify OK |
| 5.5 | VDD via SAADC | `bringup vdd` | Matches the multimeter value from Phase 1 within ±3 % |
| 5.6 | Die temperature | `bringup temp` | Close to room temperature (warm hand on the chip → rises) |
| 5.7 | Unique ID | `bringup info` / `hwinfo devid` | Same as FICR.DEVICEID from Phase 2 |
| 5.8 | GPIO headers | Loopback test (9.2) | Every tested pin toggles and reads back |
| 5.9 | I²C | `i2c scan` (9.3) | Sensor address found (e.g. `0x76` for BME280) |
| 5.10 | NFC | `nrf/samples/nfc/record_text` (9.4) | Phone shows the text record |
| 5.11 | Native USB | `zephyr/samples/subsys/usb/cdc_acm` (9.5) | New `/dev/tty.usbmodem*` appears when J3 is connected, echo works |
| 5.12 | Reset button | Press RESET, then `hwinfo reset_cause` | `PIN` reset reported |

### 9.2 GPIO loopback on the Arduino header

Connect a jumper between two free header pins, e.g. **P1.01 ↔ P1.02**. Avoid pins used by LEDs, buttons, UART, QSPI, NFC and the 32 kHz crystal (see doc 00, section 3.2).

```text
uart:~$ device list                  # find GPIO port names, e.g. gpio@50000000 (P0), gpio@50000300 (P1)
uart:~$ gpio conf gpio@50000300 1 o  # P1.01 output
uart:~$ gpio conf gpio@50000300 2 i  # P1.02 input
uart:~$ gpio set  gpio@50000300 1 1
uart:~$ gpio get  gpio@50000300 2    # → 1
uart:~$ gpio set  gpio@50000300 1 0
uart:~$ gpio get  gpio@50000300 2    # → 0
```

> 💡 Use **TAB completion**. GPIO shell argument syntax has changed between Zephyr versions; `gpio --help` shows the syntax for your version. A logic analyzer on the output pin confirms the levels electrically.

### 9.3 I²C bus

Wire a 3.3 V sensor breakout to the Arduino I²C pins (SDA/SCL near AREF, plus VDD/GND):

```text
uart:~$ i2c scan i2c@40003000
     0  1  2  3  4  5  6  7  8  9  a  b  c  d  e  f
70: -- -- -- -- -- -- 76 --
1 devices found on i2c@40003000
```

No devices found → check the pull-ups (most breakouts have them), wiring and supply voltage.

### 9.4 NFC

```bash
cd $NCS/nrf/samples/nfc/record_text
west build -b nrf52840dk/nrf52840 -d /tmp/nfc -p always && west flash -d /tmp/nfc
```

Hold the phone over the NFC antenna. It should display the text record ("Hello World!" in several languages), and LED1 should indicate the field detection.

### 9.5 Native USB (J3)

```bash
cd $NCS/zephyr/samples/subsys/usb/cdc_acm
west build -b nrf52840dk/nrf52840 -d /tmp/cdc -p always && west flash -d /tmp/cdc
```

Connect a second cable to **J3** (nRF USB):

```bash
ls /dev/tty.usbmodem*         # a NEW port appears (the nRF52840 itself)
system_profiler SPUSBDataType | grep -B2 -A8 -i zephyr
tio -b 115200 /dev/tty.usbmodemXXXX   # the sample echoes typed characters
```

> Sample paths change over time (the USB stack moved from `usb` to `usbd` in recent Zephyr versions). If the path does not exist, run `ls $NCS/zephyr/samples/subsys/usb/`.

---

## 10. Phase 6 – Radio verification

### 10.1 Quick check: BLE advertising and RSSI

Flash the starter app from doc 00 with `overlay-ble.conf`, or `nrf/samples/bluetooth/peripheral_lbs`:

```bash
cd $NCS/nrf/samples/bluetooth/peripheral_lbs
west build -b nrf52840dk/nrf52840 -d /tmp/lbs -p always && west flash -d /tmp/lbs
```

In **nRF Connect for Mobile**, scan and record the RSSI at a fixed distance and orientation. For example, at **1 m in line of sight, typically about −40 to −60 dBm** with the default 0 dBm TX power. Then connect and toggle LED3 through the LED Button Service.

| Check | Pass criteria |
|---|---|
| Device visible | Advertising seen within 2 s |
| RSSI @ 1 m | Within ±6 dB of your reference DK under identical conditions |
| Connection | Connect, toggle LED, read button state without disconnects |

> RSSI from phones is noisy. Its value is in **comparing boards under identical conditions**, not in absolute numbers.

### 10.2 Lab check: `radio_test` with two DKs

Nordic's **Radio test** sample (`nrf/samples/peripheral/radio_test`) gives a shell for constant carrier, modulated carrier and RX/TX sweeps, which is the standard way to verify the RF path.

```bash
cd $NCS/nrf/samples/peripheral/radio_test
west build -b nrf52840dk/nrf52840 -d /tmp/radio -p always
west flash -d /tmp/radio --serial-number <DUT_SN>
west flash -d /tmp/radio --serial-number <REF_SN>   # or: nrfutil device program --serial-number ...
```

Open one terminal per board, then:

```mermaid
---
title: "sd [interaction] PacketErrorRate [radio_test between two DKs]"
---
sequenceDiagram
    participant DUT as dut : RadioTestShell
    participant REF as ref : RadioTestShell
    Note over DUT,REF: Same settings on both boards
    DUT->>DUT: data_rate ble_1Mbit
    REF->>REF: data_rate ble_1Mbit
    DUT->>DUT: start_channel 40 (2440 MHz)
    REF->>REF: start_channel 40
    DUT->>DUT: output_power pos8dBm (TAB to list values)
    REF->>REF: start_rx
    DUT->>REF: start_tx_modulated_carrier 10000
    Note over DUT: sends 10000 packets
    REF->>REF: print_rx (count received packets)
    Note over REF: PER = 1 - received / 10000
    DUT->>DUT: cancel
    REF->>REF: cancel
```

Typical shell commands (use `TAB` and `help`, because argument names vary slightly by SDK version):

| Command | Purpose |
|---|---|
| `parameters_print` | Show the current configuration |
| `data_rate <ble_1Mbit\|ble_2Mbit\|ble_lr125Kbit\|ieee802154_250Kbit…>` | PHY / data rate |
| `start_channel <n>` / `end_channel <n>` | Channel offset from 2400 MHz (`0`–`80`) |
| `output_power <value>` | TX power (e.g. `pos8dBm`, `0dBm`) |
| `start_tx_carrier` | Unmodulated carrier (for a spectrum analyzer) |
| `start_tx_modulated_carrier [packets]` | Modulated TX, optional packet count |
| `start_rx` / `print_rx` | Receive and print RX statistics |
| `start_tx_sweep` / `start_rx_sweep` | Sweep from start to end channel |
| `cancel` | Stop the current test |

**Pass criteria (suggestion):** PER < 1 % at 1 m on channels **2 / 40 / 80** (low, mid, high) for `ble_1Mbit`, `ble_2Mbit` and `ble_lr125Kbit`.

**With a spectrum analyzer** (optional): use `start_tx_carrier` at `pos8dBm` and measure via the **SWF RF connector**. The carrier frequency should be within ±40 ppm of nominal (2440 MHz ± ~100 kHz), and the power close to the configured level minus cable/connector loss.

### 10.3 (Optional) Direct Test Mode

For **Bluetooth qualification-style testing** with a tester (e.g. R&S CMW, Anritsu), use `nrf/samples/bluetooth/direct_test_mode` over UART.

---

## 11. Phase 7 – Power and current consumption

### 11.1 Measurement setup

```mermaid
---
title: "ibd [block] PowerBench [Current measurement]"
---
flowchart LR
    PPK["ppk : PPK2<br/>source meter or ammeter mode"]
    subgraph DK["dk : NRF52840_DK"]
        HDR["hdr : CurrentHeader"]
        SOC["soc : nRF52840"]
        SW6["sw6 : Switch<br/>nRF ONLY isolates the interface MCU"]
    end
    APP["profiler : PowerProfilerApp<br/>nRF Connect for Desktop"]
    PPK -->|"«flow» supply : VOUT / VIN-VOUT"| HDR
    HDR -->|"«flow» supply"| SOC
    SW6 -. "isolation" .- SOC
    PPK ---|"usb : USB"| APP
```

1. **SW6 → nRF ONLY.** This disconnects the interface MCU and LEDs from the nRF supply path. Note that VCOM and debug are unavailable in this mode.
2. Prepare the current-measurement header (cut the solder bridge, or use the header as documented in the **user guide for your board revision**).
3. Connect the PPK2 in **ammeter** or **source meter** mode (source meter at 3.0 V is easiest).
4. Program the board *before* switching to nRF ONLY.

### 11.2 Test firmware for power

- **System OFF:** `zephyr/samples/boards/nordic/system_off` (wake with a button).
- **System ON idle:** a minimal app with `CONFIG_SERIAL=n`, `CONFIG_CONSOLE=n`, `CONFIG_LOG=n`, `CONFIG_GPIO=y`, whose main thread just does `k_sleep(K_FOREVER)`.
- **BLE advertising:** `peripheral_lbs` with `CONFIG_SERIAL=n` (the advertising interval sets the average current).

> ⚠️ The UART and its EasyDMA alone keep the high-frequency clock running and draw hundreds of µA. **Always disable serial and logging for power measurements.**

### 11.3 Expected values (order of magnitude)

| Mode | Order of magnitude | Notes |
|---|---|---|
| System OFF (no RAM retention) | **< 1 µA** | Compare with the product specification for your silicon revision |
| System ON idle, RTC running, full RAM retention | **a few µA** | LFXO running, tickless kernel |
| BLE advertising @ 1 s interval, 0 dBm | **tens of µA average** | Spikes of several mA during TX/RX events |
| CPU active from flash @ 64 MHz | **a few mA** | DC/DC enabled lowers this noticeably |
| Radio TX @ +8 dBm / RX | **~10–15 mA peak** | Depends on DC/DC and supply voltage |

**Pass criteria:** within ±20 % of your reference DK (measured with the same firmware) and consistent with the nRF52840 Product Specification. A board that is 10× higher has something left running: UART, logging, a floating input, a powered sensor, or SW6 in the wrong position.

> 💡 DC/DC: the DK has the inductors for the REG1 DC/DC converter, and the Zephyr board files enable it. On a custom board, enabling DC/DC **without** the inductors makes the chip fail to start. See Appendix A.

---

## 12. Phase 8 – Automation

### 12.1 Flow

```mermaid
---
title: "act [activity] BringupPy [Automated board test]"
---
flowchart LR
    I((" ")):::initial --> A("bringup.py --sn SN")
    A --> B("nrfutil device recover")
    B --> C("west flash<br/>bring-up FW")
    C --> D("Open VCOM")
    D --> E("Send bringup auto")
    E --> P("Parse TEST lines")
    P --> G["report_SN_date.md<br/>PASS / FAIL table"]
    P --> Q{"All PASS?"}
    Q -->|"[yes]"| X0("Exit 0")
    Q -->|"[no]"| X1("Exit 1")
    X0 --> F(((" "))):::final
    X1 --> F
    classDef initial fill:#000,stroke:#000
    classDef final fill:#000,stroke:#000
```

### 12.2 `scripts/bringup.py`

Uses `pyserial`, which ships with the NCS toolchain. Run it inside the toolchain shell, from the project root, after `west build`.

```python
#!/usr/bin/env python3
"""Automated nRF52840 DK bring-up: recover, flash, run self-tests, write report."""
import argparse, datetime, glob, re, subprocess, sys, time
import serial  # pyserial

def run(cmd):
    print("$", " ".join(cmd))
    subprocess.run(cmd, check=True)

def find_port(sn: str) -> str:
    # macOS VCOM ports of a J-Link OB contain the serial number
    ports = sorted(glob.glob(f"/dev/tty.usbmodem*{sn[-6:]}*")) or sorted(glob.glob("/dev/tty.usbmodem*"))
    if not ports:
        sys.exit("No VCOM port found")
    return ports[0]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sn", required=True, help="J-Link serial number (nrfutil device list)")
    ap.add_argument("--build-dir", default="build")
    ap.add_argument("--skip-flash", action="store_true")
    args = ap.parse_args()

    if not args.skip_flash:
        run(["nrfutil", "device", "recover", "--serial-number", args.sn])
        run(["west", "flash", "-d", args.build_dir, "--dev-id", args.sn])

    port = find_port(args.sn)
    with serial.Serial(port, 115200, timeout=1) as s:
        time.sleep(1.5)                       # let the board boot
        s.reset_input_buffer()
        s.write(b"\r\nbringup auto\r\n")
        lines, deadline = [], time.time() + 30
        while time.time() < deadline:
            line = s.readline().decode(errors="replace").strip()
            if line:
                print(line)
                lines.append(line)
            if line.startswith("BRINGUP RESULT"):
                break

    tests = [m.groups() for l in lines if (m := re.match(r"TEST (\w+): (PASS|FAIL)\s*(.*)", l))]
    overall = next((l for l in lines if l.startswith("BRINGUP RESULT")), "BRINGUP RESULT: FAIL (no result)")

    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M")
    report = f"report_{args.sn}_{stamp}.md"
    with open(report, "w") as f:
        f.write(f"# Bring-up report – DK {args.sn} – {stamp}\n\n| Test | Result | Details |\n|---|---|---|\n")
        for name, res, det in tests:
            f.write(f"| {name} | {'✅' if res == 'PASS' else '❌'} {res} | {det} |\n")
        f.write(f"\n**{overall}**\n")
    print(f"Report written: {report}")
    sys.exit(0 if "PASS" in overall else 1)

if __name__ == "__main__":
    main()
```

```bash
nrfutil device list                       # get the serial number
python3 scripts/bringup.py --sn 1050XXXXXX
```

> `west flash --dev-id` selects the probe by serial number for the nrfutil and J-Link runners. Interactive tests (`leds`, `buttons`) stay manual on purpose. They need a human or, on a production fixture, a camera / pogo-pin rig.

---

## 13. Phase 9 – Bring-up report and sign-off

Copy this template into `reports/<board-serial>.md` and fill it in. Keep it in the project repository next to the firmware version used.

```markdown
# Bring-up report – nRF52840 DK

| Field | Value |
|---|---|
| Board | PCA10056, revision ______ |
| Board serial (J-Link SN) | ______ |
| nRF52840 marking / build code | ______ |
| FICR.DEVICEID | ______ |
| FICR.DEVICEADDR (BLE) | ______ |
| SDK / Zephyr | NCS v3.4.__ / Zephyr 4.4.__ |
| Bring-up FW git hash | ______ |
| Operator / date | ______ / ______ |

| Phase | Test | Expected | Measured | Result |
|---|---|---|---|---|
| 0 | Visual inspection, switch defaults | OK | | ☐ |
| 1 | VBUS | 4.75–5.25 V | | ☐ |
| 1 | nRF VDD | nominal ±5 % | | ☐ |
| 2 | Probe detected, device-info | nRF52840 | | ☐ |
| 2 | Recover/program ×3 | no errors | | ☐ |
| 3 | hello_world on VCOM | banner | | ☐ |
| 3 | LFXO drift over 10 min | < 60 ms | | ☐ |
| 3 | Reset causes (POR/PIN/SW) | as table 7.3 | | ☐ |
| 5 | LEDs 1–4 | all OK | | ☐ |
| 5 | Buttons 1–4 | all OK | | ☐ |
| 5 | QSPI JEDEC + verify | C2 28 17, OK | | ☐ |
| 5 | VDD (SAADC) | ±3 % of DMM | | ☐ |
| 5 | Die temp | room temp | | ☐ |
| 5 | GPIO loopback | OK | | ☐ |
| 5 | I²C scan | sensor found | | ☐ |
| 5 | NFC text record | read by phone | | ☐ |
| 5 | USB CDC-ACM (J3) | enumerates, echo | | ☐ |
| 6 | BLE RSSI @ 1 m | ±6 dB of ref | | ☐ |
| 6 | PER ch 2/40/80, 1M/2M/LR | < 1 % | | ☐ |
| 7 | System OFF current | < 1 µA | | ☐ |
| 7 | System ON idle current | few µA | | ☐ |
| 7 | Advertising avg current | ±20 % of ref | | ☐ |

**Overall:** ☐ PASS ☐ PASS with deviations ☐ FAIL
**Deviations / notes:**
**Signed:**
```

---

## 14. Troubleshooting

### 14.1 Triage flow

```mermaid
---
title: "act [activity] TroubleshootDk [Problem to first fix]"
---
flowchart TD
    I((" ")):::initial --> A{"USB device<br/>enumerates?"}
    A -->|"[no]"| A1("Check cable (data?), J2 port,<br/>power switch, another Mac port")
    A -->|"[yes]"| B{"nrfutil device list<br/>shows the board?"}
    B -->|"[no]"| B1("J-Link SW installed? Update probe FW.<br/>Close other tools holding the probe")
    B -->|"[yes]"| C{"Can program?"}
    C -->|"[no]"| C1("nrfutil device recover<br/>APPROTECT / bad UICR")
    C -->|"[yes]"| D{"Console output?"}
    D -->|"[no]"| D1("Right tty? 115200? SW6 = DEFAULT?<br/>CONFIG_UART_CONSOLE=y?")
    D -->|"[yes]"| E{"Which test fails?"}
    E -->|"[QSPI]"| E1("UICR / pins reused? QSPI node okay?<br/>P0.17–P0.23 not shorted on headers")
    E -->|"[radio]"| E2("HFXO OK? Antenna/SWF switch?<br/>Same data_rate/channel on both boards")
    E -->|"[current]"| E3("Serial/log disabled? SW6 = nRF ONLY?<br/>Floating inputs? Sensors powered?")
    E -->|"[timing]"| E4("LFXO vs RC config,<br/>crystal populated?")
    A1 --> F(((" "))):::final
    B1 --> F
    C1 --> F
    D1 --> F
    E1 --> F
    E2 --> F
    E3 --> F
    E4 --> F
    classDef initial fill:#000,stroke:#000
    classDef final fill:#000,stroke:#000
```

### 14.2 Common issues

| Symptom | Likely cause | Fix |
|---|---|---|
| `nrfutil device list` is empty | J-Link SW missing, probe held by another app (e.g. J-Link GDB server still running) | Install J-Link SW, `pkill -f JLink`, replug |
| "Access port protected" / cannot read memory | APPROTECT active | `nrfutil device recover` |
| Programs fine, then cannot connect after reset | Firmware or silicon revision re-locks debug access | Recover. On newer silicon, keep debug access open via the SDK's APPROTECT Kconfig options during development |
| No VCOM output | Wrong port, SW6 = nRF ONLY, console routed to RTT | Check the port list, SW6, `.config` |
| QSPI JEDEC reads `00 00 00` or `ff ff ff` | QSPI not initialized or pins disturbed | Make sure nothing is plugged into P0.17–P0.23; check the `mx25r64` node in `zephyr.dts` |
| NFC pins used as GPIO by an old firmware | UICR.NFCPINS cleared | `nrfutil device recover` (resets UICR) |
| VDD reading ~1.8 V or nonsense | Wrong ADC gain/reference or channel | Check the overlay against the `adc_dt` sample |
| Radio PER high on one channel only | Wi-Fi interference at 2.4 GHz | Move away from the access point; test channels 2/40/80 |
| µA measurements way too high | UART/logging enabled, LEDs on, SW6 = DEFAULT | Use the power-test firmware and SW6 = nRF ONLY |
| USB on J3 not enumerating | Sample not flashed, power-only cable, wrong sample path | Re-flash `cdc_acm`, use a data cable, check the sample path |

---

## Appendix A – From the DK to a custom nRF52840 board

The DK is the **golden reference**. For your own PCB, repeat the same phases, with these additions.

### A.1 Before the first power-up of a custom board

- [ ] Schematic review against Nordic's **reference circuitry** for the nRF52840 (aQFN73 or QFN48) and package.
- [ ] Decide the **supply configuration**: normal voltage mode (VDD 1.7–3.6 V) or **high-voltage mode** (VDDH 2.5–5.5 V, e.g. directly from USB/Li-Po). In high-voltage mode, **REG0 output (VDD) defaults to 1.8 V** until UICR.REGOUT0 is set. Zephyr can set it via Kconfig/devicetree for your board.
- [ ] Are the **DC/DC inductors** for REG1 (and REG0 if needed) populated? Enable DC/DC **only** if they are.
- [ ] Is the **32.768 kHz crystal** populated? If not, use the RC oscillator: `CONFIG_CLOCK_CONTROL_NRF_K32SRC_RC=y`.
- [ ] 32 MHz crystal load capacitors match the crystal's specification (frequency error shows up as radio PER problems).
- [ ] **SWD access:** SWDIO, SWDCLK, GND, VDD (VTref), and ideally nRESET (P0.18), on a header or Tag-Connect pads.
- [ ] Antenna matching network footprint present (π-network) for tuning.
- [ ] First power-up through a **current-limited lab supply** (e.g. 3.0 V, 50 mA limit) before using USB/battery.

### A.2 Using the DK as the debug probe

The DK's **Debug out (P20)** header routes the on-board J-Link to an external target. The probe switches to the external board when it detects target voltage (VTG) on that header. Wire SWDIO, SWDCLK, GND and VTref (and RESET if available). After that, `nrfutil device list`, `west flash` and `west debug` work exactly as before, but on your board.

### A.3 Custom board definition (Zephyr HWMv2)

Create the board inside your application repository (an out-of-tree board), starting from a copy of the DK files:

```text
nrf52840-bringup/
└── boards/
    └── acme/
        └── acme_sensor/
            ├── board.yml
            ├── Kconfig.acme_sensor
            ├── Kconfig.defconfig         # optional
            ├── acme_sensor_defconfig
            ├── acme_sensor.dts
            ├── acme_sensor-pinctrl.dtsi
            └── board.cmake
```

```mermaid
---
title: "pkg [model] AcmeSensorBoard [Board definition files]"
---
flowchart LR
    subgraph BRD["«package» boards/acme/acme_sensor"]
        BY["board.yml<br/>name, vendor, SoC"]
        KC["Kconfig.acme_sensor<br/>select SOC_NRF52840_QIAA"]
        DEF["acme_sensor_defconfig<br/>default Kconfig"]
        DTS["acme_sensor.dts<br/>#include nrf52840_qiaa.dtsi"]
        PIN["acme_sensor-pinctrl.dtsi<br/>UART/SPI/I2C pins"]
        BC["board.cmake<br/>flash/debug runners"]
    end
    BY -.->|"«trace»"| KC
    KC -.->|"«trace»"| DEF
    BY -.->|"«trace»"| DTS
    DTS -.->|"«include»"| PIN
    BY -.->|"«trace»"| BC
```

`board.yml`:

```yaml
board:
  name: acme_sensor
  full_name: ACME nRF52840 Sensor
  vendor: acme
  socs:
    - name: nrf52840
```

`Kconfig.acme_sensor`:

```kconfig
config BOARD_ACME_SENSOR
	select SOC_NRF52840_QIAA
```

`acme_sensor_defconfig`:

```ini
CONFIG_ARM_MPU=y
CONFIG_HW_STACK_PROTECTION=y
CONFIG_GPIO=y
CONFIG_SERIAL=y
CONFIG_CONSOLE=y
CONFIG_UART_CONSOLE=y
# No 32.768 kHz crystal on this board? Uncomment:
# CONFIG_CLOCK_CONTROL_NRF_K32SRC_RC=y
```

`acme_sensor.dts` (abridged; start from the DK's `nrf52840dk_nrf52840.dts`):

```dts
/dts-v1/;
#include <nordic/nrf52840_qiaa.dtsi>
#include "acme_sensor-pinctrl.dtsi"

/ {
    model = "ACME nRF52840 Sensor";
    compatible = "acme,acme-sensor";

    chosen {
        zephyr,console = &uart0;
        zephyr,shell-uart = &uart0;
        zephyr,sram = &sram0;
        zephyr,flash = &flash0;
        zephyr,code-partition = &slot0_partition;
    };

    leds {
        compatible = "gpio-leds";
        led0: led_0 {
            gpios = <&gpio0 13 GPIO_ACTIVE_LOW>;
        };
    };

    aliases {
        led0 = &led0;
    };
};

/* Enable DC/DC ONLY if the REG1 inductors are populated */
&reg1 {
    regulator-initial-mode = <NRF5X_REG_MODE_DCDC>;
};

&gpio0 { status = "okay"; };
&gpio1 { status = "okay"; };
&gpiote { status = "okay"; };

&uart0 {
    status = "okay";
    current-speed = <115200>;
    pinctrl-0 = <&uart0_default>;
    pinctrl-1 = <&uart0_sleep>;
    pinctrl-names = "default", "sleep";
};

/* Copy the flash partition layout (boot/slot0/slot1/storage) from the DK dts */
```

`board.cmake`:

```cmake
board_runner_args(jlink "--device=nRF52840_xxAA" "--speed=4000")
include(${ZEPHYR_BASE}/boards/common/nrfutil.board.cmake)
include(${ZEPHYR_BASE}/boards/common/jlink.board.cmake)
```

Build against it:

```bash
west build -b acme_sensor/nrf52840 -p always . -- -DBOARD_ROOT=$PWD
```

> 💡 Bring the board up **incrementally**: first only UART + one LED, then add peripherals to the devicetree one by one, re-running the matching bring-up test after each addition. Adjust the limits in `main.c` (VDD, JEDEC ID, LED/button counts) to the custom hardware.

### A.4 Custom-board extras for the test plan

| Area | Extra check |
|---|---|
| Power | Inrush and current at power-up (current-limited supply); rails on a scope (ripple, ramp-up time) |
| Clocks | 32 MHz frequency error via `start_tx_carrier` on a spectrum analyzer; LFXO start-up |
| RF | Antenna tuning (VNA) / conducted power at the RF test point; radiated range vs. DK |
| ESD / EMC | Pre-compliance scans before certification |
| Production | Program + test fixture (pogo pins), unique ID logging, write protection (APPROTECT) as the last step |

---

## Appendix B – Register and address quick reference

| Register | Address | Meaning / expected on a DK |
|---|---|---|
| FICR.DEVICEID[0..1] | `0x10000060` / `0x10000064` | 64-bit unique ID |
| FICR.DEVICEADDR[0..1] | `0x100000A4` / `0x100000A8` | Factory BLE random static address |
| FICR.INFO.PART | `0x10000100` | `0x00052840` |
| FICR.INFO.VARIANT | `0x10000104` | Build code, ASCII (e.g. `AAD0`/`AAF0`) |
| FICR.INFO.PACKAGE | `0x10000108` | `0x2004` = QI (aQFN73) |
| FICR.INFO.RAM | `0x1000010C` | `0x100` (256 KB) |
| FICR.INFO.FLASH | `0x10000110` | `0x400` (1024 KB) |
| UICR.PSELRESET[0..1] | `0x10001200` / `0x10001204` | `0x12` = P0.18 as reset |
| UICR.APPROTECT | `0x10001208` | Debug access protection |
| UICR.NFCPINS | `0x1000120C` | bit0 = 1 → pins used for NFC |
| UICR.REGOUT0 | `0x10001304` | VDD output in high-voltage mode |
| Internal flash | `0x00000000` – `0x000FFFFF` | 1 MB |
| RAM | `0x20000000` – `0x2003FFFF` | 256 KB |
| QSPI XIP window | `0x12000000` – … | External flash (memory-mapped) |

---

## References

- nRF52840 DK – product page and documentation: https://www.nordicsemi.com/Products/Development-hardware/nRF52840-DK
- nRF52840 DK – Getting started: https://www.nordicsemi.com/Products/Development-hardware/nRF52840-DK/GetStarted
- nRF52840 DK User Guide (hardware, switches, current measurement, debug out)
- nRF52840 Product Specification (FICR/UICR, electrical characteristics, current consumption, reference circuitry)
- nRF Util – `device` command (program, recover, reset, device-info): https://docs.nordicsemi.com/r/bundle/nrfutil/page/nrfutil-device/nrfutil-device.html
- nRF Util – recovering a protected device: https://docs.nordicsemi.com/r/bundle/nrfutil/page/nrfutil-device/guides/programming_readback_protection.html
- nRF Connect SDK – Radio test (short-range) sample: https://nrfconnectdocs.nordicsemi.com/ncs/latest/nrf/samples/peripheral/radio_test/README.html
- nRF Connect SDK v3.4.x release notes: https://nrfconnectdocs.nordicsemi.com/ncs/latest/nrf/releases_and_maturity/releases/release-notes-3.4.0.html
- Zephyr – board porting guide (HWMv2): https://docs.zephyrproject.org/latest/hardware/porting/board_porting.html
- Zephyr – nRF52840 DK board page: https://nrfconnectdocs.nordicsemi.com/ncs/latest/zephyr/boards/nordic/nrf52840dk/doc/index.html
- Power Profiler Kit II: https://www.nordicsemi.com/Products/Development-hardware/Power-Profiler-Kit-2
