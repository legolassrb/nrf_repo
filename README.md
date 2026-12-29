# nrf_repo – nRF52840 DK firmware on Zephyr (nRF Connect SDK v3.4.2)

Firmware for the Nordic **nRF52840 DK** (PCA10056), built on the **nRF Connect SDK v3.4.2 LTS**, which is Nordic's Zephyr 4.4 fork and the last NCS line that supports nRF52. The SDK is pinned as a **git submodule** that also serves as the **west** manifest. Builds use **CMake presets** through Zephyr sysbuild.

Current milestone: **starter app**. LED1 blinks, button 1 toggles LED2, logs go over UART, with optional BLE advertising and RTT logging configs. CI is the next milestone.

---

## Quick start

```bash
git clone --recurse-submodules git@github.com:legolassrb/nrf_repo.git && cd nrf_repo
scripts/setup-wizard.sh host                  # host tools (or follow docs/03, steps 1-6)
scripts/setup-wizard.sh workspace             # west init/update, first build, flash (steps 7-11)

# every day, in any new terminal:
source scripts/env.sh                         # loads the NCS v3.4.2 toolchain + repo env
cmake -S "$SYSBUILD_DIR" --preset plain --fresh && cmake --build build/plain
west flash -d build/plain
```

Presets: `plain` (UART console), `ble` (+ BLE advertising), `rtt` (logs over RTT). All commands: [docs/03 §4](docs/03-toolchain-setup.md#4-daily-use).

---

## Project structure

```text
nrf_repo/
├── README.md                    # this file: overview, structure, versioning rules
├── app/                         # the firmware (a Zephyr application)
│   ├── README.md                # walkthrough of every file in app/
│   ├── docs/                    # system + software architecture, development guidelines
│   ├── CMakeLists.txt
│   ├── CMakePresets.json        # presets plain / ble / rtt → build/<preset>/
│   ├── VERSION                  # firmware SemVer → APP_VERSION_STRING
│   ├── prj.conf                 # base Kconfig
│   ├── overlay-ble.conf         # + BLE advertising
│   ├── overlay-rtt.conf         # logs over SEGGER RTT instead of UART
│   ├── sysbuild.conf            # multi-image options (MCUboot off for now)
│   ├── boards/
│   │   └── nrf52840dk_nrf52840.overlay   # board devicetree changes
│   └── src/
│       ├── main.c               # LEDs, button, logging
│       └── ble.c                # non-connectable beacon (CONFIG_BT only)
├── ncs/                         # west workspace top dir
│   ├── nrf/                     # sdk-nrf v3.4.2 – git submodule = west manifest
│   └── (zephyr/, modules/, …)   # fetched by `west update`, git-ignored
├── docs/
│   ├── 00-nrf52840-dk-getting-started-macos.md   # board, SDK choice, macOS background
│   ├── 01-zephyr-os-getting-started.md           # Zephyr concepts
│   ├── 02-nrf52840-dk-board-bringup.md           # board bring-up
│   ├── 03-toolchain-setup.md                     # THIS repo: setup, daily commands, SDK updates
│   ├── 04-verification.md                        # V1–V8 checks + approval rule
│   ├── 05-sysml-diagrams.md                      # diagram rules: SysML views drawn in Mermaid
│   ├── 06-smart-irrigation-hub-requirements.md   # irrigation hub: what it must do
│   ├── 07-smart-irrigation-hub-architecture.md   # irrigation hub: top-level design
│   ├── 08-smart-irrigation-hub-requirement-decomposition.md   # irrigation hub: requirements per part
│   ├── 09-smart-irrigation-hub-requirements-review.md   # irrigation hub: conflicts and gaps
│   ├── 10-smart-irrigation-hub-market-analysis.md   # irrigation hub: rivals, prices, position
│   └── irrigation-hub/                           # pitch (PDF), renders, brand/ (brochures, final looks, trademark check, concept vs hardware)
├── phone-app/                   # irrigation hub: phone app (no code yet)
│   ├── PLAN.md                  # progress, timeline, work packages
│   ├── design/                  # screens, renders, canvas source, decisions
│   ├── guidelines/              # rules for screens and code
│   ├── lib/                     # outside libraries as submodules (none yet)
│   └── ios/                     # Xcode project (later)
├── hardware/                    # irrigation hub: boards, schematics, housings, renders (rev A draft)
├── scripts/
│   ├── env.sh                   # source in any terminal: loads toolchain, sets ZEPHYR_BASE, APP_DIR, SYSBUILD_DIR
│   └── setup-wizard.sh          # interactive setup (host / workspace phases)
├── .claude/agents/              # Claude Code agents: nrf-app (phone app design), nrf-hw (hardware), nrf-sales (brand, sales)
├── .claude/skills/              # Claude Code skills: nrf-develop, version (+ Matt Pocock set via symlinks)
├── .agents/skills/              # Matt Pocock skills, pinned in skills-lock.json
├── .gitmodules                  # ncs/nrf, shallow = true
└── .gitignore                   # build/, /ncs/* except ncs/nrf
```

| Path | Committed | Managed by |
|---|---|---|
| `app/`, `docs/`, `scripts/`, skills | yes | us |
| `ncs/nrf` | submodule pointer | `git submodule` (the SDK pin) |
| `ncs/.west`, `ncs/zephyr`, `ncs/modules/…` | **no** | `west update` |
| `build/` | **no** | CMake / west |

## Documentation

| Doc | Read it for |
|---|---|
| [app/README.md](app/README.md) | Walkthrough of the firmware: what each file in `app/` does, expected behaviour |
| [app/docs/system-architecture.md](app/docs/system-architecture.md) | Board, pins, interfaces, memory, presets, build flow |
| [app/docs/software-architecture.md](app/docs/software-architecture.md) | Layers, modules, threads, boot flow, error handling, known gaps |
| [app/docs/guidelines.md](app/docs/guidelines.md) | How to change the firmware: where things go, conventions, build, verify, merge |
| [03 – Toolchain setup](docs/03-toolchain-setup.md) | Setting up a Mac, how the submodule and west fit together, daily commands, SDK updates, troubleshooting |
| [04 – Verification](docs/04-verification.md) | Checks V1–V8 and the approval rule |
| [05 – SysML diagram conventions](docs/05-sysml-diagrams.md) | How every diagram is drawn: SysML kinds (bdd, ibd, pkg, act, sd, stm, req) in Mermaid |
| [00 – nRF52840 DK getting started](docs/00-nrf52840-dk-getting-started-macos.md) | Board details, why NCS 3.4.x, generic macOS flow |
| [01 – Zephyr OS](docs/01-zephyr-os-getting-started.md) | Zephyr concepts and comparison |
| [02 – Board bring-up](docs/02-nrf52840-dk-board-bringup.md) | Bring-up procedure for the DK |
| [06 – Irrigation hub requirements](docs/06-smart-irrigation-hub-requirements.md) | What the smart irrigation hub must do, and the test for each point |
| [07 – Irrigation hub architecture](docs/07-smart-irrigation-hub-architecture.md) | Top-level design: hub, nodes, soil probe, safety, evaluation, build order |
| [08 – Irrigation hub decomposition](docs/08-smart-irrigation-hub-requirement-decomposition.md) | Requirements split over hub, nodes, probe, app, Home Assistant and installation, with trace |
| [09 – Irrigation hub requirements review](docs/09-smart-irrigation-hub-requirements-review.md) | Conflicts between requirements, and what is missing |
| [10 – Irrigation hub market analysis](docs/10-smart-irrigation-hub-market-analysis.md) | Similar products, prices, gaps and possible routes |
| [Phone app](phone-app/README.md) | Irrigation hub: screens, decisions, guidelines, progress and plan |
| [Hardware](hardware/README.md) | Irrigation hub: board architecture, decisions, pin map, energy, schematics, housings |

## Working with Claude Code

- `nrf-develop` (`.claude/skills/nrf-develop/`) loads for build, flash and firmware work. It ends every change with a **verification gate**. Claude lists the V-checks and commands, then waits for you to reply `approved V3, V4` (or `rejected V4: …`). Until then it does not report the change as done, merge, push or tag.
- `nrf-sales` (`.claude/agents/nrf-sales.md`) is a separate agent for branding, brochures, pitches, market research and sales strategy of the irrigation hub. For example: *"use nrf-sales to update the rival prices"*. It asks before anything is sent, published or paid.
- `nrf-hw` (`.claude/agents/nrf-hw.md`) is the hardware engineer: architecture, parts, schematics, housings. Renders and CAD are generated by the scripts in `hardware/`.
- The Matt Pocock skills (`tdd`, `grilling`, `diagnosing-bugs`, `code-review`, `pr`, `wizard`, …) are pinned in `skills-lock.json`. Update them with `npx skills update`.

---

## Versioning guidelines

### Branches

| Branch | Purpose | Rules |
|---|---|---|
| `main` | Always builds; every commit on it has passed verification | No direct commits. Changes arrive only through merge requests. |
| `<type>/<topic>` | All work | `type` is one of the commit types below. `topic` is short kebab-case, optionally prefixed with an issue number. |

Examples: `feat/ble-gatt-service`, `fix/12-button-debounce`, `build/ncs-v3.4.3`, `docs/rtt-howto`, `ci/github-actions-build`.

- One topic per branch. Branch from the latest `main`, and rebase on `main` before opening the merge request.
- Delete the branch after it is merged.
- For an SDK bump, name the branch `build/ncs-<version>` and change nothing else in it.

### Commits

[Conventional Commits](https://www.conventionalcommits.org/) (`type(scope)!: summary`) with a structured body (`Why:` / `What:` / `Impact:`). The changelog and release notes are generated from these messages, so the header is written as a changelog line.

- The full format (types, scopes, body and footer rules, an example) is in [`.claude/skills/version/FORMAT.md`](.claude/skills/version/FORMAT.md). That file is the single source of truth for commit messages, `CHANGELOG.md`, release notes and tag messages.
- One logical change per commit. Every commit on `main` builds.
- In Claude Code, the `version` skill writes commits, the changelog, release notes and releases in this format. For example: *"commit this"*, *"update the changelog"*, *"draft release notes"*, *"release"*.

### Versions and tags

- Firmware follows **SemVer**, and the source of truth is [`app/VERSION`](app/VERSION). The boot log prints it (`nRF52840 starter v0.1.0 …`).
  - **MAJOR:** an incompatible change: the BLE protocol or advertising format, flash layout or partitions, pin assignments, or the bootloader/DFU format.
  - **MINOR:** a new backwards-compatible feature.
  - **PATCH:** a fix, or an SDK patch bump within 3.4.x.
  - While the version is `0.y.z`, the firmware is in development and MINOR may break things.
- **Tags:** annotated tags `vMAJOR.MINOR.PATCH` on `main`, for example `git tag -a v0.2.0 -m "v0.2.0: …"`.
  - Release candidates are `v0.2.0-rc1`, with `EXTRAVERSION = rc1` in `app/VERSION`.
  - **The tag must equal `v` + the boot-log version.**
- Tag only a commit that has passed **V1–V7** on hardware, recorded in its merge request. The release notes state the SDK version (`ncs/nrf` pin) and the FLASH/RAM numbers.
- Pushed tags are permanent. If a release is wrong, release a new PATCH.
- Release flow:
  1. Open a branch `chore/release-vX.Y.Z` that bumps `app/VERSION`.
  2. Merge it after verification.
  3. Tag the merge commit and push the tag.

### Merge request checklist

Copy this into the merge request (GitHub pull request) description:

```markdown
- [ ] Branch is `<type>/<topic>`, rebased on current `main`
- [ ] Commits follow Conventional Commits, one logical change each
- [ ] Pristine builds pass with zero warnings: `plain`, `ble`, `rtt` (V3); FLASH/RAM delta noted
- [ ] Required V-checks run **by a human** on the DK and recorded with the docs/04 record template
- [ ] Approval line present: `approved V…`
- [ ] `ncs/nrf` pointer unchanged, unless this is a `build/ncs-*` bump (then V1–V7 + release notes read)
- [ ] Nothing from `build/` or `ncs/*` (other than the submodule pointer), and no secrets or local overrides committed
- [ ] Docs updated if commands, procedures, presets or structure changed (README, docs/03, docs/04)
- [ ] `app/VERSION` bumped only in release merge requests
- [ ] Reviewed (`/code-review` or a human reviewer); review comments resolved
```

Merge with **rebase and fast-forward** so the logical commits stay on `main`. Squash only a branch whose commits are fix-ups of each other.
