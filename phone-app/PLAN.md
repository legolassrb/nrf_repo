# Phone app: progress and plan

> State on 25 December 2026. Effort in developer-days for one developer; dates assume a start on 4 January 2027 and are **estimates**, not commitments.

## Where it stands

**Design is nearly complete; the app is a dummy.** 25 screens are drawn, the owner has made 14 design decisions, and 6 screens are still missing. A dummy app (0.1.0) runs in the Simulator on a simulated hub, with unit and UI tests. There is no interface to the real hub yet.

| Part | State | Where |
|---|---|---|
| Requirements for the app | APP-1 to APP-7 and APP-9 agreed; APP-8, HAS-3 and changes to HUB-5, G1, APP-5 proposed | [docs/08](../docs/08-smart-irrigation-hub-requirement-decomposition.md), [design.md](design/design.md) |
| Screens | 25 of about 31 drawn | [design/](design/README.md) |
| Design source | In the repo since this version, master on the canvas | [design/source/](design/source/README.md) |
| Guidelines | Product, iOS, look and words agreed; engineering proposed | [guidelines/](guidelines/README.md) |
| Agent | `nrf-app`, follows the guidelines and grills before each decision | [nrf-app.md](../.claude/agents/nrf-app.md) |
| Interface to the hub | Not started | — |
| App code and tests | Dummy app on a simulated hub: all tabs, main screens, rules unit tested, UI smoke tests. No libraries | [ios/](ios/README.md), [lib/](lib/README.md) |

### How it is versioned today

- Everything is plain files in this repo, on `main` through pull requests 3, 5 and 6. No tag, no version number, no Git LFS; the 26 pictures add about 5 MB.
- The design canvas holds the master. From this version on, its source files are copied into [design/source/](design/source/README.md) with every change, together with the renders.
- When coding starts, the app gets its own version and tags ([engineering.md](guidelines/engineering.md), proposed).

## Timeline

Done work on the left, planned work from January. Calendar time; one developer.

```mermaid
gantt
    title Dewly phone app
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    section Done
    Requirements APP-1 to APP-7          :done,   r0,  2026-12-19, 1d
    Grill and first 24 screens           :done,   d0,  2026-12-20, 1d
    Repo reference and agent (PR 3, 5)   :done,   d1,  2026-12-20, 1d
    Decisions and screen 05b (PR 6)      :done,   d2,  2026-12-21, 1d
    Structure, guidelines, plan          :done,   d3,  2026-12-24, 1d
    Dummy app and project skeleton       :active, d4,  2026-12-25, 1d
    section Design
    WP1 Missing screens                  :wp1, 2027-01-04, 7d
    Design approved                      :milestone, m1, after wp1, 0d
    section Interface
    WP2 App to hub interface             :crit, wp2, 2027-01-04, 14d
    section Build
    WP3 Project, CI, engineering rules   :wp3, after m1, 4d
    WP4 Data model and mock hub          :wp4, after wp2 wp3, 7d
    WP5 Garden, zones, by hand, modes    :wp5, after wp4, 14d
    WP6 Soil, history, export            :wp6, after wp5, 10d
    WP7 Wi-Fi, Bluetooth, setup, pairing :crit, wp7, after wp6, 14d
    WP8 Alerts                           :wp8, after wp7, 10d
    WP9 Family, widget, Serbian, access  :wp9, after wp8, 10d
    section Test
    WP10 Tests, user tests, beta         :wp10, after wp9, 10d
    TestFlight beta                      :milestone, m2, after wp10, 0d
    section Outside the team
    Apple account and Local Push request :ext1, 2027-01-04, 42d
    Trademark check for Dewly            :ext2, 2027-01-04, 42d
```

At this pace the beta reaches TestFlight around **early April 2027**. A second developer could run WP6 next to WP7 and WP8 next to WP9, which saves about three weeks. Red bars are on the critical path: they need the hub firmware.

This chart is a Mermaid Gantt chart, not a SysML view; [docs/05](../docs/05-sysml-diagrams.md) allows it for plans.

## Requirements

| ID | What | Decided | Drawn | Built | Verified |
|---|---|---|---|---|---|
| APP-1 | Zones and pairing | Yes | Partly: zones yes, pairing no | No | No |
| APP-2 | Guide a soil measurement | Yes | Partly: step 2 and result; steps 1 and 3 no | No | No (user test) |
| APP-3 | Plant, soil, feed, notes, photos per bed | Yes | Partly: only the entry row | No | No |
| APP-4 | Hours, litre limits, frost and start limits | Yes | Partly: shown, not edited | No | No |
| APP-5 | Alerts | Yes, change proposed | Yes | No | No |
| APP-6 | Home network, and Bluetooth near the hub | Yes | Yes | No | No |
| APP-7 | Pipes emptied; empty now and refill | Yes | Yes, as Winter mode | No | No (user test) |
| APP-8 | Opt-in alert relay | Proposed | No screen needed | No | No |
| HAS-3 | Overview in Home Assistant | Proposed | Not in this app | No | No |
| APP-9 | Event log in JSON Lines | Yes, 29 Dec | No screen needed (sharing it later needs one) | Yes, in the dummy app | Unit and UI tests that count events |
| G1 | Water by hand | Owner decided, text proposed | Yes | No | No |
| G2 | Emergency stop | Partly: 10 s limit open | Yes | No | No |
| G7 | Pairing and security | No | No | No | No |
| G13 | Calibration, dry and wet point | No | No | No | No |
| G14 | Replace a node | No | No | No | No |
| G15 | Alerts: speed and repeat | Partly: channels decided | Yes | No | No |
| G16 | Two years of history, export | Partly: export decided, storage open | Yes | No | No |
| G20 | Household users | Yes | Yes | No | No |

## Work packages

| WP | Work | Effort | Needs | Done when |
|---|---|---|---|---|
| WP1 | Draw the missing screens: pairing, replace a node (G14), dry and wet point (G13), firmware update (G8), zones waiting more than a night, empty and loading states | 4 d | Answers to the grill | Owner approves the whole design |
| WP2 | Write the app to hub interface: messages over Wi-Fi and Bluetooth, discovery, security, history download. With `nrf-develop` | 6 d | Hub architecture (docs/07) | Interface document agreed by app and firmware |
| WP3 | Xcode project in `ios/`, CI build, `lib/` and version rules in force | 3 d | WP1, engineering rules agreed | Empty app builds and tests on every pull request |
| WP4 | Data model and a mock hub with the example garden | 5 d | WP2, WP3 | Every screen can run without hardware |
| WP5 | Garden, health report, zone, water by hand with the 2 h warning, Stop, modes | 10 d | WP4 | Screens match renders 01 to 06 |
| WP6 | Soil guide and results, history, PDF and CSV export | 7 d | WP5 | Screens match renders 12 to 16 |
| WP7 | Real links: Wi-Fi discovery, Bluetooth fallback, first start and pairing | 10 d | WP2, hub firmware with the interface | Works with a real hub on the DK |
| WP8 | Alerts: Home Assistant (HAS-3), Local Push at home, relay | 7 d | WP7, Apple entitlement, relay host | The three alerts arrive on a locked phone |
| WP9 | Family roles, widget, Serbian Cyrillic, accessibility pass | 7 d | WP6 | Large text, VoiceOver and Cyrillic pass |
| WP10 | Unit, UI and screenshot tests; user tests of APP-2 and APP-7; TestFlight beta | 7 d | WP8, WP9 | Beta in TestFlight, all APP rows verified |
| | **Total** | **66 d** | | |

## Decisions needed before coding

- [ ] Approve or change the [proposals in design.md](design/design.md).
- [ ] Approve or change the [engineering rules](guidelines/engineering.md): SwiftUI, iOS [26], libraries as submodules, versioning.
- [ ] Move the proposed requirement text into docs/08 and 09.
- [ ] Who runs the alert relay, and where.
- [ ] Apple developer account in whose name, and when to ask Apple for Local Push Connectivity.
- [ ] Trademark check for Dewly before any public app listing.
