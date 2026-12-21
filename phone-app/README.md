# Dewly phone app

> **Status:** first design, 20 December 2026. No app code yet. All pictures are renders, and all values in them are examples.
>
> **Use this folder as the reference for later design and for building the app.** Rules, colours, decisions and open questions: [design.md](design.md). Agent: [`nrf-app`](../.claude/agents/nrf-app.md).

The app belongs to the [smart irrigation hub](../docs/07-smart-irrigation-hub-architecture.md). iPhone comes first, Android follows with the same flows. It shows whether the garden and the system are healthy, waters a zone by hand, guides soil measurements, and exports the hub's data. **The hub decides when to water.** The app shows, asks and adjusts.

![All 25 screens](overview.jpg)

## Structure

```mermaid
---
title: "stm [state machine] DewlyApp [Screen navigation]"
---
stateDiagram-v2
    state "Garden" as GA
    state "Soil" as SO
    state "History" as HI
    state "Settings" as SE
    state "Health report" as HE
    state "One zone" as ZO
    state "Water by hand" as WN
    state "New planting" as NP
    state "Garden mode" as MO
    state "Holiday" as HO
    state "Winter" as WI
    state "Connection" as CO
    state "Measure soil" as ME
    state "Soil result" as RE
    state "Export" as EX
    state "Family" as FA
    state "Urgent fault" as UR

    [*] --> GA : app opened
    [*] --> UR : urgent alert tapped
    GA --> SO : tab Soil
    GA --> HI : tab History
    GA --> SE : tab Settings
    GA --> HE : open health report
    GA --> ZO : open zone
    ZO --> WN : water by hand
    ZO --> NP : new planting
    GA --> MO : change mode
    MO --> HO : [holiday chosen]
    MO --> WI : [winter chosen]
    GA --> CO : open connection
    SO --> ME : measure soil
    ME --> RE : measurement done
    HI --> EX : export
    SE --> FA : open family
```

The tab bar (Garden, Soil, History, Settings) switches tabs from every screen, and Back returns to the previous screen; the diagram shows those transitions only from Garden. Water by hand shows a warning first when the zone got water in the last 2 h ([05b](renders/05b-water-by-hand-recent.png)).

## Link to the hub

| Where you are | Way to the hub | Works |
|---|---|---|
| At home | Wi-Fi, straight to the hub | Everything |
| Near the hub | Bluetooth, one phone at a time: setup, and when Wi-Fi is down | Everything; export is slower |
| Away | Internet, through your own Home Assistant | Everything except setup |

There is no Dewly account. Home Assistant also shows a short overview of the garden, and its own app sends the urgent alerts. Without Home Assistant the Dewly app sends them itself: at home straight from the hub, away through a small opt-in relay that stores nothing.

## Screens

### Every day

<table><tr>
<td width="33%" valign="top"><a href="renders/01-garden.png"><img src="renders/01-garden.png" alt="Garden" width="240"></a><br><b>Garden</b><br>The home page: health of garden and system, all zones, tonight's plan</td>
<td width="33%" valign="top"><a href="renders/02-health-report.png"><img src="renders/02-health-report.png" alt="Health report" width="240"></a><br><b>Health report</b><br>Small jobs first, then every check. Opens from the two health tiles</td>
<td width="33%" valign="top"><a href="renders/03-garden-watering-dark.png"><img src="renders/03-garden-watering-dark.png" alt="Garden while water runs" width="240"></a><br><b>Garden while water runs</b><br>Dark theme. Stop sits above the tabs</td>
</tr></table>

<table><tr>
<td width="33%" valign="top"><a href="renders/04-zone.png"><img src="renders/04-zone.png" alt="One zone" width="240"></a><br><b>One zone</b><br>Wetness over a week, limits, soil check, node</td>
<td width="33%" valign="top"><a href="renders/05-water-by-hand.png"><img src="renders/05-water-by-hand.png" alt="Water by hand" width="240"></a><br><b>Water by hand</b><br>Litres, with the time shown</td>
<td width="33%" valign="top"><a href="renders/05b-water-by-hand-recent.png"><img src="renders/05b-water-by-hand-recent.png" alt="Water by hand, recent water" width="240"></a><br><b>Water by hand, recent water</b><br>The zone got water in the last 2 h: a warning, then you choose</td>
</tr></table>

<table><tr>
<td width="33%" valign="top"><a href="renders/06-garden-mode.png"><img src="renders/06-garden-mode.png" alt="Garden mode" width="240"></a><br><b>Garden mode</b><br>Automatic, Pause, Holiday, Winter</td>
</tr></table>


### When the garden needs something else

<table><tr>
<td width="33%" valign="top"><a href="renders/07-urgent-fault-dark.png"><img src="renders/07-urgent-fault-dark.png" alt="Urgent fault" width="240"></a><br><b>Urgent fault</b><br>What to do now, step by step</td>
<td width="33%" valign="top"><a href="renders/08-winter-dark.png"><img src="renders/08-winter-dark.png" alt="Winter" width="240"></a><br><b>Winter</b><br>Outdoor water locked, greenhouse runs</td>
<td width="33%" valign="top"><a href="renders/09-new-planting.png"><img src="renders/09-new-planting.png" alt="New planting" width="240"></a><br><b>New planting</b><br>Small extra doses for one zone</td>
</tr></table>

<table><tr>
<td width="33%" valign="top"><a href="renders/10-holiday.png"><img src="renders/10-holiday.png" alt="Holiday" width="240"></a><br><b>Holiday</b><br>Watering goes on, family gets a daily report</td>
<td width="33%" valign="top"><a href="renders/11-connection-wifi-down.png"><img src="renders/11-connection-wifi-down.png" alt="Connection" width="240"></a><br><b>Connection</b><br>Wi-Fi is down, Bluetooth took over</td>
</tr></table>


### Soil and data

<table><tr>
<td width="33%" valign="top"><a href="renders/12-soil.png"><img src="renders/12-soil.png" alt="Soil" width="240"></a><br><b>Soil</b><br>Last measurement of every bed</td>
<td width="33%" valign="top"><a href="renders/13-soil-measure.png"><img src="renders/13-soil-measure.png" alt="Measure soil" width="240"></a><br><b>Measure soil</b><br>Step 2 of 3: place the probe</td>
<td width="33%" valign="top"><a href="renders/14-soil-result.png"><img src="renders/14-soil-result.png" alt="Soil result" width="240"></a><br><b>Soil result</b><br>Four values in plain words</td>
</tr></table>

<table><tr>
<td width="33%" valign="top"><a href="renders/15-history.png"><img src="renders/15-history.png" alt="History" width="240"></a><br><b>History</b><br>Litres per day and per zone</td>
<td width="33%" valign="top"><a href="renders/16-export.png"><img src="renders/16-export.png" alt="Export" width="240"></a><br><b>Export</b><br>PDF report or CSV table</td>
</tr></table>


### Setup and people

<table><tr>
<td width="33%" valign="top"><a href="renders/17-add-hub.png"><img src="renders/17-add-hub.png" alt="Add the hub" width="240"></a><br><b>Add the hub</b><br>First start, over Bluetooth</td>
<td width="33%" valign="top"><a href="renders/18-settings.png"><img src="renders/18-settings.png" alt="Settings" width="240"></a><br><b>Settings</b><br>Limits, Home Assistant, language</td>
<td width="33%" valign="top"><a href="renders/19-family.png"><img src="renders/19-family.png" alt="Family" width="240"></a><br><b>Family</b><br>Who may do what</td>
</tr></table>

<table><tr>
<td width="33%" valign="top"><a href="renders/20-zone-family-member.png"><img src="renders/20-zone-family-member.png" alt="Zone as a family member" width="240"></a><br><b>Zone as a family member</b><br>Limits are locked</td>
</tr></table>


### Outside the app, language and text size

<table><tr>
<td width="33%" valign="top"><a href="renders/21-widgets.png"><img src="renders/21-widgets.png" alt="Home Screen widgets" width="240"></a><br><b>Home Screen widgets</b><br>Medium, small, and winter</td>
<td width="33%" valign="top"><a href="renders/22-urgent-alerts.png"><img src="renders/22-urgent-alerts.png" alt="Urgent alerts" width="240"></a><br><b>Urgent alerts</b><br>The three that may interrupt, sent by the Home Assistant app</td>
<td width="33%" valign="top"><a href="renders/23-garden-serbian-cyrillic.png"><img src="renders/23-garden-serbian-cyrillic.png" alt="Serbian Cyrillic" width="240"></a><br><b>Serbian Cyrillic</b><br>The home page in Serbian</td>
</tr></table>

<table><tr>
<td width="33%" valign="top"><a href="renders/24-garden-large-text.png"><img src="renders/24-garden-large-text.png" alt="Very large text" width="240"></a><br><b>Very large text</b><br>The home page at about 200 %</td>
</tr></table>

