# Engineering rules

> **Proposed, not yet agreed.** No app code exists yet. These are starting points for work package WP3 in [PLAN.md](../PLAN.md); the owner confirms or changes them before coding starts.

## Platform

- Swift and SwiftUI. Lowest iOS version [26], the first with Apple's glass bars that the design uses. The dummy app targets iOS 18 so it also builds with Xcode 16; raise it when this rule is agreed.
- One Xcode project in [`ios/`](../ios/README.md), generated from `project.yml` with XcodeGen. Logic that has no screen lives in the local package `ios/Packages/DewlyCore` and is tested with `swift test`. Android comes later in `android/`, with the same flows.

## Structure

- Screens hold no logic. Each screen reads a model, and the model talks to one `HubClient`.
- `HubClient` hides the link: Wi-Fi, Bluetooth or Home Assistant. Screens never know which one is used.
- A mock hub with the example garden of the renders, so every screen runs without hardware.
- Every screen, tap and hub call is logged as one JSON event ([Logging](#logging)). Screens log through `store.log`; hub calls are logged by `LoggingHubClient`, never by hand.

## Logging

> **Agreed 29 December 2026** (APP-9 in [docs/08](../../docs/08-smart-irrigation-hub-requirement-decomposition.md)). Built in the dummy app.

The app writes an **event log in JSON Lines**: one JSON object per line, one line per event. It explains what happened when something goes wrong, and it lets tests count events instead of guessing from the screen.

### What is logged

| Module (`module`) | Kind (`kind`) | Names (`name`) |
|---|---|---|
| `app` | `launch` | `start`, with `version` and `scenario` |
| `garden`, `zone`, `waterNow`, `modes`, `urgent`, `soil`, `history`, `settings`, `designCheck` | `screen` | each time a screen appears: `garden`, `zone`, `water-now`, `modes`, `health-report`, `connection`, … |
| the same | `tap` | the control's accessibility identifier: `water-now`, `start-watering`, `mode-Winter`, `mode-apply`, `more`, `less`, `close`, `urgent-done`, `export-csv`, … |
| `runningBar` | `tap` | `stop` |
| `hub` | `call`, then `result` or `error` | `garden`, `history`, `water`, `stopAll`, `setMode`, with `ms` and `outcome` (`ok`, `refused`, `failed`) |
| `store` | `error` | `message`: the store showed a hub refusal or failure |

The mock hub's clock (`advance`, once a second while water runs) is **not** logged.

### Line format, schema version 1

```json
{"fields":{"litres":"24","outcome":"ok","ms":"3","zone":"1"},"kind":"result","level":"info","module":"hub","name":"water","seq":14,"ts":"2026-12-29T15:20:01.123Z","v":1}
```

| Key | Meaning |
|---|---|
| `v` | Schema version. Raise it when a key changes meaning |
| `seq` | 1, 2, 3, … from app start; keeps the order when time stamps are equal |
| `ts` | UTC, ISO 8601 with milliseconds |
| `level` | `debug`, `info`, `warning` (a refusal), `error` (a failure) |
| `module`, `kind`, `name` | What and where. `module.kind.name` is the **key** that tests count |
| `fields` | Small string values: ids, numbers, outcomes |

Keys are sorted, so the same event always gives the same line.

### Rules

- **No personal data:** no names of people, no addresses, no Wi-Fi names or passwords, no keys or tokens, no notes or photos. Use ids, so `zone: "3"`, not the bed's name.
- **Stays on the phone.** The log is not sent anywhere. Sharing it is a later screen, which needs a design first.
- **Bounded:** `events.jsonl` rotates at 512 KB and keeps 2 older files, so at most 1.5 MB.
- **Stable names:** a `tap` uses the control's accessibility identifier. Renaming one changes the tests that count it.
- **New control or screen:** add its `tap` or `.logScreen(...)` in the same pull request, plus a counting UI test when it is on a main path.

### Architecture

```mermaid
---
title: "bdd [package] DewlyCore [Event log]"
---
classDiagram
    class EventLog {
        <<block>>
        +record(module, kind, name, fields) AppEvent
        +count(module, kind, name) Int
        +counts() Map
        +recent() AppEvent[*]
        +capacity : Int = 500
    }
    class AppEvent {
        <<block>>
        +v : Int = 1
        +seq : Int
        +ts : Date
        +level : EventLevel
        +module : EventModule
        +kind : EventKind
        +name : String
        +fields : Map
    }
    class EventSink {
        <<interface>>
        +write(event, line)
    }
    class JSONLinesFileSink {
        <<block>>
        +maxBytes : Int = 512 KB
        +keep : Int = 2
    }
    class OSLogSink {
        <<block>>
    }
    class LoggingHubClient {
        <<block>>
    }
    class HubClient {
        <<interface>>
    }
    class MockHub {
        <<block>>
    }
    EventLog *-- "0..500" AppEvent : recent
    EventLog o-- "*" EventSink : sinks
    EventSink <|.. JSONLinesFileSink
    EventSink <|.. OSLogSink
    HubClient <|.. LoggingHubClient
    HubClient <|.. MockHub
    LoggingHubClient o-- "1" HubClient : base
    LoggingHubClient ..> EventLog : «use»
```

```mermaid
---
title: "ibd [block] DewlyApp [Event flow]"
---
flowchart LR
    subgraph APP["«block» DewlyApp"]
        SCR["screens : View [*]<br/>.logScreen, store.log.tap"]
        ST["store : GardenStore"]
        LOG["log : EventLog"]
        LHC["hub : LoggingHubClient"]
        PRB["probe : EventProbe<br/>only with -eventlog-probe"]
    end
    MH["base : MockHub<br/>later Wi-Fi, Bluetooth, HA"]
    FILE["file : events.jsonl<br/>Application Support/Logs"]
    OSL["oslog : unified log<br/>Xcode console, Console.app"]
    UIT["uitest : DewlyUITests"]
    SCR -->|"«flow» screen, tap"| LOG
    SCR -->|"wish"| ST
    ST -->|"call"| LHC
    LHC -->|"call"| MH
    LHC -->|"«flow» call, result, error"| LOG
    ST -->|"«flow» store error"| LOG
    LOG -->|"«flow» JSON line"| FILE
    LOG -->|"«flow» JSON line"| OSL
    LOG -->|"«flow» counts"| PRB
    PRB -->|"accessibility value"| UIT
```

`EventLog` is synchronous and thread-safe, so a button action logs without `await`. With `-eventlog-probe` on launch, a 1-point element `event-counts` carries the counts as JSON. UI tests read it, and it is never visible to a person.

### Tests

- Unit tests (`EventLogTests.swift`) cover:
  - one line per event, all keys present, the exact time format, and decoding back to the same event
  - counts per key and per module, the memory limit, unique `seq` under concurrent writes
  - file rotation
  - `LoggingHubClient`: one `call` and one `result` per call, a refusal logged as a warning and still thrown, the clock not logged
- UI tests (`EventLogUITests.swift`) count events per module after a fixed number of taps. For example, two taps on Water now give `zone.tap.water-now = 2` and `waterNow.screen.water-now = 2`, and Water then Stop gives exactly one `hub.call.water` and one `hub.call.stopAll`.

## Libraries

- Apple's frameworks first: SwiftUI, Network, Core Bluetooth, Network Extension, WidgetKit, Swift Charts.
- Anything from outside goes into [`lib/`](../lib/README.md) as a git submodule, pinned to a tag, and is added to Xcode as a local Swift package. No package pulled straight from the internet at build time.
- Each library needs a licence that fits the repo (licensing notes in the owner's private project, `docs/11`).

## Tests

- Unit tests for every model and for `HubClient` against the mock hub.
- UI tests for the main paths: water by hand, Stop, change mode, export.
- A screenshot test per screen in light, dark and large text, compared with [design/renders](../design/renders/).

## Versioning

- The app has its own version, apart from the firmware's `app/VERSION`: `phone-app/VERSION`, semantic versioning, starting at 0.1.0.
- Tags `phone-app-v<version>`. Commits use the scope `phone-app` ([version skill](../../.claude/skills/version/FORMAT.md)).
- CI on GitHub Actions: build and test on every pull request that touches `phone-app/`.
