# 11 – Smart irrigation hub: firmware work plan (proposal)

> **Status:** first proposal, 28 December 2026, **for the owner's review**. Effort is in developer-days for one developer. Dates assume a start on 4 January 2027 and are **estimates**, not commitments.
>
> **Related:** [07 architecture](07-smart-irrigation-hub-architecture.md) · [08 requirements per part](08-smart-irrigation-hub-requirement-decomposition.md) · [09 gaps](09-smart-irrigation-hub-requirements-review.md) · [hardware rev A](../hardware/README.md) · [phone app plan](../phone-app/PLAN.md) · [firmware guidelines](../app/docs/guidelines.md)

## Starting point and rules

- **Firmware today:** the starter app in [`app/`](../app/README.md) (LEDs, button, logs, BLE beacon), v0.1.0, on one **nRF52840 DK**, NCS v3.4.2.
- **HW-D14 approved, 28 December 2026:** the product hub uses the nRF5340 + nRF7002 module (AN02U53U).
- **Owner's rule, 28 December 2026:** work only on the nRF52840 DK, and buy no new DK, **until the firmware design is verified**. Gate G-FW below defines what "verified" means.

What follows from that rule:

1. **Hub and node logic are written for both chips.** Use only Zephyr APIs and devicetree aliases, and nothing specific to the nRF52 ([guidelines](../app/docs/guidelines.md)). The later move to the nRF5340 is a board change plus a network-core image in sysbuild. NCS v3.4.2 supports both chips, so it needs no SDK change.
2. **Wi-Fi, MQTT and Home Assistant wait.** The nRF52840 DK has no Wi-Fi, and the nRF7002 is new hardware. The hub gets a transport seam now, and the app talks to it over **Bluetooth first**. APP-6 already plans Bluetooth as the fallback path.
3. **Hub and node share one codebase.** Each is a role chosen by Kconfig (`CONFIG_DEWLY_ROLE_HUB`, `CONFIG_DEWLY_ROLE_NODE`), with presets `hub` and `node` next to `plain`, `ble` and `rtt`. One DK can then run either role.
4. **Most of the logic runs without a board.** Scheduler, limits, frost and order rules are plain C modules with ztest unit tests on `native_sim`, run in CI on Linux.

## Work packages

| WP | Work | Effort | Needs | Done when |
|---|---|---|---|---|
| FW1 | **Firmware design:** module, thread and state-machine views for hub and node, storage layout, the safety case for "the water always stops" (F5, NOD-1..5). SysML per [docs/05](05-sysml-diagrams.md) | 3 d | – | Owner approves the design |
| FW2 | **App ↔ hub interface** (= app WP2): Bluetooth GATT service, message set, versioning, discovery, pairing by button (G7), emergency stop (G2), history download. The same messages later run over Wi-Fi | 6 d | FW1, `nrf-app` | Interface document agreed for app and firmware |
| FW3 | **Hub ↔ node protocol:** order (litres, time limit, order number), status, faults, encryption and replay protection (NOD-1), response times (G6) | 4 d | FW1 | Protocol document approved |
| FW4 | **Project and CI:** roles and presets, module folders, ztest on `native_sim`, GitHub Actions building every preset and running the tests | 3 d | FW1 | Every pull request builds and tests by itself |
| FW5 | **Hub core logic, no hardware:** zones, one at a time and queue (HUB-1..8), invalid readings (HUB-10, 11), frost lock and emptying (HUB-12, 19..23), leak check (HUB-17), clock rules (G5) | 8 d | FW4 | Unit tests cover every HUB row marked Test or Simulation |
| FW6 | **Storage:** settings and history in flash (ZMS or NVS on internal flash, history on the DK's 8 MB QSPI flash), sized for two years (G16) | 4 d | FW5 | Survives a power cut test; size estimate written down |
| FW7 | **Hub role on the DK:** GATT service from FW2, pairing with button 1, STOP ALL on button 4, state and history to the app | 6 d | FW2, FW5 | The app's real Bluetooth client (app WP7) talks to the DK |
| FW8 | **Node role on the DK:** LED 1 as the valve, button 2 as flow pulses, closes on litres or time with no radio (NOD-2), closes at start-up (NOD-5), refuses below the reserve threshold (simulated, NOD-3) | 5 d | FW3, FW4 | V-checks on the DK approved |
| FW9 | **Hub ↔ node link** (docs/07 build step 1): one hub and one or more nodes talking over Bluetooth | 6 d | FW7, FW8, decision D-1 | "The LED goes off on time with the hub unplugged" |
| FW10 | **Link and memory budget on the nRF52840:** RAM and flash with N links; scale to 20 links, to size the nRF5340 port | 2 d | FW9 | Report with measured numbers |
| FW11 | **Update design (G8):** MCUboot, signed images, never while water runs, rollback. Design and DK test | 4 d | FW7 | One signed update and one rollback on the DK |
| | **Total** | **51 d** | | |

### Gate G-FW: firmware design verified

All of these must be true:

- FW1 to FW3 approved by the owner.
- FW5 and FW6 unit tests pass in CI.
- FW7 to FW9 V-checks approved on the DK ([docs/04](04-verification.md)).
- The FW10 report shows that the design fits.

**After G-FW, not in this plan:** buy the nRF5340 DK and the nRF7002 EK (or DK); port the hub; add Wi-Fi, MQTT and Home Assistant discovery (HUB-13, HUB-16); measure H-M6; bring up the real node board with the valve driver and the reserve (H-M1..H-M3). These get their own plan once G-FW is passed.

## Timeline

```mermaid
gantt
    title Dewly hub firmware (proposal)
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    section Design
    FW1 Firmware design            :fw1, 2027-01-04, 3d
    FW2 App to hub interface       :crit, fw2, after fw1, 6d
    FW3 Hub to node protocol       :fw3, after fw2, 4d
    section Build
    FW4 Project and CI             :fw4, after fw1, 3d
    FW5 Hub core logic             :fw5, after fw4, 8d
    FW6 Storage                    :fw6, after fw5, 4d
    FW7 Hub role on DK             :crit, fw7, after fw2 fw5, 6d
    FW8 Node role on DK            :fw8, after fw3 fw4, 5d
    FW9 Hub to node link           :fw9, after fw7 fw8, 6d
    FW10 Budget report             :fw10, after fw9, 2d
    FW11 Update design             :fw11, after fw10, 4d
    G-FW design verified           :milestone, gfw, after fw11, 0d
```

Calendar time with one developer working on firmware alone: G-FW lands around **mid-March 2027**. The app's WP2 is the same work as FW2. App WP7 can start once FW7 is done, in early February, which keeps the app's April beta date possible.

The chart is a Mermaid Gantt chart, which [docs/05](05-sysml-diagrams.md) allows for plans.

## Decisions for the owner

- [ ] **D-1: second device for FW9.** The link test needs two radios. Proposed: **a second nRF52840 DK**, the same board, about €50. That matches "only nRF52840", but it is a second DK. The alternative is to simulate the node in BabbleSim on Linux CI, at no cost but with about 3 days more effort and no proof on real radios.
- [ ] **D-2: roles in one app, as proposed,** or two apps (`app/hub`, `app/node`) with a shared library.
- [ ] **D-3: order of FW2 and FW3.** Proposed: FW2 first, because the phone app waits for it.
- [ ] Approve this plan, or change scope, order or effort.

## Gaps this plan depends on

These [docs/09](09-smart-irrigation-hub-requirements-review.md) gaps must be settled before or inside the WP named: G1 manual watering (FW2, FW5), G2 emergency stop time (FW2, FW7), G5 time (FW5), G6 response times (FW3), G7 pairing and security (FW2, FW3), G8 updates (FW11), G16 history size (FW6). The `[bracketed]` values in docs/08 are used as defaults until agreed.
