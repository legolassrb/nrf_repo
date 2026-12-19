# 10 – Smart irrigation hub: market analysis

> **Status:** desk research, 19 December 2026. Prices come from shop pages and guides; no product was bought or tested.
>
> **Related docs:** [06 – Requirements](06-smart-irrigation-hub-requirements.md) · [09 – Review and gaps](09-smart-irrigation-hub-requirements-review.md)

## Result

**Ecowitt already sells most of this idea.** It has battery valves with flow meters, soil sensors, up to 16 valves per gateway and a local Home Assistant integration, for about €296 for 4 zones before shipping and tax. Price, zone count and local control are therefore not reasons to buy our product.

What we did not find in any product: outdoor pipes that empty themselves when the temperature falls, with the parts left outside and a greenhouse that keeps running, rules for two water sources with litre limits for the whole garden, a leak check between main valve and zone, and a valve that opens only when it can also close. "Not found" means not mentioned in the sources; check it hands-on before claiming it.

## Products and prices

US dollars converted at 1.161 dollars per euro. US prices are without tax, EU prices as shown by the shop.

| Maker | Product | Price | In euro | Zones | Flow | Soil wetness | Local control | Power | Source |
|---|---|---|---|---|---|---|---|---|---|
| Ecowitt | WFC01 tap valve with flow meter | $59.99 | €52 | 1 | Yes | Separate sensor | Yes, over its gateway | 2 AA | [Ecowitt WFC01](https://shop.ecowitt.com/products/wittflow-wfc01) |
| Ecowitt | WFC02 1-inch ball valve with flow meter | $129.99 | €112 | 1 | Yes | Separate sensor | Yes, over its gateway | 8 AA | [Ecowitt WFC02](https://shop.ecowitt.com/products/wfc02) |
| Ecowitt | WH51 soil moisture sensor | $17.99 | €15 | 1 | No | Yes | Yes, over its gateway | 1 AA | [Ecowitt sensor guide](https://openagriculturetechnology.com/hardware/sensors/ecowitt/) |
| Ecowitt | WH52 moisture, temperature and EC sensor | $27.99 | €24 | 1 | No | Yes | Yes, over its gateway | 1 AA | [Ecowitt sensor guide](https://openagriculturetechnology.com/hardware/sensors/ecowitt/) |
| Ecowitt | GW1200 gateway | $31.99 | €28 | 16 valves | – | – | Yes | Not checked | [Gateway price](https://greenergardensmn.com/collections/ecowitt-1) |
| Gardena | smart Water Control, tap valve | €168.95 | €169 | 1 | Not listed | Separate sensor | Mostly cloud | Not checked | [Gardena prices](https://www.all4plants.com/en/gardena-smart-system/gardena-smart-water-control-irrigation-computer/c616_p6596) |
| Gardena | smart Irrigation Control for 24 V valves | €219.95 | €220 | 6 | Not listed | Separate sensor | Mostly cloud | Not checked | [Gardena prices](https://www.all4plants.com/en/gardena-smart-system/gardena-smart-water-control-irrigation-computer/c616_p6596) |
| Gardena | smart Sensor, moisture and temperature | €72.95 | €73 | 1 | No | Yes | Mostly cloud | Not checked | [Gardena prices](https://www.all4plants.com/en/gardena-smart-system/gardena-smart-water-control-irrigation-computer/c616_p6596) |
| Gardena | smart Gateway | €148.95 | €149 | – | – | – | Mostly cloud | Not checked | [Gardena gateway price](https://www.eugardencenter.com/en/gardena-smart-irrigation-control-sensor-set.html) |
| LinkTap | G2S tap timer with gateway | €165.00 | €165 | 1 | Yes | No | Yes, HTTP and MQTT | 4 AA | [LinkTap EU prices](https://www.hagglezon.com/en/s/LinkTap) |
| LinkTap | Q1 four-zone timer with gateway | €329.00 | €329 | 4 | Yes | No | Yes, HTTP and MQTT | Two 9 V blocks | [LinkTap EU prices](https://www.hagglezon.com/en/s/LinkTap) |
| LinkTap | Q1 without gateway (about) | $225.00 | €194 | 4 | Yes | No | Yes, HTTP and MQTT | Two 9 V blocks | [LinkTap overview](https://www.irrigation-guide.com/overview-of-the-functionality-of-the-linktap-app.html) |
| Sonoff | Hydro ONE Zigbee valve with flow meter | $36.90 | €32 | 1 | Yes, 2 to 45 L/min | Separate sensor | Yes, Zigbee | Not checked | [Sonoff Hydro ONE](https://sonoff.tech/en-us/products/sonoff-hydro-series-hydro-one-zigbee-smart-water-valve-swv-zfu-swv-zfe) |
| Third Reality | Soil moisture sensor Gen2, Zigbee, list price | $19.99 | €17 | 1 | No | Yes | Yes, Zigbee | 1 AA | [Third Reality sensor](https://raspberry.tips/en/smart-home/zigbee-soil-moisture-sensor-home-assistant) |
| Eve | Aqua tap valve, Thread | €115.94 | €116 | 1 | Estimate only | No | Yes, Apple Home | 2 AA | [Eve Aqua price](https://www.homekit-products.eu/en/products/2563) |
| RainPoint | Tap timer with Wi-Fi hub | $79.99 | €69 | 1, up to 4 per hub | Not listed | Separate sensor | Not checked | Not checked | [RainPoint timer](https://www.rainpoint.com/products/smart-garden-hose-faucet-timer) |
| RainPoint | Outdoor soil sensor | $42.99 | €37 | 1 | No | Yes | Not checked | Not checked | [RainPoint sensor](https://www.rainpoint.com/products/tcs005frf-wireless-outdoor-soil-sensor) |
| Rachio | Smart Hose Timer, 1 valve and hub (about) | $100.00 | €86 | 1 | Yes | No | Not checked | Not checked | [Rachio review](https://www.wxstgt.com/blog/the-4-best-smart-hose-timers-of-2024-reviews-by-wirecutter/) |
| Orbit | B-hyve XD, four ports | $69.99 | €60 | 4 | No | No | Not checked | 4 AA | [Orbit](https://www.greenwashingindex.com/best-hose-timer/) |

The WFC01 manuals disagree about watering by soil wetness: the [2023 manual](https://osswww.ecowitt.net/uploads/20230822/FG-WFC01A-ECO1%20user%20manual.pdf) says it needs the Ecowitt cloud, a [later one](https://manuals.plus/m/c48d040f547fa272a8d2def90200fb4334d7645fb567f941133961c4dd4fdf97) says it runs on the gateway without internet. Test this.

## Cost by garden size

Hardware only, without pipes, shipping or import tax. Our own cost is not known yet.

| Solution | 4 zones | 8 zones | 16 zones | Includes | Remark |
|---|---|---|---|---|---|
| Zigbee parts | €196 | €392 | €784 | Valve, litres, wetness | Needs a Home Assistant computer and a Zigbee stick |
| LinkTap Q1 | €329 | €523 | €910 | Valve, litres | No soil sensor. Prices for further units from a US guide |
| Ecowitt | €296 | €565 | €1,102 | Valve, litres, wetness | Import, shipping and tax not included |
| Gardena, 24 V valves | €661 | €1,172 | €1,976 | Control, wetness | 24 V valves and cables extra |
| Gardena, tap valves | €1,117 | €2,084 | €4,019 | Valve, wetness | One gateway assumed for all |

## Gaps we could use

| Gap | Downside of today's products | What we would offer | Requirement | Strength | Still to prove | Sources |
|---|---|---|---|---|---|---|
| **Stays outside in winter** | Ecowitt valves are rated above 0 or 1 °C. Eve has no frost protection. One guide tells Gardena owners to bring valves in before frost. | The system empties the outdoor pipes by itself when the temperature falls toward 0 °C. Nodes stay in place and the greenhouse keeps running. | F2, F3, F4, F6 | Strong | One winter outside. Gardena sells a spring drain valve for its pipes, so emptying alone is not new; doing it by temperature, with the nodes left outside, is what we must prove. | [Ecowitt WFC02](https://shop.ecowitt.com/products/wfc02), [Eve Aqua review](https://linkdhome.com/articles/eve-aqua-review), [raspi-config.de](https://www.raspi-config.de/gardena-home-assistant/), [Gardena drain valve](https://www.gardena.com/au/products/watering/pipeline/drain-valve/901015901.html) |
| **One garden, many sources and limits** | In the sources we found no product that combines mains, well, a greenhouse branch and litre limits for the whole garden. | One hub runs 1 to 16 zones one by one, with a main valve per source and limits for the day. | W2, W5, A4, F3 | Strong | Check the Ecowitt and Gardena apps hands-on. | [WFC02 manual](https://www.manualslib.com/manual/3971769/Ecowitt-Wfc02.html), [Gardena prices](https://www.all4plants.com/en/gardena-smart-system/gardena-smart-water-control-irrigation-computer/c616_p6596) |
| **Leak check between main and zone** | Rivals report flow per valve. We found none that compares a main meter with the zones. | The hub compares both meters and closes both valves when they disagree. | F5, A4 | Strong | Find a small leak on the bench. Check rivals hands-on. | [Local control guide](https://localsmarthomeguide.com/articles/best-smart-irrigation-controllers-with-rain-skip/), [Ecowitt WFC01](https://shop.ecowitt.com/products/wittflow-wfc01) |
| **Valve that always closes** | One reviewer calls a valve that opens but does not close the bigger problem. We found no maker that explains what happens when cells fail mid-watering. | The valve opens only when the stored energy can also close it. | F5, D1 | Strong | Pull the cells 100 times during watering. Do the same with rivals. | [Valve review](https://smarthome.yoavmor.com/home-assistant/sonoff-zigbee-smart-water-valve-review-finally-an-irrigation-valve-that-just-works/) |
| **Small drip lines** | Sonoff treats less than 5 L/min as no water, and measures from 2 L/min. | Meter from 1 L/min, so pots and drip lines count too. | W3 | Medium | Choose a flow sensor that really reads 1 L/min. | [Sonoff Hydro ONE](https://sonoff.tech/en-us/products/sonoff-hydro-series-hydro-one-zigbee-smart-water-valve-swv-zfu-swv-zfe) |
| **Detailed soil check, guided** | Fixed sensors show moisture. The Ecowitt WH52 adds EC for about €24. No pH in any product we checked. | One movable probe with moisture, temperature, EC and pH, and an app that explains the result. | D5 | Medium | Test pH and EC against laboratory values. If they are poor, drop pH. | [Ecowitt sensor guide](https://openagriculturetechnology.com/hardware/sensors/ecowitt/) |
| **Fewer battery changes** | Ecowitt states over 6 months on 2 AA at one switch a day, and 8 AA for the large valve. LinkTap needs 4 AA or two 9 V blocks. Some Sonoff buyers report short life. | 2 AA in every device, changed once a year. | D1 | Medium | Measure it. Our year is only a calculation so far. | [Ecowitt shop](https://www.ecowitt.com/shop/goodsPage/0/136), [Ecowitt WFC02](https://shop.ecowitt.com/products/wfc02), [LinkTap batteries](https://www.meyer-shop.com/440404-linktap-g2s-incl-gateway-and-water-meter-with-1-built-in-valve), [Sonoff Hydro ONE](https://sonoff.tech/en-us/products/sonoff-hydro-series-hydro-one-zigbee-smart-water-valve-swv-zfu-swv-zfe) |
| **Valve, litres and wetness in one box** | Everyone who offers all three sells the soil sensor separately and pairs it in the app. | One node per zone, paired once. | W3, A1 | Medium | Ask users whether one box matters. A cable to the stake is a drawback. | [Ecowitt WFC01](https://shop.ecowitt.com/products/wittflow-wfc01), [Gardena prices](https://www.all4plants.com/en/gardena-smart-system/gardena-smart-water-control-irrigation-computer/c616_p6596), [RainPoint timer](https://www.rainpoint.com/products/smart-garden-hose-faucet-timer) |
| **Soil decides, not only weather** | LinkTap cannot connect a soil sensor. The sources show none for Eve, Rachio or Orbit timers. | Soil wetness starts the water; the forecast only postpones it. | A1, A5 | Medium | Ecowitt, Gardena and RainPoint already do this. | [LinkTap overview](https://www.irrigation-guide.com/overview-of-the-functionality-of-the-linktap-app.html), [Eve Aqua review](https://linkdhome.com/articles/eve-aqua-review) |
| **Works without the cloud** | Gardena depends on its cloud; one writer counted two outages since mid-June 2026. | All rules run in the hub. Home Assistant over MQTT. | D3 | Weak | Already offered by LinkTap, Ecowitt, Sonoff and Eve. Needed, but no reason to buy. | [technikheim.de](https://technikheim.de/artikel/home-assistant-gardena-smart-system/), [raspi-config.de](https://www.raspi-config.de/gardena-home-assistant/), [Local control guide](https://localsmarthomeguide.com/articles/best-smart-irrigation-controllers-with-rain-skip/), [Home Assistant forum](https://community.home-assistant.io/t/ecowitt-wittflow-wfc01-support/670281) |
| **More zones per hub** | RainPoint: 4 timers per hub. Gardena: 6 valves per control. | 1 to 16 zones on one hub. | W1, D4 | Weak | Ecowitt already manages 16 valves per gateway. | [RainPoint timer](https://www.rainpoint.com/products/smart-garden-hose-faucet-timer), [Gardena prices](https://www.all4plants.com/en/gardena-smart-system/gardena-smart-water-control-irrigation-computer/c616_p6596), [WFC02 manual](https://www.manualslib.com/manual/3971769/Ecowitt-Wfc02.html) |
| **Low price** | Zigbee valve and sensor: about €49 per zone. Ecowitt: about €67 per zone. | None. Two boards and custom boxes in small numbers will cost more. | None yet | Rivals lead | Set a cost target before any product plan. | [Sonoff Hydro ONE](https://sonoff.tech/en-us/products/sonoff-hydro-series-hydro-one-zigbee-smart-water-valve-swv-zfu-swv-zfe), [Third Reality sensor](https://raspberry.tips/en/smart-home/zigbee-soil-moisture-sensor-home-assistant), [Ecowitt WFC01](https://shop.ecowitt.com/products/wittflow-wfc01), [Ecowitt sensor guide](https://openagriculturetechnology.com/hardware/sensors/ecowitt/) |

## Pros and cons

| Product | Price | Pros | Cons |
|---|---|---|---|
| **Our product** | Design only, cost not known | Empties itself before frost, greenhouse keeps running<br>One hub for beds, lawn, greenhouse, mains and well<br>Leak check; a valve opens only if it can also close | Nothing built yet, every point is still to be proven<br>Will probably cost more than Ecowitt in small numbers<br>Needs drain valves, and a cellar for the main valve |
| **Ecowitt** | About €67 a zone | Valve, litres and soil sensor, on sale now<br>16 valves per gateway, local Home Assistant control | Valves rated only above 0 to 1 °C<br>Soil sensor is a separate device; large valve takes 8 AA |
| **Gardena** | About €242 a zone | Known brand with soil sensor, pumps and pipes<br>Sells a spring drain valve for the pipes | Highest price here, and mostly depends on its cloud<br>No litres listed; valves should come in before frost |
| **LinkTap** | From €82 a zone | Measures litres, reports faults<br>Local control over HTTP and MQTT | No soil sensor can be connected<br>Four zones per unit at most |
| **Sonoff and Third Reality** | About €49 a zone | Cheapest valve, litres and soil sensor<br>Local Zigbee, no cloud | Reads less than 5 L/min as no water<br>Needs a Home Assistant computer and your own rules |

## Possibilities

| Route | What it is | For | Against | Advice |
|---|---|---|---|---|
| 1. Own garden | Build it for yourself, as planned | Learning and full control. No approvals for sale needed | Costs more than buying Ecowitt | Start here |
| 2. Open kit for Home Assistant users | Boards, firmware and printed or standard boxes | Reaches people who value local control and can install it | Small group; approvals still apply to sold hardware | Best next step |
| 3. Greenhouse and well owners | Same product, sold on frost, two sources and leak checks | The least covered need we found | Size of the group is unknown | Interview 10 owners first |
| 4. Hub only | Our hub rules with Zigbee or Ecowitt valves | Least hardware; uses cheap valves | Loses the safe-closing valve, and needs other radios | Keep as fallback |
| 5. Mass-market brand | Compete with Gardena in shops | Largest group | Approvals, support, stock, price pressure | Not now |

## Market size

Published figures differ a lot, so use them only for the order of magnitude. Smart irrigation controllers worldwide in 2026: [$652 million](https://www.researchandmarkets.com/report/smart-irrigation-controllers) or [$750 million](https://www.thebusinessresearchcompany.com/report/smart-irrigation-controllers-global-market-report), growing 11 to 13 % a year. Smart irrigation in Europe in 2026, not only controllers: [$645 million](https://www.marketdataforecast.com/market-reports/europe-smart-irrigation-market). None of them isolates home gardens with a hub and battery valves.

## Suggested position

> For gardens with a greenhouse or a well, watered from one hub that empties its pipes before frost, finds leaks, and never opens a valve it cannot close.

**Before building more:** buy one Ecowitt valve, soil sensor and gateway, and use them as the benchmark on the same bed. If they do everything the garden needs, the reason to continue is learning or the four strong gaps, not cost.
