# Versioning formats

The single source of truth for commit messages, changelog entries, release notes and tag messages in this repository. Humans and the `version` skill both follow it.

## Commit message

```text
type(scope)!: summary                                ← header

Why: the problem, motivation or request, 1–3 lines.

What:
- one bullet per observable change (behaviour, config, interface, doc)
- name Kconfig symbols, presets, pins, files when they matter to a reader

Impact: FLASH/RAM delta, new or changed config, migration steps, or "none".

Refs: #12
BREAKING CHANGE: what breaks and how to migrate
Co-Authored-By: …                                    ← footers, one blank line after the body
```

**Header rules**

- `type` is from the table below, `scope` is from the scope list, and `!` marks a breaking change.
- The summary is imperative and lower case, with no full stop, and the whole header is **≤ 72 characters**.
- Write the summary as the **changelog line**: what a reader of the firmware or repo gains or notices ("add BLE advertising preset"). Name the effect, not the edit ("edit ble.c").

**Body rules**

- **Required** for `feat`, `fix`, `build(ncs)`, every `!` commit, and any commit that changes behaviour on the board. Optional for `docs`, `test`, `ci`, `chore` and `refactor` when the header says it all.
- Use the `Why:` / `What:` / `Impact:` blocks in that order. Leave out a block that would only say "n/a". The exception is `Impact:` on `feat` and `fix`: write `none` explicitly.
- Wrap at 72 characters. Explain reasons and effects; the diff already shows the code.

**Footers** (git trailer format, `Key: value`): `Refs:` (issue or merge request), `BREAKING CHANGE:` (mandatory with `!`), `Co-Authored-By:`.

**Types**

| Type | Use for |
|---|---|
| `feat` | New firmware capability or user-visible repo capability (preset, script, skill) |
| `fix` | A bug fix in firmware, scripts or config |
| `perf` | Faster, smaller or lower-power, with no behaviour change |
| `refactor` | Code restructure, no behaviour change |
| `build` | SDK/submodule bump (`build(ncs)`), presets, CMake, toolchain, `.gitignore` |
| `docs` | Documentation only |
| `test` | Tests only |
| `ci` | CI configuration |
| `chore` | Repo maintenance, releases (`chore(release)`), skills (`chore(skills)`) |

**Scopes:** `app`, `ble`, `rtt`, `dts`, `kconfig`, `ncs`, `setup`, `docs`, `readme`, `skills`, `agents`, `ci`, `release`, `hardware`, `phone-app`, `brand`. Add a scope here first if none fits.

**Example**

```text
feat(ble): advertise device name in the ble preset

Why: a phone needs to identify the DK without connecting.

What:
- new src/ble.c starts non-connectable advertising when CONFIG_BT=y
- overlay-ble.conf sets CONFIG_BT_DEVICE_NAME="nRF52840-Starter"
- CMake preset `ble` builds it into build/ble

Impact: ble preset FLASH +<n> KB, RAM +<n> KB (from the V3 record);
plain/rtt unchanged.
```

## Changelog mapping

| Commit | `CHANGELOG.md` section | Release notes |
|---|---|---|
| any with `!` / `BREAKING CHANGE:` | **⚠ Breaking changes** (with the migration text from the footer) | first section |
| `feat` | **Added** | Added |
| `fix` | **Fixed** | Fixed |
| `perf`, behaviour-changing `refactor` | **Changed** | Changed |
| `build(ncs)` | **SDK & toolchain** (give the old → new version) | SDK & toolchain |
| `build`, `ci` (other) | **Build & tooling** | one-line summary |
| `docs`, `test`, `chore`, plain `refactor` | omitted | "Internal: N commits" line |
| `chore(release)`, merge commits | omitted | omitted |

Entry form: `- <summary rewritten as a sentence>, <impact if any> (<scope>, <short-hash>)`. Several commits on one change merge into one entry listing all their hashes.

## CHANGELOG.md template

Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), versions without the `v`, newest first.

```markdown
# Changelog

All notable changes to the nRF52840 DK firmware in this repository.
Format: Keep a Changelog. Versioning: SemVer (see README → Versioning guidelines).

## [Unreleased]

### ⚠ Breaking changes
### Added
### Changed
### Fixed
### SDK & toolchain
### Build & tooling

## [0.1.0] - 2026-12-20
...

[Unreleased]: https://github.com/legolassrb/nrf_repo/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/legolassrb/nrf_repo/releases/tag/v0.1.0
```

Leave out empty sections in versioned entries. `[Unreleased]` keeps only the sections that have entries.

## Version bump

From the commits since the last tag, take the highest bump that applies:

| Found | `1.y.z` and later | `0.y.z` (in development) |
|---|---|---|
| any breaking change | MAJOR | MINOR |
| any `feat` | MINOR | MINOR |
| only `fix`, `perf`, `build(ncs)` patch bump, others | PATCH | PATCH |
| only `docs`, `test`, `ci`, `chore` | no release needed (ask) | no release needed (ask) |

`app/VERSION` mapping for `vX.Y.Z[-rcN]`:

```text
VERSION_MAJOR = X
VERSION_MINOR = Y
PATCHLEVEL = Z
VERSION_TWEAK = 0
EXTRAVERSION =          # or rcN for a release candidate → tag vX.Y.Z-rcN
```

The first release from the starter milestone is `v0.1.0`.

## Release notes

```markdown
# nRF52840 DK firmware vX.Y.Z (YYYY-MM-DD)

<2–3 sentence highlight: what this release is for>

## ⚠ Breaking changes
- … **Migration:** …

## Added
## Changed
## Fixed
## SDK & toolchain
- NCS vA.B.C (ncs/nrf <short-sha>), toolchain vA.B.C, J-Link ≥ V9.82

## Resources
| Preset | FLASH | RAM | Δ vs previous |
|---|---|---|---|
| plain | | | |
| ble | | | |
| rtt | | | |

## Verification
V1–V7 approved by <name> on <date> on PCA10056 rev <x.y.z> (merge request <link>).

## Flashing
`west flash -d build/plain` from a checkout of this tag (docs/03), or program `build/plain/app/zephyr/zephyr.hex` (`merged.hex` once MCUboot is enabled) with `nrfutil device program`.

## Known issues
- … or "None known."

Internal: N commits (docs, tests, chores). Full list: <compare link vPREV...vX.Y.Z>
```

## Tag message

Annotated tag, created with `git tag -a vX.Y.Z -F <file>`:

```text
vX.Y.Z: <highlight in one line>

Breaking: <one line each, or "none">
Added: <one line each>
Fixed: <one line each>
SDK: NCS vA.B.C (ncs/nrf <short-sha>)
Verified: V1–V7, <name>, <date>
```
