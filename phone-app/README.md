# Dewly phone app

> **State:** design nearly complete; a dummy app runs in the Simulator on a simulated hub (25 December 2026). Progress, timeline and plan: [PLAN.md](PLAN.md).

The phone app of the [smart irrigation hub](../docs/07-smart-irrigation-hub-architecture.md). iPhone comes first, Android follows with the same flows. It shows whether the garden and the system are healthy, waters a zone by hand, guides soil measurements, and exports the hub's data. **The hub decides when to water.** The app shows, asks and adjusts.

![All 25 screens](design/overview.jpg)

## Folders

```text
phone-app/
├── README.md          # this file
├── PLAN.md            # progress, timeline, requirement state, work packages
├── design/            # what the app looks like
│   ├── README.md      #   screen map, links to the hub, all screens
│   ├── design.md      #   decisions, proposals, open questions, requirement changes
│   ├── overview.jpg   #   all screens on one sheet
│   ├── renders/       #   one PNG per screen
│   └── source/        #   editable source of each screen, from the design canvas
├── guidelines/        # rules for new screens and for the code
│   ├── product-rules.md
│   ├── ios-platform.md
│   ├── look.md
│   ├── words.md
│   └── engineering.md #   proposed
├── lib/               # outside libraries as git submodules (none yet)
└── ios/               # Xcode project: dummy app on a simulated hub (see ios/README.md)
```

| Start with | If you want to |
|---|---|
| [design/README.md](design/README.md) | See every screen and how they connect |
| [design/design.md](design/design.md) | Know what is decided and what is still open |
| [guidelines/](guidelines/README.md) | Design or build something new |
| [PLAN.md](PLAN.md) | See what is done and what comes next |

The [`nrf-app` agent](../.claude/agents/nrf-app.md) looks after this folder.
