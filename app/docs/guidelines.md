# Development guidelines – app/

> **For:** anyone changing the firmware, people and Claude Code alike. The `nrf-develop` skill follows the same rules.
>
> **Related:** [System architecture](system-architecture.md) · [Software architecture](software-architecture.md) · [docs/03 Daily use](../../docs/03-toolchain-setup.md#4-daily-use) · [docs/04 Verification](../../docs/04-verification.md) · [README → Versioning guidelines](../../README.md#versioning-guidelines)

---

## 1. The workflow in one picture

```mermaid
---
title: "act [activity] ChangeFirmware [From branch to main]"
---
flowchart LR
    I((" ")):::initial --> A("Branch<br/>#lt;type#gt;/#lt;topic#gt;")
    A --> B("Change<br/>right file, § 2")
    B --> C("Build<br/>affected presets<br/>0 warnings")
    C --> D("Check<br/>.config · zephyr.dts<br/>FLASH/RAM")
    D --> E("Verify<br/>V-checks on the DK<br/>human")
    E --> Q{"Owner reply?"}
    Q -->|"[approved V…]"| G("Commit · PR<br/>rebase + fast-forward")
    Q -->|"[rejected V…]"| B
    G --> F(((" "))):::final
    classDef initial fill:#000,stroke:#000
    classDef final fill:#000,stroke:#000
```

A change is done when the owner replies `approved V…` for every V-check it needs. A clean build alone does not make it done.

---

## 2. Where a change goes

| You want to… | Change | Never |
|---|---|---|
| Add or move a pin, sensor, peripheral | `app/boards/nrf52840dk_nrf52840.overlay` | Edit files under `ncs/` |
| Turn a subsystem or feature on or off for all builds | `app/prj.conf` | Hard-code `#define`s that shadow Kconfig |
| Add an optional feature (like BLE or RTT) | New `app/overlay-<feature>.conf` + a preset in `app/CMakePresets.json` | Put optional features in `prj.conf` |
| Add code | `app/src/<module>.c` (+ `<module>.h`), listed in `app/CMakeLists.txt` | Grow `main.c` past start-up and wiring |
| Add a bootloader or second image | `app/sysbuild.conf` | `west build` flags you have to remember |
| Change the firmware version | `app/VERSION`, only in a release merge request | Edit it in a feature branch |
| Change the SDK | Submodule bump on a `build/ncs-*` branch ([docs/03 § 5](../../docs/03-toolchain-setup.md#5-updating-the-sdk-34x-patch-releases)) | `west update` to another revision by hand |

A change to commands, presets or procedures also updates docs/03, docs/04 and the README in the same branch. A change to a module, pin, preset or thread also updates the [system](system-architecture.md) and [software](software-architecture.md) architecture. Every diagram is a SysML view drawn in Mermaid, following [docs/05](../../docs/05-sysml-diagrams.md).

---

## 3. Adding a feature, step by step

Example: a temperature log every 10 s, built only in a new `temp` preset.

1. **Branch:** `git switch -c feat/temp-log main`.
2. **Kconfig:** create `app/overlay-temp.conf` with `CONFIG_SENSOR=y` and the driver symbol. Add a comment on top saying what it is for.
3. **Preset:** in `app/CMakePresets.json`, copy the `ble` entry, name it `temp` and point `EXTRA_CONF_FILE` at the new overlay.
4. **Code:** add `app/src/temp.c` with `int temp_start(void)` and `app/src/temp.h`. Give it `LOG_MODULE_REGISTER(temp, LOG_LEVEL_INF)`.
5. **Build list:** `target_sources_ifdef(CONFIG_SENSOR app PRIVATE src/temp.c)` in `app/CMakeLists.txt`.
6. **Wiring:** `main.c` calls `temp_start()` under `#if defined(CONFIG_SENSOR)`, like `ble_start()`.
7. **Hardware:** if the sensor needs pins or a bus, add them in the board overlay.
8. **Build and check** (§ 6) the new preset and every preset the change touches (here `plain` too, because `main.c` changed).
9. **Docs:** add the preset to docs/03 § 4, a V-check to docs/04, the module to [software architecture § 2](software-architecture.md#2-modules), and any new pin to [system architecture § 2](system-architecture.md#2-hardware-used-by-the-firmware).
10. **Verify** on the DK and get `approved V…`. Then commit through the `version` skill and open the PR.

---

## 4. Code conventions

**Files and modules**
- One module = one `.c` file + one `.h` file for its public functions. Everything else in the `.c` file is `static`.
- Function names start with the module name: `ble_start()`, `temp_read()`.
- Each module has its own `LOG_MODULE_REGISTER(<module>, LOG_LEVEL_INF)`.

**Hardware access**
- Get pins from devicetree: `GPIO_DT_SPEC_GET(DT_ALIAS(x), gpios)` or `DT_NODELABEL`. Do not write pin numbers in C.
- Check `device_is_ready()` / `gpio_is_ready_dt()` before first use.
- New hardware gets an alias or node label in the overlay, so the C code stays the same on another board.

**Errors**
- Return `0` or a negative errno (`-ENODEV`, `-EIO`, …). Check every return value from Zephyr APIs.
- Log once, where you decide what to do, with the error code: `LOG_ERR("bt_enable failed (%d)", err)`.
- A failure in an optional feature (BLE, a sensor) logs and lets the rest run. A failure that leaves the device unsafe or useless stops with a clear `LOG_ERR`.

**Concurrency**
- ISRs and GPIO callbacks stay short: set a flag, give a semaphore, or `k_work_submit()`. No sleeping, no blocking, no long loops.
- Shared data between an ISR and a thread uses `atomic_t`, a `k_spinlock`, or a message queue. Never a plain global.
- Prefer the system work queue or `k_work_delayable` over a new thread. A new thread needs a reason, a stack size, and a priority written next to it.

**Logging**
- `LOG_INF` for state changes a tester looks for (docs/04 expects some exact lines: do not reword them without updating docs/04).
- `LOG_DBG` for detail, `LOG_WRN` for recoverable problems, `LOG_ERR` for failures.
- No `printk` in app code: logs must follow the preset's backend (UART or RTT).

**Style**
- Zephyr style: 4-space indent in this app, braces on every `if`, lines ≤ 100 characters, C11.
- Constants as `#define UPPER_CASE` or `static const`. No magic numbers in logic.
- Every source file starts with an `#include` of what it uses, nothing more.

**Robustness settings to keep on while developing** (`prj.conf`): `CONFIG_ASSERT=y`, `CONFIG_HW_STACK_PROTECTION=y`, `CONFIG_RESET_ON_FATAL_ERROR=n`. Before a release, decide on `RESET_ON_FATAL_ERROR=y` and write the decision in the release notes.

---

## 5. Kconfig and devicetree rules

- One symbol per line, grouped under `# --- Topic ---` comments, as in `prj.conf`.
- An overlay `.conf` starts with a comment line that says what the feature is and which source file uses it.
- After every Kconfig change, run `grep CONFIG_<SYMBOL> build/<p>/app/zephyr/.config`. If it is missing or `is not set`, a dependency is missing.
- After every devicetree change, look at the node in `build/<p>/app/zephyr/zephyr.dts`. Each line has a comment that names the file that set it.
- Stacks: start from the default and raise only with a reason (a stack overflow fault, or the thread analyzer). Note the new size and why next to it.

---

## 6. Build and check

```bash
source scripts/env.sh
for p in plain ble rtt; do cmake -S "$SYSBUILD_DIR" --preset "$p" --fresh && cmake --build "build/$p"; done
```

- Build every preset the change can affect. When in doubt, build all three.
- **Zero warnings.** A warning is a build failure in this repo.
- Write FLASH and RAM next to the [baseline](system-architecture.md#3-memory) and explain any jump over about 2 KB.
- Use `--fresh` after changing the board overlay, any `.conf`, `sysbuild.conf`, presets or the SDK.

---

## 7. Verify (hardware)

Map the change to V-checks with the table in [docs/04](../../docs/04-verification.md#how-to-use-this-checklist):

| Change | Checks |
|---|---|
| `app/src`, `prj.conf`, overlays, devicetree, presets | V3, V4 [manual HW verification needed] |
| + logging or RTT | + V5 [manual HW verification needed] |
| + BLE | + V6 [manual HW verification needed] |
| Flash or recovery procedure | V7 [manual HW verification needed] |

Only the owner's reply `approved V…` closes a change. A `rejected V…: <what was seen>` is a bug report: diagnose, fix, rebuild, and run the checks again.

---

## 8. Commit and merge

- Branch names: `<type>/<topic>`, for example `feat/temp-log`, `fix/button-debounce`, `docs/app-architecture`.
- Commits: Conventional Commits, one logical change each, with `Why:`, `What:` and `Impact:` in the body ([version skill](../../.claude/skills/version/FORMAT.md)).
- PR: the [README checklist](../../README.md#merge-request-checklist) and the [docs/04 record](../../docs/04-verification.md#record-template), including FLASH/RAM.
- Merge with rebase and fast-forward. Nothing reaches `main` without the approval line.

---

## 9. Debugging quick reference

| Symptom | First step |
|---|---|
| Feature does nothing | Is the symbol in `build/<p>/app/zephyr/.config`? |
| Wrong pin or peripheral | Look at the node in `build/<p>/app/zephyr/zephyr.dts` |
| Hard fault | Read the dump, then `arm-zephyr-eabi-addr2line -e build/<p>/app/zephyr/zephyr.elf 0x<PC>` |
| Stack overflow | Raise the stack of the named thread, note why |
| No console output | `plain`/`ble`: `tio` on the right `usbmodem`; `rtt`: `west rtt -d build/rtt -r jlink`, one J-Link tool at a time |
| Step through code | `west debug -d build/<p>`, or `west attach -d build/<p>` without reflashing |
| Flashing refused or chip locked | `nrfutil device recover`, then flash again (V7) |
