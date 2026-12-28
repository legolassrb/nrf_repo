# Product rules

The app must not break these. Sources: [docs/06](../../docs/06-smart-irrigation-hub-requirements.md), [docs/07](../../docs/07-smart-irrigation-hub-architecture.md), and the owner's decisions in [design.md](../design/design.md). Rules marked *proposed* are not confirmed by the owner yet.

## The hub decides

- The app sends wishes and shows what the hub answered, never a guess.
- Every order has litres and a time limit. Frost lock and litre limits hold for orders by hand too.
- Watering goes on when the phone leaves or the app closes.
- **Stop** closes every valve with one tap, from every tab, and asks nothing. *Proposed.*
- The app cannot see whether a pipe is empty. Say "locked" and "emptied" only as docs/07 allows.
- When the hub is out of reach, show how old each value is.

## Water by hand

- It may start outside the allowed hours.
- If the zone got any water in the last 2 h, automatic or by hand, warn first and let the user choose.
- Afterwards the zone waits 24 h, in place of 60 min, before automatic watering judges it again.

## Links

- At home the app talks straight to the hub over Wi-Fi. Near the hub, Bluetooth works for setup and when Wi-Fi is down. Only one phone at a time over Bluetooth; say so when the place is taken.
- Away from home the app goes through the owner's Home Assistant.
- Home Assistant also shows a short overview: health of garden and system, wetness per zone, next watering, garden mode, running water. *Proposed.*

## Alerts

- Only three alerts interrupt: leak, failed frost emptying, main valve lost. The rest waits in the app and the widget.
- With Home Assistant, they come through its app.
- Without it, the Dewly app sends them: at home straight from the hub, away through an opt-in relay that passes only the alert and stores nothing.

## People and data

- Two roles. Owner: everything. Family: see everything, stop all water, water one zone within the limits.
- No Dewly account. No Dewly server except the opt-in alert relay.
- History stays on the hub; the app exports it as PDF report or CSV table through the share sheet.
