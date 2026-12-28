---
name: nrf-develop
description: Firmware work on the nRF52840 DK in this repo (NCS v3.4.2 submodule, west, CMake presets). Use when building, flashing, debugging on the board, changing app/ code, Kconfig or devicetree, or bumping the SDK. Every change ends at the user's verification gate.
---

# nRF develop

Firmware for the nRF52840 DK, built with nRF Connect SDK v3.4.2. You build and change; **the user verifies on hardware and approves**. A change is finished only when the user has approved its V-checks.

## Where things are

- `app/`: the firmware. `prj.conf` is the base config, `overlay-ble.conf` and `overlay-rtt.conf` are feature configs, `boards/nrf52840dk_nrf52840.overlay` holds board devicetree changes, `sysbuild.conf` controls multi-image (MCUboot off), `VERSION` is the firmware SemVer, and `CMakePresets.json` defines the presets `plain`, `ble` and `rtt`.
- `ncs/nrf`: sdk-nrf **submodule**, also the west manifest. Siblings in `ncs/` are fetched by west and git-ignored. The SDK changes only through a submodule bump ([docs/03 §5](../../../docs/03-toolchain-setup.md#5-updating-the-sdk-34x-patch-releases)).
- `build/<preset>/`: output. The app image is `build/<preset>/app/zephyr/` (`.config`, `zephyr.dts`, `zephyr.elf`).
- Firmware design and rules: [app/docs/guidelines.md](../../../app/docs/guidelines.md) (where a change goes, code conventions), [software](../../../app/docs/software-architecture.md) and [system](../../../app/docs/system-architecture.md) architecture. Update them when a module, pin, preset or thread changes. Diagrams are SysML views in Mermaid ([docs/05](../../../docs/05-sysml-diagrams.md)).
- Command reference: [docs/03 §4 Daily use](../../../docs/03-toolchain-setup.md#4-daily-use). Checks: [docs/04](../../../docs/04-verification.md). Read the section you need before running a command family for the first time in a session.

## Steps

### 1. Orient

Run `git status --short`, `git submodule status` and `source scripts/env.sh && command -v west`.

- `scripts/env.sh` loads the v3.4.2 toolchain into the shell by itself. Prefix every west/cmake command with `source scripts/env.sh &&`, because shell state does not carry between tool calls.
- If env.sh cannot load the toolchain (not installed on this machine), you can still edit. Hand every build, flash and debug command to the user as a copy-paste block.

**Done when** you know the branch, whether the submodule is at its pin (no `+` or `-`), and whether you can build yourself.

### 2. Change

- Keep board pin and peripheral changes in the board overlay, feature switches in an `overlay-*.conf` (plus a preset in `app/CMakePresets.json` for a new configuration), and source in `app/src/`. Board files and SDK sources stay untouched.
- A change to commands, procedures or presets also updates docs/03, docs/04 and the README in the same branch.
- Work on a `<type>/<topic>` branch (README → Versioning guidelines). Commit through the `version` skill, so messages carry the `Why:` / `What:` / `Impact:` detail the changelog needs.

### 3. Build

Build every preset the change can affect. When unsure, build all three:

```bash
source scripts/env.sh && cmake -S "$SYSBUILD_DIR" --preset <p> --fresh && cmake --build build/<p>
```

Use `--fresh` after touching the board, overlays, `sysbuild.conf`, presets or the SDK. Then confirm in `build/<p>/app/zephyr/.config` that the symbols you meant to set are set. A Kconfig line the build silently dropped is the most common "it doesn't work".

**Done when** each affected preset builds with **zero warnings**, and you have noted the FLASH and RAM usage against the previous build.

### 4. Verification gate

1. Map the change to V-checks using the table in [docs/04 → Which checks a change needs](../../../docs/04-verification.md#how-to-use-this-checklist).
2. Send the user the gate message (format below): which checks, the exact commands, what they should see, and the build results you already have. Tag every check that needs the DK (V4–V7) with `[manual HW verification needed]`.
3. **Stop and wait for the user's reply.** Until it arrives, report the work as "built, awaiting verification". Commits stay on the feature branch. Merging to `main`, pushing, opening or merging a pull request, and tagging all wait for approval.
4. On `approved V…` covering every listed check: report done and continue with what the user asked next (merge, push, release).
5. On `rejected V…: <observation>`: treat it as a bug report. Diagnose (the `diagnosing-bugs` skill for anything not obvious), fix, rebuild, and gate again with the checks that failed plus any the fix touches.

**Done when** the user's reply approves every check you listed. A partial approval leaves the rest open.

Gate message format:

```markdown
**Verification needed: V3, V4** (docs/04-verification.md)
Change: <one line>
Builds (mine): plain ✅ FLASH x/RAM y · ble ✅ … · rtt ✅ …   ← or "not run: no toolchain in this session"

V3: <commands> → expect <…>
V4 [manual HW verification needed]: `west flash -d build/plain`, then `tio -b 115200 /dev/tty.usbmodem…` → expect <LED/console behaviour>

Reply `approved V3, V4` or `rejected V4: <what you saw>`.
```

## Debug quick reference

- Hard fault: keep `CONFIG_RESET_ON_FATAL_ERROR=n`, read the dump on the console, then run `arm-zephyr-eabi-addr2line -e build/<p>/app/zephyr/zephyr.elf 0x<PC>`.
- GDB: `west debug -d build/<p>`, or attach without reflashing with `west attach -d build/<p>`.
- The final config and devicetree are always `build/<p>/app/zephyr/.config` and `zephyr.dts`, not the source files.
- Chip locked or flashing refused: `nrfutil device recover` (full erase), then flash again. This is V7.
