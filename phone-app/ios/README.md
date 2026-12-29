# iOS app: skeleton

> **State:** dummy app, version 0.1.0, 25 December 2026. Runs in the iPhone Simulator on a **simulated hub** with the example garden of the [renders](../design/README.md). No real hub, no developer account, no App Store.

## Run it on your Mac

Needs Xcode 16 or newer (Xcode 26 gives the glass tab bar of the design) and [Homebrew](https://brew.sh).

```bash
cd phone-app/ios
./scripts/bootstrap.sh      # installs XcodeGen if missing, generates Dewly.xcodeproj, runs the core tests, opens Xcode
```

In Xcode: pick the **Dewly** scheme and an iPhone simulator, then **Run** (⌘R). **Test** (⌘U) runs the UI tests.

The core package also tests on its own, without Xcode's window:

```bash
cd phone-app/ios/Packages/DewlyCore && swift test
```

No signing is needed for the Simulator. A real iPhone needs a development team (`DEVELOPMENT_TEAM` in `project.yml`) and a real bundle ID in place of `com.example.dewly`; that comes with the developer account.

## Reading the event log

Each line is one JSON event. In Xcode, the console shows the lines while the app runs. Look under the category of each module, for example `hub` or `zone`. In the Simulator, the file is in the app's container:

```bash
LOG="$(xcrun simctl get_app_container booted com.example.dewly.app data)/Library/Application Support/Logs/events.jsonl"
tail -f "$LOG"                                         # live
jq -c 'select(.module == "hub")' "$LOG"                # only hub calls
jq -r '"\(.module).\(.kind).\(.name)"' "$LOG" | sort | uniq -c   # counts per key, as the UI tests see them
```

The UI tests launch with `-eventlog-probe`. That shows the counts to the test through an invisible element `event-counts`. `EventLogUITests` checks exact counts after a fixed number of taps.

## Checking screens against the design

| Check | How |
|---|---|
| Every tab and screen | Tap through: Garden, a zone, Water now, the mode menu, the health tiles, Soil, History, Settings |
| Situations | **Settings › Design check**: normal day, water running, winter, urgent fault, Wi-Fi down |
| Dark mode | Simulator menu **Features › Toggle Appearance** (⇧⌘A) |
| Large text | Simulator **Settings › Accessibility › Display & Text Size › Larger Text**, or Xcode's Environment Overrides |
| Water by hand warning | Open **Herbs**, then Water now: it got water 40 min ago |
| Stop | Water **Tomatoes**; the bar with Stop sits above the tabs on every tab |

Parts that are drawn but not built show a **Soon** label: PDF report, family invites, adding zones, Wi-Fi change, notes and photos.

## Folders

```text
ios/
├── project.yml              # Xcode project definition (XcodeGen); Dewly.xcodeproj is generated, not in Git
├── scripts/bootstrap.sh     # one-step setup
├── Dewly/                   # the app (SwiftUI)
│   ├── App/                 #   entry, GardenStore, tabs, running bar
│   ├── Theme/               #   colours and type from guidelines/look.md
│   ├── Components/          #   card, drop, wetness bar, buttons
│   ├── Garden/              #   home, health report, zone, water by hand, modes, urgent, connection
│   ├── Soil/  History/  Settings/
│   └── Resources/           #   asset catalog, app icon
├── DewlyUITests/            # walks the main paths; EventLogUITests counts events per module
└── Packages/DewlyCore/      # model, rules, HubClient, simulated hub, event log, unit tests
```

`DewlyCore` is our own code, so it lives here and not in [`lib/`](../lib/README.md), which is for outside libraries only.

## How it fits together

- Screens read `GardenStore` and never talk to the hub themselves.
- `GardenStore` sends every wish through one `HubClient`. Today that is `MockHub`; the real Wi-Fi, Bluetooth and Home Assistant clients replace it in work packages A3 and A7 of [PLAN.md](../PLAN.md) without touching the screens.
- Every screen, tap and hub call goes into one **JSON event log** (`DewlyCore/EventLog.swift`). `LoggingHubClient` wraps the hub and logs each call and its answer. Format and rules: [engineering.md › Logging](../guidelines/engineering.md#logging).
- The rules from [product-rules.md](../guidelines/product-rules.md) live in `DewlyCore/Rules.swift` and are unit tested: the 2 h warning, 24 h wait after water by hand, daily limit, winter lock, one zone at a time.

## Known limits of the dummy

- Gabarito is not bundled; headlines use the rounded system font.
- History shows one example week; month and year are **Soon**.
- The zone chart draws an example week from today's value.
- Written on a machine without Xcode: the first build on a Mac is the first compile. Report any build error and it gets fixed in the same pull request.
