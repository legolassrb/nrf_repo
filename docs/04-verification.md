# 04 – Verification checklist (V1–V8)

> **Purpose:** the single list of checks that prove the toolchain, workspace, builds and firmware work. **You run them, and only your approval counts.** Claude (through the `nrf-develop` skill) names the checks a change affects, gives you the commands, and waits. It does not call work done, merge to `main` or push until you reply with an approval such as `approved V3, V4`.
>
> **Related docs:** [03 – Toolchain setup](03-toolchain-setup.md) (how to get here) · [README – merge request checklist](../README.md#merge-request-checklist)

---

## How to use this checklist

1. Run the checks that apply. Each one has **commands**, the **expected** result and a **pass** box.
2. Reply to Claude, or write in the merge request:
   - `approved V3, V4` when everything listed passed, or
   - `rejected V4: LED2 does not toggle` with what you saw. Claude goes back into the fix loop.
3. For a merge request, copy the [record template](#record-template) into the description.

**Which checks a change needs**

| Change | Checks |
|---|---|
| Machine setup, toolchain install | V1 |
| Submodule / SDK bump, `.gitignore`, `scripts/env.sh` | V1, V2, V3, V4 (V5–V7 for an SDK bump) |
| `app/` source, `prj.conf`, overlays, devicetree, `sysbuild.conf`, presets | V3, V4, plus V5 if RTT is touched and V6 if BLE is touched |
| Flash/recovery procedure, docs about it | V7 |
| `.claude/skills/`, `.agents/`, `skills-lock.json` | V8 |
| Docs only | Links and commands reviewed; no V-check needed unless the doc changes a procedure |
| First setup of this repository (milestone 1) | **V1–V8** |

Commands assume the repo root, and (from V2 on) a terminal where `source scripts/env.sh` has been run (it loads the toolchain).

---

## V1 – Host tools and toolchain [manual, no HW]

```bash
uname -m
JLinkExe -CommanderScript /dev/null | head -n 3
nrfutil --version
nrfutil list
nrfutil sdk-manager toolchain list
source scripts/env.sh
west --version
cmake --version
arm-zephyr-eabi-gcc --version | head -n 1
```

**Expected:** `arm64`. J-Link ≥ V9.82. `nrfutil list` contains `sdk-manager` and `device`. `sdk-manager toolchain list` shows v3.4.2 (plain `sdk-manager list` prints "No SDKs installed": the SDK is the `ncs/` submodule). After `source scripts/env.sh`: west 1.5.0, CMake 4.2.1, `arm-zephyr-eabi-gcc` from Zephyr SDK 1.0.1.

- [ ] **V1 pass**

## V2 – Submodule and west workspace [manual, no HW]

```bash
git submodule status
git -C ncs/nrf describe --tags
cat ncs/.west/config
(cd ncs && west list nrf zephyr)
(cd ncs && west status) | head -n 20      # no local changes in SDK repos
git status --short                         # repo root
```

**Expected:**

- `git submodule status` shows ` f0b8ad4c… ncs/nrf (v3.4.2)` with no leading `-` or `+`.
- `describe` prints `v3.4.2`. The config has `path = nrf`.
- `west list` shows `nrf` at `ncs/nrf` and `zephyr` at `ncs/zephyr`, revision `ncs-v3.4.2`.
- `west status` shows no modified files.
- `git status --short` is **empty**: nothing west fetched leaks into git.

- [ ] **V2 pass**

## V3 – Builds (all three configurations, both front ends) [manual, no HW]

```bash
for p in plain ble rtt; do
  cmake -S "$SYSBUILD_DIR" --preset "$p" --fresh && cmake --build "build/$p" || echo "FAIL $p"
done

# west front end, plain config, separate dir
west build -b nrf52840dk/nrf52840 -d build/west-plain -p always app

# configuration actually applied
grep -E '^CONFIG_BT=y'               build/ble/app/zephyr/.config
grep -E '^CONFIG_USE_SEGGER_RTT=y'   build/rtt/app/zephyr/.config
grep -E '^CONFIG_UART_CONSOLE=y'     build/plain/app/zephyr/.config
grep -E 'SB_CONFIG_BOOTLOADER_MCUBOOT' build/plain/zephyr/.config   # sysbuild-level Kconfig
ls build/{plain,ble,rtt,west-plain}/app/zephyr/zephyr.hex   # single image (MCUboot off): no merged.hex
```

**Expected:** no `FAIL` lines and **no compiler warnings** in the output. The three app `grep`s print their line. The sysbuild one prints `# SB_CONFIG_BOOTLOADER_MCUBOOT is not set` (MCUboot off). Four `zephyr.hex` files exist. Write down the FLASH and RAM usage from the memory table of each build in the record. They are the baseline for later changes.

- [ ] **V3 pass** · plain FLASH ____ RAM ____ · ble FLASH ____ RAM ____ · rtt FLASH ____ RAM ____

## V4 – Flash and run (plain, UART console) [manual HW verification needed]

Hardware: DK on **J2**, power **ON**.

```bash
nrfutil device list
west flash -d build/plain
tio -b 115200 "$(ls /dev/tty.usbmodem* | head -n1)"    # press RESET on the DK; Ctrl-t q quits
```

**Expected:**

- `nrfutil device list` shows one J-Link device. Flashing ends without errors.
- After RESET the console shows:
  ```text
  *** Booting My Application v0.1.0-<git sha> ***
  *** Using nRF Connect SDK v3.4.2-f0b8ad4c7377 ***
  *** Using Zephyr OS v4.4.2-… ***
  [00:00:00.0xx,xxx] <inf> app: nRF52840 starter v0.1.0 on nrf52840dk/nrf52840
  ```
- **LED1** blinks (500 ms on / 500 ms off).
- Pressing **Button 1** toggles **LED2** and logs `<inf> app: Button 1 pressed`.
- No `<err>` lines, and no fault dump.

- [ ] **V4 pass**

## V5 – RTT logging (rtt preset) [manual HW verification needed]

```bash
west flash -d build/rtt
west rtt -d build/rtt -r jlink      # starts J-Link GDB server + RTT server and prints RTT here; Ctrl-C quits
```

Press RESET, then button 1 a few times.

**Expected:** the banner, `<inf> app: nRF52840 starter v0.1.0 …` and one `<inf> app: Button 1 pressed` per press appear in the `west rtt` terminal. Banners from earlier boots may also appear first (they were still in the RTT buffer). The UART console (`tio`) shows **no** log output. LED behaviour is the same as V4.

Use **one** J-Link tool at a time. Do not run `west rtt` alongside JLinkExe, JLinkRTTClient or JLinkRTTViewer. If output stops while the LEDs still run, close all J-Link tools, power-cycle the DK (SW8 off/on), and start `west rtt` again. This is needed in particular after J-Link updated the probe firmware. Observed on 2026-12-20: a JLinkExe + JLinkRTTClient session showed only the first boot.

- [ ] **V5 pass**

## V6 – BLE advertising (ble preset) [manual HW verification needed]

```bash
west flash -d build/ble
tio -b 115200 "$(ls /dev/tty.usbmodem* | head -n1)"
```

**Expected:** the console shows `<inf> ble: Advertising as "nRF52840-Starter"`. In the **nRF Connect for Mobile** app (iOS/Android), *Scanner* lists **nRF52840-Starter** as non-connectable, with RSSI changing as you move the phone. LEDs and the button behave as in V4.

- [ ] **V6 pass**

## V7 – Recovery and re-flash [manual HW verification needed]

```bash
nrfutil device recover            # full erase, clears APPROTECT
west flash -d build/plain
```

**Expected:** recover finishes without error, LEDs stop, and after the flash V4 behaviour is back (boot line, LED1 blinking).

- [ ] **V7 pass**

## V8 – Claude Code skills [manual, no HW]

In a **new** Claude Code session opened in `nrf_repo`:

1. Type `/` and check that the list contains `nrf-develop`, `tdd`, `grilling` and `wizard`.
2. Ask: *"build the ble config"*.

**Expected:** `nrf-develop` loads by itself, uses the preset commands from [03 §4](03-toolchain-setup.md#4-daily-use), and **ends by naming the V-checks (V3, V4, V6) and asking for your approval** instead of claiming success.

- [ ] **V8 pass**

---

## Record template

Copy into the merge request description (or a commit note) and fill in:

```markdown
### Verification
- Commit: <sha>   Date: <yyyy-mm-dd>   Board: nRF52840 DK PCA10056 rev <x.y.z>
- SDK: NCS v3.4.2 (ncs/nrf f0b8ad4)   Toolchain: v3.4.2   J-Link: V<x.yy>

| Check | Result | Notes |
|---|---|---|
| V1 toolchain | ✅ / ❌ / n/a | |
| V2 workspace | | |
| V3 builds    | | plain F/R: … · ble F/R: … · rtt F/R: … |
| V4 flash+run [HW] | | |
| V5 RTT [HW]       | | |
| V6 BLE [HW]       | | |
| V7 recovery [HW]  | | |
| V8 skills    | | |

Approval: approved V… by <name>
```
