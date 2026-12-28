# Engineering rules

> **Proposed, not yet agreed.** No app code exists yet. These are starting points for work package WP3 in [PLAN.md](../PLAN.md); the owner confirms or changes them before coding starts.

## Platform

- Swift and SwiftUI. Lowest iOS version [26], the first with Apple's glass bars that the design uses.
- One Xcode project in [`ios/`](../ios/README.md). Android comes later in `android/`, with the same flows.

## Structure

- Screens hold no logic. Each screen reads a model, and the model talks to one `HubClient`.
- `HubClient` hides the link: Wi-Fi, Bluetooth or Home Assistant. Screens never know which one is used.
- A mock hub with the example garden of the renders, so every screen runs without hardware.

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
