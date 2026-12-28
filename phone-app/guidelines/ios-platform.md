# iOS platform rules

From Apple's Human Interface Guidelines, read on 20 December 2026: [tab bars](https://developer.apple.com/design/human-interface-guidelines/tab-bars), [accessibility](https://developer.apple.com/design/human-interface-guidelines/accessibility). Read the current page before relying on a rule; add `.md` to the address for plain text.

## Navigation

- Four tabs, one word each: Garden, Soil, History, Settings. Tabs navigate, they never act. None hidden or disabled.
- Running water sits in the accessory above the tab bar, on every tab, with **Stop**.
- Sheets for short tasks (water by hand, garden mode, export); a pushed screen for places (one zone, health report).
- Standard SwiftUI parts first. Draw only the parts listed in [look.md](look.md).

## Sizes and accessibility

- Controls at least 44 by 44 pt.
- Text 17 pt by default, never under 11 pt. Dynamic Type up to at least 200 % ([render 24](../design/renders/24-garden-large-text.png)).
- Contrast at least 4.5:1 for text up to 17 pt, 3:1 above, in light and dark.
- Never colour alone: pair it with a word, a number or a shape.
- Every control has a VoiceOver label; drops and bars say their value ("Soil wetness 28 percent, waters below 30").
- Respect Reduce Motion, Increase Contrast and Bold Text.

## Themes

- Light and dark follow the iPhone. No theme of our own.

## Notifications and outside the app

- Notifications only for the three urgent alerts ([product-rules.md](product-rules.md)).
- At home without Home Assistant: Apple's [Local Push Connectivity](https://developer.apple.com/documentation/networkextension/local-push-connectivity). It needs a special entitlement from Apple, and runs only on the home Wi-Fi named in the app.
- Home Screen widget in small and medium. No Live Activity and no Siri in the first version.
