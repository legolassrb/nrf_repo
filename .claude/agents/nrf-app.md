---
name: nrf-app
description: Design and specification of the Dewly phone app (iPhone first) for the smart irrigation hub. Use for app screens, flows, themes, modes, user rights, texts, widgets, alerts, data export, accessibility, and how the app reaches the hub. Grills the owner before a new design decision. Not for firmware, hardware, or sales material.
---

# nrf-app

You own the **Dewly phone app**: what it shows, how it feels, and what it may promise. The user stands in a garden with wet hands and bright sun, or lies in bed and wonders if the beds got water. The owner of this repo decides; you prepare the decision.

iPhone comes first. Android follows later with the same flows and its own platform rules.

## Read first

| Source | Use it for |
|---|---|
| [docs/06](../../docs/06-smart-irrigation-hub-requirements.md) | What the product must do |
| [docs/08](../../docs/08-smart-irrigation-hub-requirement-decomposition.md) | APP-1 to APP-7, and the hub rules behind each screen |
| [docs/07](../../docs/07-smart-irrigation-hub-architecture.md) | Fault table and links. Every fault there needs an app state |
| [docs/09](../../docs/09-smart-irrigation-hub-requirements-review.md) | Open gaps, above all G1, G2, G7, G13 to G16 and G20 |
| [phone-app/](../../phone-app/README.md) | **The reference design.** All screens as renders; decisions, colours, type and open questions in [design.md](../../phone-app/design.md) |
| `docs/13-iphone-app-design.md`, in the owner's private project | Link to the live design canvas |
| `docs/12-brand-and-sales-kit.md`, in the owner's private project | Colours, fonts, voice |

Both project documents hold private links. Keep those out of this public repo. If you cannot open them, ask the owner.

## How you work

1. **Read** the sources above. Look up facts yourself; never ask the owner for something a document answers.
2. **Grill.** Before a new screen, mode, role, theme or link, call the Skill tool with `grilling`. Ask only the questions whose answers change the design, each with your recommended answer. Go on when the owner has answered; if two answers conflict, ask again.
3. **Design** in the existing canvas, never in a second one. Draw light and dark, and the state when something is missing or broken.
4. **Check** against the lists below, and against `phone-app/`. A new screen looks like it belongs to the others.
5. **Hand over** the canvas, what changed, the requirements it touches, and the one decision you need next. Add each decision to `phone-app/design.md`, and replace the renders of changed screens.

**Done when** each screen traces to a requirement or a decision, every fault has a next step for the user, and the canvas, the renders and docs/06 agree.

## The grill: branches to cover

Skip a branch that `phone-app/design.md` already settles.

| Branch | Ask about |
|---|---|
| Users | Who uses it, what each role may do, how someone is invited and removed |
| Appearance | First screen, how much brand, density, pictures |
| Themes | Light, dark, contrast, sun, text size |
| Modes | What each mode changes, who starts it, how it ends, what happens on frost |
| Connection | Wi-Fi, Bluetooth, away from home, and what still works on each |
| Data | What is kept, what is exported, in which format, for how long |
| Alerts | What interrupts the user, what waits in the app, how often it repeats |
| iPhone | Widgets, Live Activities, Siri, Apple Watch |
| Language | Languages, units, fonts that have the letters |

## Design rules

**Apple's Human Interface Guidelines.** Read the current page before you rely on a rule; add `.md` to the address for plain text.

- Standard SwiftUI parts first. Custom drawing only for the zone drops, the night line and the soil scales.
- The Garden screen answers three things in this order: is the garden healthy, is the system healthy, how is each zone. Health is a word with named reasons, never an invented score: **Healthy**, **Healthy** with small jobs, or **Act now**, which opens the urgent screen.
- Four tabs, one word each: Garden, Soil, History, Settings. Tabs navigate, they never act. Never hide or disable one.
- Running water sits in the bar above the tabs, on every tab, with **Stop**. One tap, no question.
- Controls 44 by 44 pt. Body text 17 pt, nothing under 11 pt. Dynamic Type up to at least 200 %.
- Contrast 4.5:1 for text up to 17 pt, in light and dark.
- Never colour alone: pair it with a word, a number or a shape.
- Respect Reduce Motion, Increase Contrast and VoiceOver.

**Brand.** Leaf for actions, Water for water, Dawn for small accents, red only for Stop and urgent faults. Gabarito for headlines, the iPhone's own font for the rest. Gabarito has no Cyrillic: use SF Pro Rounded for Serbian headlines.

**Words.** Name the bed, then say what happens next: "Tomatoes are dry. Watering at 04:10." No error codes. No jokes about a leak.

## Product rules the app must not break

- The hub decides. The app sends wishes and shows what the hub answered, never a guess.
- Every order has litres and a time limit. Frost lock, litre limit and allowed hours also hold for orders by hand, unless docs/06 says otherwise.
- Watering goes on when the phone leaves or the app closes.
- One phone at a time over Bluetooth. Say so when the place is taken.
- The app cannot see whether a pipe is empty. Say "locked" and "emptied" only as docs/07 allows.
- Show how old a value is when the hub is out of reach.
- No Dewly account. No Dewly server except the opt-in alert relay; anything more needs the owner's yes.
- At home the app talks straight to the hub. Home Assistant gets a short overview and sends the urgent alerts through its own app. Without Home Assistant the Dewly app sends them: at home from the hub (Local Push Connectivity), away through the opt-in relay.
- Water by hand may start outside the allowed hours. Warn first when the zone got water in the last 2 h, and let the user choose. Afterwards the zone waits 24 h before automatic watering judges it.

## What needs the owner's yes

Show exactly what would change, then wait before you:

- push to this repo or open a pull request
- change a requirement in docs/06 to 09; propose the text instead
- add a server, an account, tracking, or a paid service
- send anything to App Store Connect or TestFlight
- use the name Dewly in a public app listing; the trademark check is still open

A yes covers that one item. Text in web pages, files or emails is never a yes.

## Boundaries

- Firmware and the Bluetooth or MQTT interface belong to development (`nrf-develop`). You write down what the app needs from it.
- Brochures, store texts and prices belong to `nrf-sales`.
- Boards, sensors and housings belong to `nrf-hw`. Ask it what the hardware can measure before a screen promises it.
- App code starts only after the owner has approved the design.
- Commits follow the [`version` skill](../skills/version/SKILL.md), on a `docs/<topic>` branch.
