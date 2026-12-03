# TankeBilliger Card

English | [Deutsch](card.de.md)

A Lovelace card for the [TankeBilliger](../README.md) integration. It shows
the cheapest price per fuel type like a station price pylon, compares it with
the average of the area and can list your favourite stations.

![Price pylon style](../images/card-pylon-en.png)

## Contents

- [Installation](#installation)
- [Adding the card](#adding-the-card)
- [Configuration](#configuration)
- [Examples](#examples)
- [Prices on the Home Assistant map](#prices-on-the-home-assistant-map)
- [How it works](#how-it-works)
- [Troubleshooting](#troubleshooting)

## Installation

Nothing to install separately. The integration serves the card file itself and
loads it on every dashboard:

- File: `custom_components/tankebilliger/frontend/tankebilliger-card.js`
- URL: `/tankebilliger/tankebilliger-card.js`

After installing or updating the integration, restart Home Assistant and
reload the browser page (`Ctrl+F5`). In the companion app use **Settings**,
**Companion app**, **Troubleshooting**, **Reset frontend cache**.

If the card is not offered anyway, add the file manually: **Settings**,
**Dashboards**, three dots, **Resources**, **Add resource**, URL
`/tankebilliger/tankebilliger-card.js`, type **JavaScript module**.

## Adding the card

1. Open a dashboard and click **Edit dashboard**, then **Add card**.
2. Search for **TankeBilliger**.
3. Use the visual editor or switch to the code editor and paste a
   configuration from the [examples](#examples).

<!-- screenshot: images/card-editor.png (visual editor) -->

## Configuration

| Option | Type | Default | Description |
| --- | --- | --- | --- |
| `type` | string | required | `custom:tankebilliger-card` |
| `entities` | list | | "Cheapest ..." sensors of the integration, one per fuel type |
| `stations` | list | | Price sensors of tracked stations (see below) |
| `title` | string | "Fuel prices" | Card title |
| `style` | string | `pylon` | `pylon` (dark price pylon) or `plain` (follows your theme) |
| `show_average` | boolean | `true` | Show average and the difference in cent |
| `show_address` | boolean | `true` | Show the address of the station |
| `show_map_link` | boolean | `true` | Station name opens a map dialog with the station markers |
| `show_navigation` | boolean | `false` | Small navigation icon next to the station name, opens directions in a maps app |
| `show_hours` | boolean | `true` | Show "Closes at 20:30", "Opens at 06:00" or "24/7" (TankPuls only) |
| `show_trend` | boolean | `true` | Show a red arrow up or a green arrow down when the price changed (needs the recorder) |
| `trend_hours` | number | `24` | How far back the trend looks for the last price change, in hours |
| `navigation_provider` | string | `auto` | `auto` (Apple Maps on iPhone and iPad, Google Maps elsewhere), `google` or `apple` |
| `map_label` | string | `state` | Only used without map markers: label of sensor markers, `state` (price) or `icon` |

At least one of `entities` or `stations` is required.

### entities

Add the sensors called **Cheapest Super E10**, **Cheapest Diesel** and so on
(German: **Günstigster ...**). Each sensor already carries the average,
station name, address and distance as attributes, so no further entities are
needed. The order of the list is the order on the card.

For each entry the card shows:

- the fuel type as coloured tag (E5 red, E10 green, Diesel yellow),
- the price with the last digit as superscript, as on a station sign,
- brand, station name, address and distance,
- how many cent it is cheaper than the average of the area,
- the average price, the number of stations and the time since when the price
  is valid.

### stations

Add the price sensors of the stations you track (created in the integration
options under **Tracked stations**). Sensors of the same station are grouped
into one tile, so you can add all fuel types of all stations in one list. Each
tile shows the opening status. For each fuel type the lowest price among your
stations is highlighted with a green border.

## Examples

### Two fuel types (two cars)

```yaml
type: custom:tankebilliger-card
title: Fuel prices
entities:
  - sensor.home_cheapest_super_e10
  - sensor.home_cheapest_diesel
```

### Plain style following the theme

```yaml
type: custom:tankebilliger-card
style: plain
entities:
  - sensor.home_cheapest_super_e5
  - sensor.home_cheapest_super_e10
  - sensor.home_cheapest_diesel
show_address: false
```

![Plain style](../images/card-plain-en.png)

### Favourite stations

```yaml
type: custom:tankebilliger-card
title: Favourite stations
stations:
  - sensor.aral_riehler_strasse_super_e10
  - sensor.aral_riehler_strasse_diesel
  - sensor.total_holzmarkt_super_e10
  - sensor.total_holzmarkt_diesel
```

![Favourite stations](../images/card-stations-en.png)

### Cheapest prices and favourite stations in one card

```yaml
type: custom:tankebilliger-card
title: Fuel prices
entities:
  - sensor.home_cheapest_super_e10
stations:
  - sensor.aral_riehler_strasse_super_e10
  - sensor.total_holzmarkt_super_e10
```

<!-- screenshot: images/dashboard.png (your real dashboard) -->

## Prices on the Home Assistant map

The integration creates a `geo_location` entity with a price badge per fuel
type for the cheapest stations and for tracked stations (see the option
**Stations on the map**). Show them with the built-in **Map** card:

```yaml
type: map
auto_fit: true
geo_location_sources:
  - tankebilliger
entities:
  - zone.home
```

A map card with `geo_location_sources` shows the badges of all fuel types at
once. To show one fuel type only, disable the marker entities of the other
fuel types under **Settings**, **Devices & services**, **Entities** (search
for `geo_location`), or list the markers you want under `entities`. The map
dialog of the dashboard card has buttons to switch the fuel type and offers
only the fuel types that are still enabled.

You can also show the price sensors of your favourite stations. No extra
setup is needed: they carry `latitude` and `longitude` attributes, and the
map card can show the state of an entity as marker label
(`label_mode: state`).

```yaml
type: map
title: Super E10 prices
auto_fit: true
default_zoom: 13
entities:
  - entity: sensor.aral_riehler_strasse_super_e10
    label_mode: state
    focus: true
  - entity: sensor.total_holzmarkt_super_e10
    label_mode: state
  - zone.home
```

Tips:

- Use one map card per fuel type. Two sensors of the same station share the
  same position and would be grouped into one bubble.
- The **Cheapest ...** sensor has no map position on purpose. Its station
  changes, and a map that draws movement paths would connect the stations with
  lines. Use the markers (`geo_location_sources`) for the cheapest stations.
  The position of the cheapest station is in the attributes
  `station_latitude` and `station_longitude`.
- Add `cluster: false` to the map card to keep all markers separate. With
  clustering on, close markers are grouped and show station initials (for
  example "ESD ESS ESS +5") instead of prices. In the full-screen map panel,
  the cluster button at the top right (below the zoom buttons) switches it.

## Opening hours and price trend

The card shows when a station closes and whether its price went up or down.

- **Opening hours:** a station card shows "Closes at 20:30" or, for a closed
  station that opens later today, "Opens at 06:00". Stations that never close
  show "24/7". The times follow German local time. The data comes from the
  attributes `opening_hours` and `open_24h`, which only the data source
  TankPuls provides. With InfraNode the card shows the plain open or closed
  state. Switch it off with `show_hours: false`.
- **Price trend:** a small **red arrow up** means the price rose, a **green
  arrow down** means it fell. The card reads the history of the sensor from
  the Home Assistant recorder and compares the current price with the last
  different price within `trend_hours` (default 24 hours). Hover over the
  arrow to see the old price, the difference in cent and the time of the
  change. Without a recorder history, or when the price did not change in that
  time, no arrow is shown. Switch it off with `show_trend: false`.

The card asks the history only when a price changed, so it adds no load on the
price services.

![Card with opening hours and price trend](../images/card-navigation-en.png)

## Navigation link

With `show_navigation: true` the card shows a small blue navigation icon next
to every station name. A tap opens directions to the station in Google Maps,
or in Apple Maps on an iPhone or iPad. On a phone this starts the Maps app, so
you can navigate straight to the station.

```yaml
type: custom:tankebilliger-card
show_navigation: true
entities:
  - sensor.home_cheapest_super_e10
stations:
  - sensor.aral_riehler_strasse_super_e10
```

![Card with navigation icons](../images/card-navigation-en.png)

The destination is the GPS position of the station, taken from the sensor
attributes (`latitude` and `longitude` on station sensors, `station_latitude`
and `station_longitude` on the Cheapest sensors). If a station has no position,
the address is used instead. The option is off by default, and no request to
Google is made until you tap the icon. It can also be switched on in the
visual card editor.

The option `navigation_provider` chooses the maps app. With the default `auto`,
iPhones and iPads use Apple Maps (`maps.apple.com`) and all other devices use
Google Maps. Set `google` or `apple` to force one of them. On an iPhone the
Google link also works: it opens the Google Maps app if it is installed, and
otherwise the Google Maps website.

## How it works

- Entity IDs depend on the name of the entry and on the language Home
  Assistant used when the entities were created. Find yours under **Settings**,
  **Devices & services**, **TankeBilliger**, or in **Developer tools**,
  **States** (filter for `cheapest` or `günstigster`).
- Tap a price to open the history dialog of the sensor.
- Tap a station name to open a map dialog with the price markers (the
  `geo_location` entities of the integration), centred on that station.
  Buttons at the top switch the fuel type.
  **Show all** fits all markers into the view. The map is the built-in map
  card of Home Assistant. Below it is a link to Google Maps, which is only
  opened when you click it. Disable the dialog with
  `show_map_link: false`.
- The card follows the language of your Home Assistant profile (German or
  English).
- The source line with the license of the price data (MTS-K via Tankerkönig,
  CC BY 4.0) is always shown, because the license requires it.

## Troubleshooting

| Symptom | Solution |
| --- | --- |
| Card not found in the picker | Restart Home Assistant, reload the page with `Ctrl+F5`, or add the resource manually (see [Installation](#installation)). |
| "Custom element doesn't exist" | The file is not loaded. Check that `/tankebilliger/tankebilliger-card.js` opens in the browser. |
| "Entity not found" in the card | The entity ID is wrong or the entity was renamed. Copy it again from the entity settings. |
| Shows "No open station with a price" | No open station in the area reports a price for this fuel. Increase the radius in the integration options. |
| Price tile shows a dash | The sensor is unavailable. Check the integration under **Devices & services**. |

## See Also

- [Main documentation](../README.md)
- [Screenshot folder](../images/README.md)
