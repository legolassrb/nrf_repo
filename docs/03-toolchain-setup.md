# 03 – Toolchain setup and west workspace for this repository

> **Scope:** set up a macOS (Apple Silicon) machine to build, flash and debug **this repository** (`nrf_repo`) on the nRF52840 DK. You can do it by hand with this guide, or interactively with [`scripts/setup-wizard.sh`](../scripts/setup-wizard.sh). The wizard follows the same step numbers.
>
> **Pinned versions:** nRF Connect SDK **v3.4.2** (submodule `ncs/nrf`), toolchain bundle for v3.4.2 (CMake 4.2.1, west 1.5.0, Zephyr SDK 1.0.1), J-Link **v9.82 or newer**.
>
> **Related docs:** [00 – nRF52840 DK Getting Started (macOS)](00-nrf52840-dk-getting-started-macos.md) (background, generic options) · [04 – Verification checklist](04-verification.md) (prove each step worked)

---

## Table of contents

1. [How this repository uses the SDK (submodule + west)](#1-how-this-repository-uses-the-sdk-submodule--west)
2. [Part A – host tools (steps 1–6)](#2-part-a--host-tools-steps-16)
3. [Part B – workspace and first build (steps 7–11)](#3-part-b--workspace-and-first-build-steps-711)
4. [Daily use](#4-daily-use)
5. [Updating the SDK (3.4.x patch releases)](#5-updating-the-sdk-34x-patch-releases)
6. [Troubleshooting](#6-troubleshooting)

---

## 1. How this repository uses the SDK (submodule + west)

The repository is its own **west workspace**. The SDK is pinned by a **git submodule**, and west fetches everything else.

```mermaid
---
title: "pkg [model] nrf_repo [Repository and west workspace]"
---
flowchart TB
    subgraph REPO["«package» nrf_repo (git)"]
        APP["«package» app/<br/>our firmware"]
        subgraph NCS["«package» ncs/ (west workspace top dir)"]
            NRF["«package» ncs/nrf: sdk-nrf<br/><b>git submodule @ v3.4.2</b><br/>west manifest repository"]
            WEST[".west/<br/>west config"]
            ZEP["«package» ncs/zephyr<br/>sdk-zephyr"]
            MOD["«package» ncs/modules/…, ncs/nrfxlib,<br/>ncs/bootloader/mcuboot, …"]
        end
    end
    NRF -.->|"«import» west.yml pins"| ZEP
    NRF -.->|"«import» west.yml pins"| MOD
    APP -.->|"«use» built against"| ZEP
```

| Piece | Who manages it | Committed to git? |
|---|---|---|
| `ncs/nrf` (sdk-nrf) | **git submodule**. The submodule commit is the single SDK pin. | Yes, as a submodule pointer (`git ls-tree HEAD ncs/nrf`) |
| `ncs/.west/`, `ncs/zephyr`, `ncs/modules/…`, … | **west** (`west init -l ncs/nrf` + `west update`). Revisions come from `ncs/nrf/west.yml`. | **No.** `.gitignore` excludes `/ncs/*` except `ncs/nrf`. |
| `app/` | us | Yes |
| `build/<preset>/` | CMake / west | No |

Why this layout:

- **One pin.** Bumping the submodule (`v3.4.2` → `v3.4.3`) and running `west update` moves Zephyr and every module to the matching revisions. There is no second `west.yml` in this repo that could drift.
- **Self-contained.** One clone holds the app and the SDK. It does not depend on `/opt/nordic/ncs/<version>`.
- **Shallow.** `.gitmodules` sets `shallow = true`, so a clone does not pull all of sdk-nrf's history.
- `sdk-nrf`'s own `west.yml` says *"This repository should be cloned to ncs/nrf"* (`self: path: nrf`). That is why the submodule sits at exactly `ncs/nrf`.

Because the workspace top dir is `ncs/` and not the repo root, west and CMake find it through `ZEPHYR_BASE`. [`scripts/env.sh`](../scripts/env.sh) sets that up and also loads the toolchain, so source it in every new terminal (step 7).

> ⚠️ Do not run `git add` inside `ncs/` (other than to bump the submodule pointer), do not commit `ncs/zephyr` etc., and do not run `west update` with a manifest other than `ncs/nrf`.

---

## 2. Part A – host tools (steps 1–6)

Run these in a **normal Terminal** (zsh). Wizard: `scripts/setup-wizard.sh host`.

### Step 1 – Prerequisites

```bash
uname -m                      # must print arm64 (x64 macOS is unsupported by the NCS toolchain)
xcode-select -p || xcode-select --install   # git, clang
# Homebrew (optional, used for tio and the J-Link cask)
command -v brew || /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
brew install tio              # serial terminal
```

**Check:** `uname -m` → `arm64`, `xcode-select -p` prints a path, `tio --version` works.

### Step 2 – SEGGER J-Link software (v9.82+)

Either way works:

```bash
brew install --cask segger-jlink
```

Or download the **J-Link Software and Documentation Pack** (macOS universal `.pkg`) from <https://www.segger.com/downloads/jlink/> and install it.

**Check:** `JLinkExe -CommanderScript /dev/null` prints the version (≥ 9.82) and exits.

### Step 3 – nRF Util (`nrfutil`)

1. Download the macOS nRF Util binary from <https://www.nordicsemi.com/Products/Development-tools/nRF-Util/Download>.
2. Put it on your `PATH`:

```bash
mkdir -p ~/bin
mv ~/Downloads/nrfutil ~/bin/
chmod +x ~/bin/nrfutil
xattr -d com.apple.quarantine ~/bin/nrfutil 2>/dev/null || true
grep -q 'HOME/bin' ~/.zshrc || echo 'export PATH="$HOME/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc
nrfutil self-upgrade
```

**Check:** `nrfutil --version` works.

### Step 4 – nRF Util commands

```bash
nrfutil install sdk-manager device
```

**Check:** `nrfutil list` shows `sdk-manager` and `device`.

### Step 5 – NCS toolchain v3.4.2

We only need the **toolchain** (compiler, CMake, west, Python…). The SDK itself comes from the submodule.

```bash
nrfutil sdk-manager toolchain install --ncs-version v3.4.2
```

If your `nrfutil sdk-manager` does not accept that (check `nrfutil sdk-manager toolchain --help`), install SDK + toolchain together instead. This puts an extra, unused SDK copy into `/opt/nordic/ncs/v3.4.2`, which is harmless:

```bash
nrfutil sdk-manager install v3.4.2
```

**Check:** `nrfutil sdk-manager toolchain list` shows v3.4.2 (`nrfutil sdk-manager list` lists SDKs and prints "No SDKs installed": the SDK is the `ncs/` submodule). Toolchains live in `/opt/nordic/ncs/toolchains`.

### Step 6 – Clone the repository with the SDK submodule

Fresh clone:

```bash
git clone --recurse-submodules git@github.com:legolassrb/nrf_repo.git
cd nrf_repo
```

Existing clone (or after switching branches):

```bash
git submodule update --init      # shallow, at the pinned commit
```

**Check:** `git -C ncs/nrf describe --tags` → `v3.4.2`, and `git submodule status` shows no leading `-` or `+`.

---

## 3. Part B – workspace and first build (steps 7–11)

Everything from here runs in a terminal that has loaded the toolchain. Wizard: `scripts/setup-wizard.sh workspace`, from any terminal (it loads the toolchain itself).

### Step 7 – Load the toolchain and repo environment

From the repo root, in any terminal (zsh or bash):

```bash
source scripts/env.sh
```

This asks `nrfutil sdk-manager toolchain env` for the v3.4.2 toolchain environment and loads it into **this** shell, so `west`, `cmake`, `ninja` and the compiler are on PATH. It also sets `ZEPHYR_BASE`, `APP_DIR` and `SYSBUILD_DIR` for this repo. Run it once per terminal; running it again is harmless. Before step 9 it warns that `ncs/zephyr` is missing; that is expected.

(The alternative is Nordic's sub-shell, `nrfutil sdk-manager toolchain launch --ncs-version v3.4.2 --shell`, followed by `source scripts/env.sh`. You do not need it.)

**Check:** `west --version` (1.5.0), `cmake --version` (4.2.1), `arm-zephyr-eabi-gcc --version`.

### Step 8 – Initialise the west workspace (once per clone)

From the repo root:

```bash
west init -l ncs/nrf
```

This creates `ncs/.west/config` with `manifest.path = nrf`. It does **not** download anything yet.

**Check:** `cat ncs/.west/config` shows `path = nrf`.

### Step 9 – Fetch Zephyr and modules

```bash
cd ncs && west update && cd ..
```

This downloads several GB the first time (sdk-zephyr, hal_nordic, mbedtls, openthread, mcuboot, …), at the revisions `ncs/nrf/west.yml` pins.

**Check:** `ls ncs/zephyr` exists, and `git status --short` in the repo root is **empty** (the fetched trees are ignored).

### Step 10 – Build

```bash
source scripts/env.sh     # only if this is a new terminal since step 7

# CMake (primary)
cmake -S "$SYSBUILD_DIR" --preset plain --fresh
cmake --build build/plain

# west (alternative, same result)
west build -b nrf52840dk/nrf52840 -d build/plain -p always app
```

**Check:** the build ends with a memory-usage table and `build/plain/app/zephyr/zephyr.hex` exists. With MCUboot off (our default) there is a single image, so sysbuild produces no `build/plain/merged.hex`. That file appears only once a bootloader is enabled in `sysbuild.conf`.

### Step 11 – Connect the DK, flash, open the console

1. Connect the DK on **J2** (interface MCU USB, the short edge) and set the power switch to **ON**.
2. Flash and watch:

```bash
nrfutil device list                       # the DK shows up with its J-Link serial number
west flash -d build/plain
tio -b 115200 "$(ls /dev/tty.usbmodem* | head -n1)"   # Ctrl-t q to quit
```

Press **RESET** on the DK to see the boot banner again.

**Check:** LED1 blinks, button 1 toggles LED2, and the console shows `nRF52840 starter v0.1.0 on nrf52840dk/nrf52840`.

Then go through [04 – Verification](04-verification.md) (V1–V8).

---

## 4. Daily use

```bash
cd ~/path/to/nrf_repo && source scripts/env.sh    # any new terminal: toolchain + repo env
```

| Task | CMake presets (primary) | west |
|---|---|---|
| List presets | `cmake -S "$SYSBUILD_DIR" --list-presets` | — |
| Configure (pristine) | `cmake -S "$SYSBUILD_DIR" --preset <plain\|ble\|rtt> --fresh` | `west build -b nrf52840dk/nrf52840 -d build/<p> -p always app [-- -DEXTRA_CONF_FILE=overlay-ble.conf]` |
| Incremental build | `cmake --build build/<p>` | `west build -d build/<p>` |
| Flash | `west flash -d build/<p>` | same |
| Erase + flash | `west flash -d build/<p> --erase` | same |
| Recover protected chip | `nrfutil device recover` | `west flash -d build/<p> --recover` |
| Debug | `west debug -d build/<p>` | same |
| RTT log (rtt preset) | `west rtt -d build/rtt -r jlink` | same |
| menuconfig (app image) | use west → | `west build -d build/<p> -t menuconfig` |
| Final Kconfig | `build/<p>/app/zephyr/.config` | same |
| Final devicetree | `build/<p>/app/zephyr/zephyr.dts` | same |
| ELF for addr2line/GDB | `build/<p>/app/zephyr/zephyr.elf` | same |

Notes:

- Presets live in [`app/CMakePresets.json`](../app/CMakePresets.json). Sysbuild includes them through the `APP_DIR` environment variable, which is why the CMake source dir is `$SYSBUILD_DIR`, not `app/`. This is the documented Zephyr method (sysbuild docs, "Sysbuild and CMake presets"). It needs CMake ≥ 3.27, and the toolchain ships 4.2.1.
- Flashing, the console and debugging stay on `west`. It drives `nrfutil device` / J-Link, and CMake has no equivalent.
- In a sysbuild build, the app image folder is named after the app directory, so it is `build/<p>/app/`.
- Use a pristine build (`--fresh` / `-p always`) after changing the board, an overlay, `sysbuild.conf` or the SDK.

---

## 5. Updating the SDK (3.4.x patch releases)

Stay on the **v3.4.x** line. It is the last NCS line with nRF52 support. Read the NCS release notes and migration notes first.

```bash
cd ncs/nrf
git fetch --depth 1 origin tag v3.4.3
git checkout v3.4.3
cd .. && west update && cd ..          # moves zephyr + modules to the new pins
git add ncs/nrf
git commit -m "build(ncs): bump sdk-nrf to v3.4.3"
```

Then update the toolchain if the new release needs a new bundle (`nrfutil sdk-manager toolchain install --ncs-version v3.4.3`), update the version strings in this guide and in `scripts/`, and run the full verification ([04](04-verification.md), V1–V7).

Other people pull the bump with:

```bash
git pull && git submodule update --init && (cd ncs && west update)
```

---

## 6. Troubleshooting

| Symptom | Cause / fix |
|---|---|
| `west: unknown command "build"` or `no west workspace found` | `ZEPHYR_BASE` is not set. Run `source scripts/env.sh`, or `cd ncs` before running west. |
| `ZEPHYR_BASE … not found` from `env.sh` | Steps 8–9 not done yet: run `west init -l ncs/nrf` and `cd ncs && west update`. |
| `Could not read presets … CMakePresets.json` | `APP_DIR` is not set or is relative. Source `scripts/env.sh`, and pass `-S "$SYSBUILD_DIR"`. |
| `west: command not found`, `cmake: command not found` or wrong CMake version | This terminal has not loaded the toolchain. Run `source scripts/env.sh` (step 7). If env.sh says the toolchain is not installed, finish step 5. |
| `git status` shows `ncs/zephyr` or similar | `.gitignore` was changed. `/ncs/*` with `!/ncs/nrf` must stay. |
| `git status` shows `modified: ncs/nrf (new commits)` | The submodule moved. Run `git submodule update --init` to go back to the pin, or commit it if you meant to bump. |
| Submodule clone fails with "not our ref" | The server refused a shallow fetch by SHA. Run `git submodule update --init --no-recommend-shallow` (full history, slower). |
| `west flash`: no J-Link / no device | Use cable on **J2**, power switch ON, a data-capable USB cable. Check `nrfutil device list`. |
| Flash fails with "APPROTECT" / protected | `nrfutil device recover`, then flash again. |
| No serial output | Wrong port: try the other `/dev/tty.usbmodem*` and press RESET. With the `rtt` preset the UART console is off by design. |

More board-level issues: [00 §10](00-nrf52840-dk-getting-started-macos.md#10-troubleshooting-on-macos) and [02 – Board bring-up](02-nrf52840-dk-board-bringup.md).
