# app/ – nRF52840 starter firmware

A Zephyr application for the nRF52840 DK, built with nRF Connect SDK v3.4.2. Version **0.1.0**.

**What it does:** LED1 blinks every 500 ms. Button 1 toggles LED2 and logs it. Logs go to the UART console, or to RTT in the `rtt` build. The `ble` build also advertises as `nRF52840-Starter`.

| Read | For |
|---|---|
| [docs/system-architecture.md](docs/system-architecture.md) | Board, pins, interfaces, memory, presets, build flow |
| [docs/software-architecture.md](docs/software-architecture.md) | Layers, modules, threads and interrupts, boot flow, error handling, known gaps |
| [docs/guidelines.md](docs/guidelines.md) | How to change the firmware: where things go, conventions, build, verify, merge |
| [../docs/03 § 4](../docs/03-toolchain-setup.md#4-daily-use) | Every build, flash and debug command |
| [../docs/04](../docs/04-verification.md) | The V1–V8 checks that approve a change |

---

## Walkthrough: what is inside

```text
app/
├── README.md                ← you are here
├── docs/                    ← architecture and guidelines for this firmware
├── CMakeLists.txt           ← which source files are built
├── CMakePresets.json        ← the three build variants: plain, ble, rtt
├── VERSION                  ← firmware version → APP_VERSION_STRING
├── prj.conf                 ← base Kconfig, used by every preset
├── overlay-ble.conf         ← adds BLE advertising (ble preset)
├── overlay-rtt.conf         ← moves logs from UART to RTT (rtt preset)
├── sysbuild.conf            ← which images are built (MCUboot off)
├── boards/
│   └── nrf52840dk_nrf52840.overlay   ← our devicetree changes to the DK
└── src/
    ├── main.c               ← start-up, LEDs, button, heartbeat loop
    └── ble.c                ← BLE beacon (only compiled with CONFIG_BT)
```

### `CMakeLists.txt` – what gets compiled

Finds Zephyr through `ZEPHYR_BASE` (set by `scripts/env.sh`) and names the project `nrf52840_starter`. `main.c` is always built. `ble.c` is added only when `CONFIG_BT=y`, with `target_sources_ifdef`. A build without BLE therefore contains no BLE code at all.

### `CMakePresets.json` – the build variants

A hidden `base` preset sets the board (`nrf52840dk/nrf52840`), the Ninja generator, and the output folder `build/<preset>/`. Three presets inherit from it:

| Preset | Extra config | Result |
|---|---|---|
| `plain` | – | UART console and logs |
| `ble` | `overlay-ble.conf` | + non-connectable BLE advertising |
| `rtt` | `overlay-rtt.conf` | Logs over RTT, UART console off |

Build one with `cmake -S "$SYSBUILD_DIR" --preset <p> --fresh && cmake --build build/<p>`.

### `VERSION` – the firmware version

Major 0, minor 1, patch 0. The build turns it into `APP_VERSION_STRING` ("0.1.0"), which `main.c` logs at boot. NCS also prints it in the first boot line: `*** Booting My Application v0.1.0-<git sha> ***`. Change it only in a release merge request.

### `prj.conf` – base configuration

| Group | Symbols | Why |
|---|---|---|
| Basics | `GPIO`, `LOG` (level 3 = info), `SERIAL`, `CONSOLE`, `UART_CONSOLE` | LEDs and button; logs and console over UART |
| Robustness | `ASSERT`, `HW_STACK_PROTECTION`, `THREAD_NAME` | Catch bugs early; thread names appear in fault dumps |
| Stack | `MAIN_STACK_SIZE=2048` | Room for logging calls from `main()` |
| Faults | `RESET_ON_FATAL_ERROR=n` | A fault stops and prints the dump instead of rebooting silently |

### `overlay-ble.conf` – BLE beacon

Turns on Bluetooth (`CONFIG_BT`) in the broadcaster role only and sets the device name `nRF52840-Starter`. NCS uses its SoftDevice Controller for the radio.

### `overlay-rtt.conf` – logs over RTT

Turns off the UART console and UART log backend and turns on SEGGER RTT for both. Logs then travel over the debug cable (SWD), without the UART. Read them with `west rtt -d build/rtt -r jlink`.

### `sysbuild.conf` – images

`SB_CONFIG_BOOTLOADER_MCUBOOT=n`: only the application is built, so the output is `build/<p>/app/zephyr/zephyr.hex`. Turning MCUboot on later adds a bootloader image, partitions and a `merged.hex`.

### `boards/nrf52840dk_nrf52840.overlay` – devicetree changes

Today it only states that UART0 runs at 115200 baud, which is the default, shown as an example. New pins, sensors and buses go here. The board files in `ncs/zephyr/boards/…` are never edited.

### `src/main.c` – the application

1. Logs `nRF52840 starter v0.1.0 on nrf52840dk/nrf52840`.
2. `io_init()` gets LED1 (`led0`), LED2 (`led1`) and Button 1 (`sw0`) from devicetree, checks that they are ready, sets the LEDs off, and attaches `button_pressed()` to the button's press edge.
3. With `CONFIG_BT`, calls `ble_start()`. A failure is logged and the rest keeps running.
4. Loops forever: toggle LED1, sleep 500 ms.

`button_pressed()` runs in interrupt context. It toggles LED2 and logs `Button 1 pressed`. The log call only queues the message, so this is safe in an interrupt.

### `src/ble.c` – the beacon

`ble_start()` turns on the Bluetooth stack (`bt_enable`), then advertises two items: "BLE only" flags and the full device name. It uses non-connectable advertising (`BT_LE_ADV_NCONN`). It logs `Advertising as "nRF52840-Starter"` on success and returns 0, or logs the error and returns it.

---

## Expected behaviour on the DK

| Preset | Console | LEDs and button | Other |
|---|---|---|---|
| `plain` | Boot banners + `<inf> app: nRF52840 starter v0.1.0 on nrf52840dk/nrf52840` on UART | LED1 blinks 500/500 ms; Button 1 toggles LED2 and logs | – |
| `ble` | As plain + `<inf> ble: Advertising as "nRF52840-Starter"` | As plain | Visible in nRF Connect for Mobile, non-connectable |
| `rtt` | Nothing on UART; the same lines in `west rtt` | As plain | – |

These are the V4, V5 and V6 checks in [docs/04](../docs/04-verification.md).
