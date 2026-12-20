# Software architecture – nRF52840 starter

> **Scope:** the code and configuration in `app/` (v0.1.0) and how they sit on Zephyr and the nRF Connect SDK. The hardware and the outside world are in [System architecture](system-architecture.md).

---

## 1. Layers

```mermaid
flowchart TB
    subgraph APP["Application – app/src (ours)"]
        MAIN["main.c<br/>init · heartbeat loop · button handler"]
        BLEC["ble.c<br/>ble_start(): beacon<br/>(built only with CONFIG_BT)"]
    end
    subgraph ZEPHYR["Zephyr RTOS v4.4 (NCS fork) – ncs/zephyr"]
        K["Kernel<br/>threads, k_msleep, ISRs"]
        GPIO["GPIO API<br/>gpio_dt_spec"]
        LOG["Logging<br/>deferred mode"]
        BTH["Bluetooth host<br/>GAP, advertising"]
    end
    subgraph NCS["nRF Connect SDK – ncs/nrf, nrfxlib"]
        SDC["SoftDevice Controller<br/>(BLE link layer)"]
        MPSL["MPSL<br/>radio and clock scheduling"]
    end
    subgraph HAL["nrfx drivers + devicetree"]
        NRFX["GPIO/GPIOTE · UARTE · CLOCK · RADIO"]
    end
    MAIN --> GPIO & LOG & K
    MAIN -.->|CONFIG_BT| BLEC
    BLEC --> BTH --> SDC --> MPSL
    GPIO & LOG --> NRFX
    SDC --> NRFX
```

Rules that keep these layers apart:

- **The app never touches registers or nrfx directly.** It uses Zephyr APIs, with pins and devices from devicetree (`GPIO_DT_SPEC_GET(DT_ALIAS(...))`).
- **The app never edits SDK or board files.** Board changes go in `app/boards/*.overlay`. Feature switches go in Kconfig (`prj.conf`, `overlay-*.conf`).
- **A feature that is switched off is not compiled at all.** `CMakeLists.txt` adds `ble.c` only when `CONFIG_BT=y` (`target_sources_ifdef`), and `main.c` calls it under `#if defined(CONFIG_BT)`.

---

## 2. Modules

| Module | File | Responsibility | Public interface | Depends on |
|---|---|---|---|---|
| app | `src/main.c` | Boot log, GPIO set-up, heartbeat LED, button → LED2 toggle, start BLE | `main()` | GPIO, logging, kernel, `ble_start()` |
| ble | `src/ble.c` | Turn on the BLE stack and start non-connectable advertising with the device name | `int ble_start(void)`: 0 or a negative errno | Bluetooth host |

Each module registers its own log module (`LOG_MODULE_REGISTER(app, …)` and `LOG_MODULE_REGISTER(ble, …)`), so each log line shows its source: `<inf> app: …`, `<inf> ble: …`.

`ble_start()` is declared in `main.c`. When a second caller or a second function appears, move the declaration into `src/ble.h`. See [guidelines § 4](guidelines.md#4-code-conventions).

---

## 3. Runtime: threads and interrupts

| Context | Priority | Created by | Does |
|---|---|---|---|
| `main` thread | 0 (preemptible) | Zephyr | `main()`: init, then toggles LED1 every 500 ms forever |
| GPIOTE interrupt | ISR | GPIO driver | Calls `button_pressed()`: toggles LED2, queues a log message |
| `logging` thread | low, preemptible | logging subsystem | Formats queued log messages and writes them to UART or RTT |
| `sysworkq` | −1 (cooperative) | Zephyr | Driver and stack deferred work |
| `idle` | lowest | Zephyr | Sleeps the CPU (WFE) when nothing is ready |
| BT RX, BT TX, MPSL work | 8 / 7 / – (cooperative) | Bluetooth host, MPSL (`ble` only) | HCI events, controller and radio timing |
| Radio, RTC, timer ISRs | high, zero latency | SoftDevice Controller, MPSL (`ble` only) | Radio events; must never be blocked |

Why it fits together:

- **Logging is deferred** (`CONFIG_LOG_MODE_DEFERRED=y`). `LOG_INF` only copies the message into a 1 KB buffer. That is why the button ISR may log. If messages come faster than the logging thread empties the buffer, the oldest are dropped (`LOG_MODE_OVERFLOW`). Logs are lost; the system does not block.
- **The heartbeat sleeps.** `k_msleep(500)` hands the CPU to the other threads and the idle thread, so nothing busy-waits.
- **The ISR is short.** One GPIO toggle and one deferred log. Anything longer belongs in a work item (`k_work_submit`) or a thread.

---

## 4. Boot and main flow

```mermaid
sequenceDiagram
    participant HW as Reset
    participant Z as Zephyr init
    participant M as main()
    participant B as ble_start()
    participant I as Button ISR
    HW->>Z: clocks, MPU, stack protection
    Z->>Z: drivers by init level (GPIO, UART, clock, …)
    Z->>Z: print "*** Booting My Application v0.1.0-<sha> ***" + NCS/Zephyr banners
    Z->>M: start main thread
    M->>M: LOG "nRF52840 starter v0.1.0 on nrf52840dk/nrf52840"
    M->>M: io_init(): check GPIO ready, configure LEDs, button IRQ on press edge
    alt io_init fails
        M-->>M: LOG_ERR "GPIO device not ready", return (LEDs stay off)
    end
    opt CONFIG_BT
        M->>B: bt_enable(), bt_le_adv_start(NCONN)
        B-->>M: 0, or error logged ("BLE start failed"), main goes on
    end
    loop every 500 ms
        M->>M: toggle LED1, k_msleep(500)
    end
    I-->>I: on Button 1 press: toggle LED2, LOG "Button 1 pressed"
```

Error policy as coded:

| Failure | Behaviour | Visible as |
|---|---|---|
| GPIO not ready | `main()` returns; no heartbeat | `<err> app: GPIO device not ready`, LED1 does not blink |
| BLE enable or advertising fails | Logged; LEDs and button keep working | `<err> ble: …` then `<err> app: BLE start failed` |
| Fault (hard fault, stack overflow, assert) | Halts and prints the fault dump (`CONFIG_RESET_ON_FATAL_ERROR=n`) | Fault dump on the console; LEDs freeze |

---

## 5. Configuration model

```text
Kconfig (what is built and how)         Devicetree (which hardware, where)
─────────────────────────────           ─────────────────────────────────
prj.conf              base               ncs/zephyr/boards/nordic/nrf52840dk/…   board (read-only)
overlay-<feature>.conf feature switch    app/boards/nrf52840dk_nrf52840.overlay  our changes
sysbuild.conf         images (MCUboot)
VERSION               → APP_VERSION_STRING
            ↓                                          ↓
   build/<p>/app/zephyr/.config            build/<p>/app/zephyr/zephyr.dts      ← the truth
```

The files in `app/` are requests. The `.config` and `zephyr.dts` in the build folder show what the build really used. Kconfig drops a line it can't satisfy (for example a missing dependency) with only a warning, so check `.config` after a change.

---

## 6. Known gaps in the code

These are fine for a starter but must be fixed before the code grows. They are listed so nobody copies them as patterns:

| Where | Gap | Fix when it matters |
|---|---|---|
| `main.c` `io_init()` | Return values of `gpio_pin_configure_dt`, `gpio_pin_interrupt_configure_dt` and `gpio_add_callback` are ignored | Check each and return the error |
| `main.c` button | No debounce; one press can toggle LED2 twice | Debounce with a `k_work_delayable` (for example 20 ms) |
| `main.c` | `ble_start()` declared inline instead of in a header | Add `src/ble.h` |
| `ble.c` | Advertising only; no GATT services, no connections | Next milestone with a connectable peripheral |
| Whole app | No unit tests | Add Twister/ztest tests for logic that is not just GPIO |
