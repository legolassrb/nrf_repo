# Dewly phone app: design reference

> Version of 20 December 2026. Screens: [README](README.md). Requirements: [06](../docs/06-smart-irrigation-hub-requirements.md), [08](../docs/08-smart-irrigation-hub-requirement-decomposition.md) (APP-1 to APP-7), gaps G1 to G20 in [09](../docs/09-smart-irrigation-hub-requirements-review.md).

## Decisions of the owner

| Topic | Decision |
|---|---|
| Away from home | Through the owner's Home Assistant. No Dewly cloud, no Dewly account |
| At home | Wi-Fi. Bluetooth near the hub for setup, and when Wi-Fi is down |
| Users | Two roles: owner and family. No guests |
| Family may | See everything, stop all water, water one zone within the limits |
| Home page | One sentence, health of garden and system, all zones, tonight's plan |
| Appearance | Standard iOS parts in Dewly colours, Gabarito for headlines |
| Themes | Light and dark, follow the iPhone. Plus Increase Contrast and large text |
| Modes | Automatic, Pause (1 to 7 days), Holiday, Winter. New planting is set per zone |
| Water by hand | Litres, with the time shown |
| Export | CSV table and PDF garden report, through the share sheet |
| Alerts | Notify only for urgent faults: leak, failed frost emptying, main valve lost. The rest waits in the app |
| Outside the app | Home Screen widget. No Live Activity and no Siri in the first version |
| Languages | English and Serbian Cyrillic |

## Proposed, not confirmed yet

- Health is a word with reasons, not a score: **Healthy**, **Healthy** with small jobs, or **Act now**, which opens the urgent screen.
- **Stop** closes every valve with one tap and asks nothing.
- New planting: one extra small dose a day, at the end of the allowed hours, inside the daily limit, for 7 to 21 days. Start value 14.
- A family member joins with a QR code, only at home or next to the hub.
- Urgent alerts go to owner and family.
- "Pipes are empty" follows the brand voice, but the system only knows that the valve is locked and no water flows.

## Open questions

1. **How do urgent alerts reach the iPhone?** A notification to a closed app passes through Apple's push service, and the sender needs the app maker's key. Without a Dewly server, the alert cannot come from the Dewly app everywhere. Options:
   - Home Assistant's own app shows the alert. No server, but a second app. Suggested for the first version.
   - A very small Dewly relay sends only the alert. Home Assistant [supports app push through such a service](https://developers.home-assistant.io/docs/api/native-app-integration/notifications). Better for buyers, but needs upkeep.
2. **What talks to the app at home?** The hub over Wi-Fi directly, or Home Assistant? Direct works without Home Assistant, but the hub's memory is already tight (doc 07).
3. **Does water by hand wait for the allowed hours?** The design lets it start at once, but keeps frost lock and litre limit, as proposed in G1.
4. **Away access** needs Home Assistant to be reachable from outside, through its paid cloud or the owner's own setup. The app must say so during setup.

## Screens and requirements

| Group | Renders | Covers |
|---|---|---|
| Every day | 01 to 06 | APP-1, APP-4, APP-5, G1, G2 |
| Something else | 07 to 11 | APP-5, APP-6, APP-7 |
| Soil and data | 12 to 16 | APP-2, APP-3, G16 |
| Setup and people | 17 to 20 | APP-1, G7, G20 |
| Outside the app | 21 to 24 | APP-5 |

**Not drawn yet:** pairing a node, "empty now" from APP-7 as its own button (today it is the Winter mode), replacing a node (G14), dry and wet point (G13), firmware update (G8), zones that wait longer than one night (C4), empty and loading states.

## Colours

| Role | Light | Dark | Use |
|---|---|---|---|
| Background | `#F3F8F5` | `#0A1B1D` | Page |
| Card | `#FFFFFF` | `#15312F` | Lists, tiles |
| Text | `#10292B` | `#EFF7F4` | Main text |
| Text, quiet | `#4C6361` | `#A9C3BD` | Second lines, labels |
| Separator | `#DCE7E2` | `#294745` | Between rows |
| Action | `#2C7A4B` | `#8CCB69` | Buttons, selected tab, checks |
| On action | `#FFFFFF` | `#0A1B1D` | Text on a button |
| Fill | `#E6F0EB` | `#1F3F3C` | Quiet buttons |
| Water | `#2E9BC0` | `#4DB5D8` | Wetness, litres |
| Track | `#DDEBE6` | `#2A4A48` | Empty part of drops and bars |
| Small job | `#7A4300` | `#FFC582` | Warning signs, always with a word |
| Stop and urgent | `#B3261E` | `#FF8A7E` | Nothing else |

## Type

| Use | Font | Size |
|---|---|---|
| Headlines | Gabarito Bold | 28 to 38 pt |
| Headlines in Serbian Cyrillic | SF Pro Rounded Bold | Same |
| Rows and body | SF Pro | 17 pt |
| Second lines | SF Pro | 15 pt |
| Zone state, axis | SF Pro | 12 to 13 pt |
| Tab labels | SF Pro Semibold | 11 pt |

Gabarito has no Cyrillic letters. The renders use Inter in place of SF Pro and Nunito in place of SF Pro Rounded, because Apple's fonts are not free to embed. The app uses the iPhone's own fonts with Dynamic Type.

## Parts drawn by us

Everything else is a standard SwiftUI part.

| Part | Reads as |
|---|---|
| Zone drop | Filled to the soil wetness. The line across it is the limit below which the zone gets water |
| Night line | Allowed hours in green, planned watering in white |
| Soil scale | Green part is right for this plant, the dot is the measured value |
| Filling drop | Litres done of the running order |

Size of a screen: 390 by 844 pt. Side margin 16, gap between cards 14 to 16, card corners 22 to 24. `02-health-report` is drawn at full scroll length.

## Rules from Apple

From the Human Interface Guidelines, read on 20 December 2026: [tab bars](https://developer.apple.com/design/human-interface-guidelines/tab-bars), [accessibility](https://developer.apple.com/design/human-interface-guidelines/accessibility).

- Tabs navigate, they never act. One-word labels, none hidden or disabled.
- Controls 44 by 44 pt. Text 17 pt by default, at least 11 pt, enlargeable to 200 %.
- Contrast at least 4.5:1 for text up to 17 pt, in both themes. Never colour alone.
- Running water sits in the accessory above the tab bar, on every tab.

## Words

Name the bed, then say what happens next: "Tomatoes are dry. Watering at 04:10." No error codes, and no jokes about a leak.
