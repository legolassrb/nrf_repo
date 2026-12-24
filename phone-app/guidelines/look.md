# Look

Colours from the Dewly brand, checked for contrast in both themes. Pictures of every screen: [design/](../design/README.md).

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

- Leaf green for actions, water blue for water, red only for Stop and urgent faults.
- Small jobs use the dark amber, always with a word.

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
