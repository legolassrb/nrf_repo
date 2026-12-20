# 01 – Zephyr OS: Getting Started, Possibilities, Peculiarities & Comparison

> **Scope:** what Zephyr is, how it is structured, what you can do with it, which quirks catch newcomers, and how it compares with other embedded operating systems. Examples target the **nRF52840 DK** with **nRF Connect SDK v3.4.x LTS (Zephyr 4.4)**, but almost everything applies to upstream Zephyr too.
>
> **Status of information:** November 2026.
>
> **Related doc:** [00 – nRF52840 DK Getting Started (macOS)](00-nrf52840-dk-getting-started-macos.md)

---

## Table of contents

1. [What Zephyr is](#1-what-zephyr-is)
2. [Releases, LTS and which version to use](#2-releases-lts-and-which-version-to-use)
3. [Architecture](#3-architecture)
4. [The four pillars: west, CMake, Kconfig, Devicetree](#4-the-four-pillars-west-cmake-kconfig-devicetree)
5. [Kernel essentials](#5-kernel-essentials)
6. [Possibilities: subsystems and features](#6-possibilities-subsystems-and-features)
7. [Peculiarities and gotchas](#7-peculiarities-and-gotchas)
8. [Hands-on learning path on the nRF52840 DK](#8-hands-on-learning-path-on-the-nrf52840-dk)
9. [Comparison with other embedded operating systems](#9-comparison-with-other-embedded-operating-systems)
10. [When (not) to choose Zephyr](#10-when-not-to-choose-zephyr)
11. [Glossary](#11-glossary)
12. [References](#12-references)

---

## 1. What Zephyr is

**Zephyr** is an open-source, scalable **real-time operating system (RTOS)** for resource-constrained devices. It is hosted by the **Linux Foundation** and licensed under **Apache 2.0**.

Key characteristics:

- **Scalable:** from about 8 KB of flash (a minimal kernel) up to multi-core systems with networking, file systems and graphics.
- **Multi-architecture:** Arm Cortex-M/A/R, RISC-V, x86, ARC, Xtensa, SPARC, plus a **native simulator** that runs on your host.
- **Huge hardware coverage:** 1000+ boards and many vendors (Nordic, NXP, ST, Infineon, Espressif, Silicon Labs, Intel, TI, …).
- **"Batteries included":** Bluetooth LE host + controller, IPv4/IPv6 networking, Thread (OpenThread), USB, file systems, shell, logging, power management, a DFU bootloader (MCUboot), a test framework and more. All of it lives in **one tree** with one build system.
- **Linux-style tooling:** Kconfig and Devicetree (both borrowed from Linux), CMake, and a meta-tool called **west**.
- **Vendor SDKs build on it:** Nordic's **nRF Connect SDK** is a downstream distribution of Zephyr. Others do the same, e.g. NXP's MCUXpresso SDK with Zephyr.

```mermaid
---
title: "pkg [model] ZephyrFamily [Upstream, fork and SDKs]"
---
flowchart LR
    UP["«package» Upstream Zephyr<br/>zephyrproject-rtos/zephyr"]
    SZ["«package» sdk-zephyr<br/>Nordic fork"]
    NCS["«package» nRF Connect SDK<br/>sdk-nrf + modules"]
    OTHER["«package» Other vendor SDKs<br/>and products"]
    SZ -.->|"«fork» + Nordic patches"| UP
    NCS -.->|"«import»"| SZ
    OTHER -.->|"«import»"| UP
    NCS -.->|"«contribute» upstream"| UP
```

---

## 2. Releases, LTS and which version to use

### 2.1 Upstream Zephyr release model

| Release | Date | EOL | Status (Nov 2026) |
|---|---|---|---|
| **Zephyr 4.5.0** | 2026-10-28 | 2027-10-28 | Latest stable |
| **Zephyr 4.4.0** | 2026-04-14 | 2027-04-12 | Stable (base of **NCS 3.4 LTS**) |
| **Zephyr 3.7.0 – LTS3** | 2024-07-26 | 2029-07-27 | Long-term support |
| **Zephyr 4.6 – LTS4** | planned April 2027 | — | Next LTS |
| Zephyr 5.0 … 5.4 (LTS5 = 5.4) | Oct 2027 → Oct 2029 | — | Planned, six-month cadence |

- Since 2026 Zephyr releases **every six months** (April and October).
- Regular releases are maintained for about **one year**, and LTS releases for **five years** (security and bug fixes, no new features).
- Each release ships **release notes** plus a **migration guide**. Reading the migration guide is mandatory when you upgrade, because APIs do change.

**Support windows (approx.)**

SysML has no timeline diagram, so the windows are a table:

| Release | Line | Supported from | Supported until | Status (Dec 2026) |
|---|---|---|---|---|
| 3.7 LTS3 | LTS | 2024-07-26 | 2029-07-27 | active |
| 4.6 LTS4 | LTS | 2027-04-15 (planned) | 2032-04-15 | planned |
| 4.4 (NCS 3.4 base) | stable | 2026-04-14 | 2027-04-12 | maintained |
| 4.5 | stable | 2026-10-28 | 2027-10-28 | latest |

### 2.2 nRF Connect SDK vs. upstream Zephyr

| Aspect | nRF Connect SDK v3.4.x LTS | Upstream Zephyr 4.5 |
|---|---|---|
| Zephyr base | 4.4 (Nordic fork) | 4.5 |
| Support period | 5 years (LTS branch) | ~1 year |
| nRF52840 support | ✅ (last NCS line that supports nRF52) | ✅ (community/upstream board) |
| BLE controller | **SoftDevice Controller** (Nordic, qualified) | Zephyr open-source controller (also works on nRF52) |
| Thread / Matter | Certified Nordic integrations, Matter SDK | OpenThread available, Matter not integrated |
| Extra libraries | Nordic libraries: DFU, NFC, ESB, Fast Pair, nRF Desktop, … | Generic Zephyr only |
| Toolchain install | `nrfutil sdk-manager` | Zephyr SDK + Python venv |

**Recommendation for this project:** use **NCS v3.4.x LTS** on the nRF52840 DK. Use upstream Zephyr only for experiments with newer features, and target **4.6 LTS4** if you ever migrate the nRF52840 projects off NCS.

---

## 3. Architecture

```mermaid
---
title: "pkg [model] Zephyr [Architecture layers]"
---
flowchart TB
    subgraph APP["«package» Application"]
        A1["main.c / threads / work items"]
    end
    subgraph SUB["«package» OS services and subsystems"]
        BT["Bluetooth<br/>host + controller"]
        NET["Networking<br/>IP, OpenThread, 802.15.4, sockets"]
        USB["USB device / host"]
        FS["File systems<br/>LittleFS, FAT / NVS / ZMS"]
        SET["Settings"]
        LOG["Logging"]
        SH["Shell"]
        PM["Power management"]
        MGMT["MCUmgr / DFU"]
        ZBUS["Zbus message bus"]
        SENS["Sensor API"]
    end
    subgraph KER["«package» Kernel"]
        SCHED["Scheduler and threads"]
        SYNC["Semaphores, mutexes,<br/>queues, events, pipes"]
        TIME["Timers / timeouts / tickless"]
        MEM["Heaps, slabs, memory domains (userspace)"]
        ISR["Interrupt handling"]
    end
    subgraph DRV["«package» Device driver model"]
        API["Generic APIs: GPIO, UART, SPI, I2C,<br/>ADC, PWM, flash, counter, …"]
        IMPL["Vendor drivers<br/>nrfx-based on Nordic"]
    end
    subgraph ARCH["«package» Architecture and SoC layer"]
        CPU["arch/arm (Cortex-M4F)"]
        SOC["soc/nordic/nrf52"]
        BOARD["boards/nordic/nrf52840dk"]
    end
    HW["«block» Hardware"]

    APP -.->|"«use»"| SUB
    APP -.->|"«use»"| KER
    APP -.->|"«use»"| API
    SUB -.->|"«use»"| KER
    SUB -.->|"«use»"| API
    IMPL -.->|"«realize»"| API
    IMPL -.->|"«use»"| SOC
    KER -.->|"«use»"| CPU
    CPU -.->|"«allocate»"| HW
    SOC -.->|"«allocate»"| HW
    BOARD -.->|"«configure» devicetree + Kconfig defaults"| DRV
```

Key ideas:

- **Single image:** kernel, drivers, subsystems and application are linked into **one binary**. Nothing is loaded dynamically by default; LLEXT, for loadable extensions, is the exception.
- **Configured at compile time:** what is not enabled is not compiled. This is how Zephyr scales down to small devices.
- **Hardware described as data:** boards and SoCs are described in **Devicetree**. Drivers are instantiated from it at **build time**.

---

## 4. The four pillars: west, CMake, Kconfig, Devicetree

```mermaid
---
title: "act [activity] ZephyrBuild [What each tool does]"
---
flowchart LR
    I((" ")):::initial --> WEST("west<br/>repos + build/flash/debug")
    WEST --> CMAKE("CMake<br/>orchestrate the build")
    CMAKE --> KCONFIG("Kconfig<br/>WHAT software is built<br/>prj.conf to .config")
    CMAKE --> DTS("Devicetree<br/>WHAT hardware exists<br/>.dts/.overlay to zephyr.dts")
    KCONFIG --> GEN["Generated headers<br/>autoconf.h<br/>devicetree_generated.h"]
    DTS --> GEN
    GEN --> CC("Compile and link")
    CC --> IMG["zephyr.elf / .hex"]
    IMG --> F(((" "))):::final
    classDef initial fill:#000,stroke:#000
    classDef final fill:#000,stroke:#000
```

### 4.1 west

- Manages a **multi-repo workspace** through `west.yml` manifests: `west init`, `west update`.
- Front end for build, flash and debug: `west build`, `west flash`, `west debug`, `west attach`.
- Extensible. NCS adds its own commands, e.g. `west ncs-sbom`.

### 4.2 Kconfig – *software configuration*

- Text files (`prj.conf`, `*.conf` overlays) set **symbols**, e.g. `CONFIG_BT=y`.
- The symbols are merged with board defaults and dependencies into `build/<app>/zephyr/.config`.
- In C, use `IS_ENABLED(CONFIG_FOO)` or `#if defined(CONFIG_FOO)`.
- Explore interactively with `west build -t menuconfig` / `guiconfig`.

### 4.3 Devicetree – *hardware description*

- `.dts` / `.dtsi` files describe SoCs and boards. **Overlays** (`boards/<board>.overlay` or `app.overlay`) let you change them without editing the SDK.
- **Bindings** (YAML) define which properties a node may have.
- C code accesses nodes through macros, resolved at **compile time**:

```c
#define LED0_NODE DT_ALIAS(led0)
static const struct gpio_dt_spec led = GPIO_DT_SPEC_GET(LED0_NODE, gpios);

const struct device *i2c = DEVICE_DT_GET(DT_NODELABEL(i2c0));
```

Example overlay that adds a BME280 sensor on I²C0 of the DK (Arduino header pins):

```dts
&i2c0 {
    status = "okay";
    bme280@76 {
        compatible = "bosch,bme280";
        reg = <0x76>;
    };
};
```

### 4.4 Sysbuild – *multi-image builds*

- Builds several images in one go: application + **MCUboot** + network core images on multi-core SoCs, etc.
- It is the default in NCS. Sysbuild options go into `sysbuild.conf` (prefix `SB_CONFIG_`).
- Pass options to a specific image with `-D<image>_<VAR>=…`.

### 4.5 Hardware Model v2 board names

Board targets look like `board/soc[/cpucluster][/variant]`, for example:

| Target | Meaning |
|---|---|
| `nrf52840dk/nrf52840` | nRF52840 DK, nRF52840 SoC |
| `nrf52840dk/nrf52811` | Same DK, emulating an nRF52811 |
| `nrf5340dk/nrf5340/cpuapp` | nRF5340 DK, application core |
| `native_sim` | Runs on your host as a Linux process |

---

## 5. Kernel essentials

### 5.1 Threads and scheduling

- **Priority-based preemptive scheduler.** A lower number means a higher priority.
  - **Negative priorities = cooperative threads.** They run until they yield or block.
  - **Non-negative priorities = preemptible threads.**
- Optional **time slicing** among equal-priority preemptible threads.
- Threads can be created statically (`K_THREAD_DEFINE`) or at run time (`k_thread_create`).
- **Tickless kernel:** no periodic tick while idle, which matters for low power.

```c
#define STACK_SIZE 1024
#define PRIO       5

void sensor_thread(void *a, void *b, void *c)
{
    while (1) {
        /* read sensor, publish */
        k_sleep(K_SECONDS(1));
    }
}

K_THREAD_DEFINE(sensor_tid, STACK_SIZE, sensor_thread, NULL, NULL, NULL,
                PRIO, 0, 0);
```

```mermaid
---
title: "stm [state machine] Thread [Zephyr thread states]"
---
stateDiagram-v2
    [*] --> Ready: k_thread_create / start
    Ready --> Running: [highest priority ready] / scheduler switches in
    Running --> Ready: preempted, k_yield()
    Running --> Pending: wait on sem, mutex, queue, k_sleep()
    Pending --> Ready: object signalled, timeout
    Running --> Suspended: k_thread_suspend()
    Suspended --> Ready: k_thread_resume()
    Running --> [*]: entry returns, k_thread_abort()
```

### 5.2 Kernel objects at a glance

| Need | Object | Notes |
|---|---|---|
| Signal an event / count | `k_sem` | Usable from ISRs (give) |
| Mutual exclusion | `k_mutex` | Priority inheritance; recursive; not from ISRs |
| Many event flags | `k_event` | Wait for any/all bits |
| Fixed-size messages | `k_msgq` | Copy semantics, ISR-safe put |
| Pointer FIFO/LIFO | `k_fifo` / `k_lifo` | Zero-copy, items need a reserved first word |
| Byte stream | `k_pipe` | — |
| Deferred work | `k_work`, `k_work_delayable` | Runs on the **system work queue** or your own queue. The main way to get out of ISR context. |
| Timers | `k_timer` | Callback runs in ISR context |
| Publish/subscribe | **Zbus** | Decouples modules; observers/listeners |
| Memory | `k_heap`, `k_mem_slab`, `sys_heap` | Prefer static/slab allocation in embedded |

### 5.3 Interrupts → threads pattern

```mermaid
---
title: "sd [interaction] IrqToThread [Deferring work out of an ISR]"
---
sequenceDiagram
    participant HW as irq : Peripheral
    participant ISR as isr : GpioCallback
    participant WQ as sysworkq : WorkQueue
    participant T as app : Thread

    HW->>ISR: interrupt
    ISR->>WQ: k_work_submit(&work)
    ISR-->>HW: return quickly
    WQ->>WQ: work handler runs (thread context)
    WQ->>T: k_msgq_put() / zbus_chan_pub()
    T->>T: process data, may block safely
```

Rule: **keep ISRs short.** No blocking calls and no logging floods in ISR context.

---

## 6. Possibilities: subsystems and features

| Area | What Zephyr gives you | Relevance on nRF52840 |
|---|---|---|
| **Bluetooth LE** | Host (GAP, GATT, SMP), controller, LE Audio, Mesh, Direction Finding, Periodic Advertising | ⭐ Core use case. NCS uses the SoftDevice Controller. |
| **IEEE 802.15.4 / Thread** | 802.15.4 L2, OpenThread integration | ⭐ Thread end devices and routers, RCP |
| **Matter** | via NCS (Matter SDK integration) | ⭐ Matter over Thread devices |
| **Networking** | IPv4/IPv6, UDP/TCP, BSD sockets, CoAP, MQTT, LwM2M, HTTP, DNS | Over Thread (6LoWPAN) or BLE IPSP |
| **USB** | `usbd` (new stack): CDC-ACM, HID, MSC, DFU, audio | ⭐ Native USB on J3 |
| **Storage** | Flash map, **NVS**, **ZMS**, LittleFS, FAT FS, **Settings** subsystem | Persist config, bonding keys; external QSPI flash |
| **DFU / bootloader** | **MCUboot**, image management via **MCUmgr/SMP** (BLE, UART, USB) | ⭐ OTA updates over BLE |
| **Logging** | Deferred/immediate logging, multiple backends (UART, RTT), runtime filtering, dictionary logging | Debugging |
| **Shell** | Interactive CLI with tab completion; many built-in commands | Bring-up, testing |
| **Power management** | Tickless idle, system & device runtime PM | Coin-cell / battery products |
| **Sensors** | Unified sensor API, 100+ drivers; new async/RTIO sensor API | I²C/SPI sensors on the Arduino headers |
| **Input** | Input subsystem (buttons, keyboards, touch, encoders) | Buttons, QDEC |
| **Display / GUI** | Display API, **LVGL** integration, CFB | Small displays via SPI/I²C |
| **Audio** | I²S, DMIC (PDM), codecs, LE Audio | PDM mic on nRF52840 |
| **Security** | PSA Crypto API (Mbed TLS / Oberon / CryptoCell), TF-M (on v8-M), secure storage | CryptoCell-310 acceleration |
| **Userspace / MPU** | Thread isolation, memory domains, syscalls | Cortex-M4 MPU available |
| **C library / C++ / POSIX** | Picolibc (default), newlib, minimal libc; C++17/20; POSIX subset (pthreads, etc.) | Portability |
| **Rust** | Experimental upstream Zephyr Rust support module | Experiments |
| **Testing & CI** | **Ztest**, **Twister** test runner, **native_sim**, emulators, code coverage, static analysis | Unit tests without hardware |
| **Debugging & tracing** | GDB, thread-aware debugging, core dump, **Tracing** (SEGGER SystemView, Percepio, CTF), thread analyzer | Performance & stack analysis |
| **LLEXT** | Loadable extensions (ELF modules loaded at run time) | Advanced, optional |

### 6.1 Possibility map

```mermaid
---
title: "pkg [model] ZephyrOnNrf52840 [Feature areas]"
---
flowchart LR
    subgraph Z["«package» Zephyr on nRF52840"]
        subgraph CON["«package» Connectivity"]
            C1["BLE peripheral/central"]
            C2["BT Mesh"]
            C3["Thread / OpenThread"]
            C4["Matter over Thread"]
            C5["802.15.4 raw"]
            C6["USB device"]
        end
        subgraph DAT["«package» Data and storage"]
            D1["Settings"]
            D2["NVS / ZMS"]
            D3["LittleFS on QSPI"]
        end
        subgraph REL["«package» Reliability"]
            R1["MCUboot"]
            R2["MCUmgr OTA"]
            R3["Watchdog"]
            R4["Core dump"]
        end
        subgraph DEV["«package» Developer tools"]
            T1["Shell"]
            T2["Logging RTT/UART"]
            T3["Tracing"]
            T4["native_sim"]
            T5["Ztest + Twister"]
        end
        subgraph PER["«package» Peripherals"]
            P1["GPIO / Input"]
            P2["I2C / SPI sensors"]
            P3["ADC / PWM"]
            P4["PDM / I2S audio"]
        end
        subgraph LP["«package» Low power"]
            L1["Tickless idle"]
            L2["Device runtime PM"]
            L3["System OFF + wakeup"]
        end
    end
```

---

## 7. Peculiarities and gotchas

These are the things that typically cost newcomers hours.

### 7.1 Configuration

1. **Kconfig silently drops options with unmet dependencies.** You write `CONFIG_FOO=y`, it has `depends on BAR`, and you get only a warning (if anything). **Always check `build/<app>/zephyr/.config`** or use `menuconfig`.
2. **Two configuration languages for two concerns.** *Hardware* (pins, buses, addresses) belongs in **Devicetree**. *Software features* belong in **Kconfig**. Mixing them up is the most common beginner mistake.
3. **Devicetree is compile-time only.** You can't query "which I²C devices exist" at run time the way you would on Linux. It is all macros.
4. **Cryptic devicetree errors:**
   - `undefined reference to '__device_dts_ord_42'` → the node is `status = "disabled"` or its driver's Kconfig option is not enabled.
   - Long macro expansion errors from `DT_*` macros → usually a typo in a node label, alias or property name. Check the generated `zephyr.dts`.
5. **Board overlays are picked up by file name.** `boards/nrf52840dk_nrf52840.overlay` (slashes in the board target become underscores) applies automatically, and `app.overlay` applies to all boards.
6. **Stale builds.** After changing the board, overlays, sysbuild settings or the SDK version, do a **pristine build** (`-p always`).

### 7.2 Runtime

7. **Stack sizes are static, and overflows are a top crash cause.** Enable `CONFIG_HW_STACK_PROTECTION`, `CONFIG_THREAD_ANALYZER`, and size stacks for the worst case, including logging and printf.
8. **The system work queue is shared.** One blocking work item (e.g. a long flash erase) delays BLE-related work and everything else. Use your **own work queue** for slow jobs.
9. **No blocking in ISRs or `k_timer` callbacks.** They run in interrupt context. Hand work off to a work item or thread.
10. **Logging is deferred by default.** Messages are processed later by a logging thread, so on a crash the last lines may be missing. Use `CONFIG_LOG_MODE_IMMEDIATE=y` while hunting crashes, and remember it changes timing.
11. **`main()` is just a thread.** Returning from `main()` does **not** stop the system. Other threads keep running.
12. **Cooperative vs. preemptive priorities.** Negative priorities never get preempted by other threads, which is great for determinism and dangerous if a thread forgets to yield.
13. **Timing APIs need `k_timeout_t`.** Write `k_sleep(K_MSEC(10))` instead of `k_sleep(10)`, or use `k_msleep(10)`.

### 7.3 Ecosystem and process

14. **APIs evolve every release.** Zephyr is not API-frozen between minor versions. Examples: the HWMv2 board naming in 3.7/4.0, the new USB device stack, the sensor API rework, renamed macros. **Read the migration guide** when you upgrade, and pin versions with west.
15. **Vendor fork vs. upstream.** NCS uses `sdk-zephyr`, a fork with extra patches. Code written for NCS usually runs on upstream Zephyr, but not always, e.g. SoftDevice Controller or `nrf/` libraries. Do not mix documentation from both without checking the version.
16. **nRF52 life cycle in NCS.** NCS v3.4.x LTS is the **last** NCS line that supports nRF52. For the nRF52840 DK, stay on 3.4.x. Moving to newer NCS means changing chips (e.g. nRF54L15).
17. **Big workspaces.** A full NCS checkout is several GB. Expect long first `west update` runs and slow first builds.
18. **Build output naming with sysbuild.** The app image is in `build/<app-dir-name>/zephyr/`, not `build/zephyr/`. Scripts written for older (non-sysbuild) builds break.
19. **Licensing.** The kernel is Apache 2.0. Some modules carry other licenses (BSD, MIT, and vendor licenses such as Nordic's 5-Clause for some binaries/libraries). Check `west ncs-sbom` (NCS) or the module licenses before shipping.

### 7.4 Debugging decision tree

```mermaid
---
title: "act [activity] Troubleshoot [Something does not work]"
---
flowchart TD
    I((" ")):::initial --> Q1{"Does it build?"}
    Q1 -->|"[no]"| B1{"Error mentions<br/>__device_dts_ord / DT_ macro?"}
    B1 -->|"[yes]"| F1("Check zephyr.dts: node status = okay,<br/>labels/aliases, driver Kconfig enabled")
    B1 -->|"[no]"| F2("Check .config for dropped symbols,<br/>pristine build: -p always")
    Q1 -->|"[yes]"| Q2{"Any console output?"}
    Q2 -->|"[no]"| F3("Check tty / baud / UART vs RTT backend,<br/>CONFIG_LOG_MODE_IMMEDIATE, west debug")
    Q2 -->|"[yes]"| Q3{"Crash or fault dump?"}
    Q3 -->|"[yes]"| F4("addr2line on PC, raise stack sizes,<br/>thread analyzer and HW stack protection")
    Q3 -->|"[no]"| F5("Feature silent: verify .config,<br/>check return codes, debug log level for the module")
    F1 --> F(((" "))):::final
    F2 --> F
    F3 --> F
    F4 --> F
    F5 --> F
    classDef initial fill:#000,stroke:#000
    classDef final fill:#000,stroke:#000
```

---

## 8. Hands-on learning path on the nRF52840 DK

The prerequisite is a working setup from **doc 00** (NCS v3.4.x, `nrf52840dk/nrf52840`).

| # | Topic | Sample(s) to study / modify | You learn |
|---|---|---|---|
| 1 | Hello world, blinky | `zephyr/samples/hello_world`, `zephyr/samples/basic/blinky` | Build/flash flow, devicetree aliases |
| 2 | Buttons & interrupts | `zephyr/samples/basic/button` | GPIO callbacks, ISR → work queue |
| 3 | Threads & sync | `zephyr/samples/synchronization`, `basic/threads` | Scheduling, semaphores, priorities |
| 4 | Logging & shell | `zephyr/samples/subsys/logging/*`, `subsys/shell/shell_module` | Debug tooling |
| 5 | Kconfig & DT deep dive | Your starter + `menuconfig`, custom overlay with a sensor | Configuration model |
| 6 | Sensors over I²C | `zephyr/samples/sensor/bme280` (with overlay) | Driver model, sensor API |
| 7 | Persistent storage | `zephyr/samples/subsys/settings`, `subsys/nvs` | Settings, NVS on flash |
| 8 | BLE peripheral | `nrf/samples/bluetooth/peripheral_lbs`, `peripheral_uart` | GATT services, connections |
| 9 | USB | `zephyr/samples/subsys/usb/cdc_acm`, `usb/hid-*` | Native USB stack |
| 10 | DFU | `nrf/samples/dfu/smp_svr` + MCUboot via sysbuild | Bootloader, OTA |
| 11 | Thread / Matter | `nrf/samples/openthread/cli`, `nrf/samples/matter/light_bulb` | Mesh networking, smart home |
| 12 | Testing | `zephyr/samples/subsys/testsuite/*`, Twister on `native_sim` | Unit tests & CI without hardware |
| 13 | Low power | `zephyr/samples/boards/nordic/system_off` + PPK2 | PM, current profiling |

Nordic's **free online courses** (Nordic Developer Academy) cover steps 1–10 in depth: *nRF Connect SDK Fundamentals*, *Intermediate*, *Bluetooth Low Energy Fundamentals*.

Quick checks that need no hardware:

```bash
# Run a sample on the host (Linux; on macOS use a Linux VM/container, native_sim is Linux-only)
west build -b native_sim zephyr/samples/hello_world -p always
west build -t run

# Run tests with Twister (builds & runs on emulated/native targets)
west twister -T zephyr/samples/hello_world -p native_sim
```

> ⚠️ **macOS peculiarity:** `native_sim` and most of Twister's native targets require a **Linux** host. On macOS, run them in a Linux container or VM (e.g. Docker/OrbStack/UTM with the Zephyr CI image), or in CI.

---

## 9. Comparison with other embedded operating systems

### 9.1 Overview table

| | **Zephyr** | **FreeRTOS** | **Eclipse ThreadX** (ex Azure RTOS) | **Apache NuttX** | **RIOT OS** | **Embassy (Rust)** | **Bare metal / nRF5 SDK** | **Mbed OS** |
|---|---|---|---|---|---|---|---|---|
| Type | Full RTOS + ecosystem | RTOS kernel (+ libraries) | RTOS + middleware suite | POSIX-like RTOS ("tiny Unix") | IoT OS | Async Rust framework (executor + HALs) | No OS / super-loop + SoftDevice | RTOS + framework |
| License | Apache 2.0 | MIT | MIT | Apache 2.0 | LGPL 2.1 | MIT / Apache 2.0 | Nordic 5-Clause | Apache 2.0 |
| Governance | Linux Foundation | AWS | Eclipse Foundation | Apache Software Foundation | Community (academic roots) | Community | Nordic | Arm – **end-of-life (July 2026)** |
| Min. footprint | ~8 KB flash (kernel); real apps 30–300 KB | ~5–10 KB | ~2 KB+ | ~32 KB+ | ~5 KB+ | Very small (no OS) | Smallest | ~50 KB+ |
| Configuration | Kconfig + Devicetree | `FreeRTOSConfig.h` | Header defines | Kconfig (Linux-style) | Make variables / modules | Cargo features | Manual / `sdk_config.h` | JSON (`mbed_app.json`) |
| Driver model | Unified, devicetree-driven, large | None (vendor HALs) | Limited (vendor HALs, USBX, FileX, NetX) | POSIX device files (`/dev/...`) | Unified "periph" API | `embassy-nrf` / HAL traits | nrfx | Unified (deprecated) |
| BLE on nRF52840 | ✅ Native (host + controller / SoftDevice Controller) | Via vendor SDK only | Via vendor SDK only | ✅ (NimBLE port, less mature) | ✅ (NimBLE) | ✅ (`nrf-softdevice` / `trouble`) | ✅ SoftDevice S140 | ✅ (Cordio) – EOL |
| Thread / Matter | ✅ OpenThread, Matter (via NCS) | Via vendor SDKs | Limited | Partial | OpenThread pkg | Experimental | Legacy Thread SDK (deprecated) | ❌ |
| Networking | Full IP stack, sockets, CoAP/MQTT/LwM2M | FreeRTOS+TCP, lwIP | NetX Duo | Full POSIX networking | GNRC, lwIP | `embassy-net` (smoltcp) | Minimal | lwIP / Nanostack |
| Bootloader / DFU | MCUboot + MCUmgr built in | External | External | Built-in options | riotboot | `embassy-boot` | Nordic DFU | Built-in (EOL) |
| Safety/security certs | Ongoing IEC 61508 effort, PSA Certified paths | **SafeRTOS** (commercial derivative) certified | IEC 61508, ISO 26262 certified (historic) | ❌ | ❌ | ❌ | n/a | ❌ |
| Testing | Ztest, Twister, `native_sim` | Vendor / own | Own | `sim` target, OSTest | Native port, CI | `cargo test`, host tests | Own | Greentea (EOL) |
| Learning curve | **Steep** (Kconfig + DT + west) | **Gentle** | Moderate | Moderate (easy if you know Linux) | Moderate | Steep if new to Rust/async | Gentle at first, hard to scale | Gentle |
| Vendor backing | Very broad (Nordic, NXP, ST, Intel, Google, Meta, …) | Very broad | Broad (historically Microsoft/Express Logic) | Sony, Xiaomi, others | Academic + industry | Community | Nordic only | None anymore |
| Best for | Connected products, multi-protocol, long-lived codebases | Simple RTOS needs, maximum portability, AWS IoT | Certified / deterministic systems | Linux-like apps, POSIX portability, drones (PX4) | Research, low-power IoT | Safety-by-language, modern async firmware | Tiny, single-purpose legacy designs | ❌ New projects |

### 9.2 Positioning

SysML has no positioning chart, so the qualitative scores are a table. Ecosystem runs from 0 (kernel only) to 1 (full ecosystem: drivers, stacks, tools). Learning curve runs from 0 (gentle) to 1 (steep).

| OS | Ecosystem | Learning curve | Position |
|---|---|---|---|
| Zephyr | 0.88 | 0.80 | Powerful but demanding |
| NuttX | 0.70 | 0.55 | Powerful but demanding |
| Embassy (Rust) | 0.55 | 0.78 | Powerful but demanding |
| RIOT | 0.60 | 0.50 | Productive platform (on the line) |
| Mbed OS (EOL) | 0.65 | 0.22 | Productive platform |
| ThreadX | 0.50 | 0.42 | Between simple and productive |
| FreeRTOS | 0.22 | 0.20 | Simple and minimal |
| Bare metal | 0.08 | 0.35 | Simple and minimal |

### 9.3 Head-to-head notes

**Zephyr vs. FreeRTOS**
- FreeRTOS is *just a kernel* (plus optional libraries). You bring drivers (vendor HAL), BLE stack, build system and bootloader yourself. Zephyr bundles all of it with one configuration model.
- FreeRTOS is easier to learn and to drop into an existing project. Zephyr pays off as the product grows: more peripherals, protocols, OTA, tests.
- On Nordic chips, **all modern Nordic stacks (BLE controller, Thread, Matter) ship for Zephyr/NCS only.** FreeRTOS would mean the legacy nRF5 SDK, which is maintenance only.

**Zephyr vs. ThreadX**
- ThreadX has a very small, deterministic kernel and a history of safety certifications. It is MIT-licensed under Eclipse since 2024.
- It has a much smaller set of supported boards and connectivity stacks, and no first-class Nordic support.

**Zephyr vs. NuttX**
- NuttX aims at **POSIX compliance**: files, `/dev`, `fork`-like APIs, NSH shell. It feels like small Linux, which is great for porting Unix software (e.g. PX4 autopilot).
- Zephyr has more vendors, a stronger wireless story on Nordic, and a larger contributor base.

**Zephyr vs. RIOT**
- Both target IoT. RIOT has a friendly native port and research-grade networking (GNRC). Zephyr has a larger industrial ecosystem, vendor SDKs and LTS releases.

**Zephyr vs. Embassy (Rust)**
- Embassy gives memory safety and modern `async/await` firmware with very small footprints. `embassy-nrf` supports the nRF52840 well, and BLE is available via `nrf-softdevice` or the newer `trouble` host.
- The ecosystem is younger: no certified Thread/Matter stacks, and fewer drivers. Choose it if your team is Rust-first.

**Zephyr vs. bare metal / nRF5 SDK**
- Bare metal is smallest and simplest for one job. It gets painful once you need several concurrent activities, OTA and multiple protocols.
- The nRF5 SDK is in maintenance mode, so it is not a basis for new work.

**Zephyr vs. Mbed OS**
- Mbed OS reached end-of-life (Arm, July 2026). Migrate existing Mbed projects to Zephyr (or FreeRTOS).

**Zephyr vs. embedded Linux**
- Different class: Linux needs an MMU and tens of MB of RAM, so it does not fit the nRF52840. Zephyr deliberately borrows Linux concepts (Kconfig, devicetree, a driver model), which makes moving between the two easier.

### 9.4 Selection flow

```mermaid
---
title: "act [activity] ChooseOs [OS for an MCU project]"
---
flowchart TD
    I((" ")):::initial --> N{"Nordic nRF chip +<br/>BLE / Thread / Matter?"}
    N -->|"[yes]"| Z("Use Zephyr via nRF Connect SDK")
    N -->|"[no]"| C{"Functional safety<br/>certification required now?"}
    C -->|"[yes]"| T("Use SafeRTOS / ThreadX (certified)<br/>or a commercial RTOS")
    C -->|"[no]"| R{"Team is Rust-first?"}
    R -->|"[yes]"| E("Use Embassy")
    R -->|"[no]"| P{"Need POSIX / Unix<br/>software portability?"}
    P -->|"[yes]"| X("Use NuttX")
    P -->|"[no]"| K{"Just a small kernel,<br/>vendor HAL is enough?"}
    K -->|"[yes]"| FR("Use FreeRTOS")
    K -->|"[no]"| Z2("Use Zephyr, upstream or vendor SDK")
    Z --> F(((" "))):::final
    T --> F
    E --> F
    X --> F
    FR --> F
    Z2 --> F
    classDef initial fill:#000,stroke:#000
    classDef final fill:#000,stroke:#000
```

---

## 10. When (not) to choose Zephyr

**Choose Zephyr when:**
- You build connected products (BLE, Thread, Matter, IP) on Nordic, NXP, ST and similar MCUs.
- You want **one codebase across several boards and vendors** (devicetree makes porting mostly configuration).
- You need OTA, a bootloader, persistent settings, a shell, logging and tests without integrating ten separate projects.
- You value long-term maintenance: LTS releases, a security process and CVE handling.

**Think twice when:**
- The device is tiny and single-purpose (a few KB of flash): bare metal or FreeRTOS may be simpler.
- You need certified functional safety **today** and cannot wait for Zephyr's certification effort.
- The team has no time for the initial learning curve (Kconfig + devicetree + west), and the project is a short-lived prototype.

---

## 11. Glossary

| Term | Meaning |
|---|---|
| **NCS** | nRF Connect SDK – Nordic's Zephyr-based SDK |
| **west** | Zephyr's meta-tool for repositories, build, flash and debug |
| **Kconfig** | Software configuration system (`CONFIG_*` symbols) |
| **Devicetree (DT)** | Data structure describing hardware; compiled into C macros |
| **Overlay** | File that modifies DT (`.overlay`) or Kconfig (`.conf`) without touching the SDK |
| **Binding** | YAML schema defining valid properties for a DT `compatible` |
| **Sysbuild** | Multi-image build system (app + bootloader + …) |
| **HWMv2** | Hardware Model v2 – board naming `board/soc[/cluster][/variant]` |
| **MCUboot** | Secure bootloader used for DFU/OTA |
| **MCUmgr / SMP** | Device-management protocol (image upload, shell, stats) |
| **NVS / ZMS** | Flash key-value storage backends |
| **Zbus** | Zephyr's in-process publish/subscribe message bus |
| **Twister** | Zephyr's test runner |
| **native_sim** | Board target that runs Zephyr as a Linux host process |
| **SoftDevice Controller** | Nordic's qualified BLE link-layer used in NCS |
| **LTS** | Long-term support release |

---

## 12. References

- Zephyr Project – https://zephyrproject.org
- Zephyr documentation & Getting Started Guide – https://docs.zephyrproject.org/latest/develop/getting_started/index.html
- Zephyr releases & support windows – https://docs.zephyrproject.org/latest/releases
- Zephyr 4.3 → 4.5 release notes and migration guides – https://docs.zephyrproject.org/latest/releases/index.html
- nRF Connect SDK v3.4.0 release notes – https://nrfconnectdocs.nordicsemi.com/ncs/latest/nrf/releases_and_maturity/releases/release-notes-3.4.0.html
- NCS long-term support releases – https://nrfconnectdocs.nordicsemi.com/ncs/latest/nrf/releases_and_maturity/ncs_release_model/lts_releases.html
- Nordic blog: "nRF Connect SDK gets Long-term support with version 3.4.0" – https://devzone.nordicsemi.com/nordic/nordic-blog/b/blog/posts/nrf-connect-sdk-gets-long-term-support-with-version-3-4-0
- Zephyr board page: nRF52840 DK – https://nrfconnectdocs.nordicsemi.com/ncs/latest/zephyr/boards/nordic/nrf52840dk/doc/index.html
- Nordic Developer Academy (free courses) – https://academy.nordicsemi.com
- FreeRTOS – https://www.freertos.org · Eclipse ThreadX – https://threadx.io · Apache NuttX – https://nuttx.apache.org · RIOT – https://www.riot-os.org · Embassy – https://embassy.dev
