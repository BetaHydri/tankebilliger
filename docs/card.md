# TankeBilliger Card

English | [Deutsch](card.de.md)

A Lovelace card for the [TankeBilliger](../README.md) integration. It shows
the cheapest price per fuel type like a station price pylon, compares it with
the average of the area and can list your favourite stations. New: a section
with the cheapest stations around your car or phone, see
[nearby](#nearby).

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

![Visual editor of the card](../images/card-editor.png)

## Configuration

| Option | Type | Default | Description |
| --- | --- | --- | --- |
| `type` | string | required | `custom:tankebilliger-card` |
| `entities` | list | | "Cheapest ..." sensors of the integration, one per fuel type |
| `stations` | list | | Price sensors of tracked stations (see below) |
| `nearby` | list | | "Cheapest ... nearby" sensors, one per fuel type (see below) |
| `nearby_count` | number | `3` | Stations per fuel type in the nearby section (1 to 5) |
| `nearby_sort` | `price` or `distance` | `price` | Start order of the nearby list; buttons in the section switch it |
| `chargers` | list | | "Charging stations nearby" sensor (optional feature, works without a key) |
| `charger_count` | number | `3` | Charging sites shown in the charging section (1 to 10) |
| `charger_min_power` | number | `0` | Hide sites below this power in kW, for example `50` for fast chargers only |
| `charger_types` | list | empty | Only show sites with at least one connector of these types, for example `CCS` and `Type 2`. An empty list switches the filter off, see [Connector types](#connector-types) |
| `stations_collapsed` | boolean | `false` | Start with the stations section collapsed |
| `nearby_collapsed` | boolean | `false` | Start with the nearby section collapsed |
| `chargers_collapsed` | boolean | `false` | Start with the charging section collapsed |
| `title` | string | "Fuel prices" | Card title |
| `style` | string | `pylon` | `pylon` (dark price pylon) or `plain` (follows your theme) |
| `show_average` | boolean | `true` | Show average and the difference in cent |
| `show_address` | boolean | `true` | Show the address of the station |
| `show_map_link` | boolean | `true` | Station and charging site names open a map dialog |
| `show_navigation` | boolean | `false` | Small navigation icon next to the station name, opens directions in a maps app |
| `show_hours` | boolean | `true` | Show "Closes at 20:30", "Opens at 06:00" or "24/7" (TankPuls only) |
| `show_trend` | boolean | `true` | Show a red arrow up or a green arrow down when the price changed (needs the recorder) |
| `trend_hours` | number | `24` | How far back the trend looks for the last price change, in hours |
| `navigation_provider` | string | `auto` | `auto` (Apple Maps on iPhone and iPad, Google Maps elsewhere), `google` or `apple` |
| `map_label` | string | `state` | Only used without map markers: label of sensor markers, `state` (price) or `icon` |

At least one of `entities`, `stations` or `nearby` is required.

The visual editor only offers the sensors that fit each list and explains
them. The stub config of a new card already selects the cheapest sensors, the
nearby sensors and the charging sensor. A collapsed section shows a one-line
summary and opens with a click.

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

### nearby

The nearby search follows a device tracker or a person, for example your car
or your phone. Choose the tracker and a radius in the integration options
(**Tracker for the nearby search**, **Nearby search radius**). The integration
then creates the sensors **Cheapest *type* nearby**. Add them to `nearby`:

```yaml
type: custom:tankebilliger-card
title: Fuel prices on the road
show_navigation: true
nearby:
  - sensor.home_cheapest_diesel_nearby
  - sensor.home_cheapest_super_e10_nearby
nearby_count: 3
```

![Card with the nearby search](../images/card-nearby-en.png)

Abroad the section uses the price source of the country the tracker is in. The
heading then also names the country and the unit of its prices, for example
`Near Motorhome · 5 km · DK · DKK/L`, and the sensors list that country's prices.
Sensors for fuel types that country does not list (for example HVO in
Denmark) show that no station was found. Add the fuel types you want abroad in
the option **Additional fuel types abroad**.

The section is headed **Near *name of the tracker*** with the radius. For each
fuel type it lists the cheapest open stations around the current position of
the tracker, cheapest first and in green, with address, distance from the
tracker, opening hours and, with `show_navigation`, a navigation icon. The list
changes when the tracker moves, because the integration searches again after
at least 1 km (at most every 2 minutes). While the position of the tracker is
unknown the section says so. The map dialog also shows the tracker.

Further details are in
[Nearby search around a tracker](nearby-search.md).

### chargers

Optional: public charging stations for electric cars around the same tracker,
from OpenStreetMap and the Bundesnetzagentur (no key) and optionally Open
Charge Map. They are off by default. How to switch them on is described in
[Charging stations](charging-stations.md). Then add the sensor
**Charging stations nearby** to `chargers`:

```yaml
type: custom:tankebilliger-card
title: Fuel prices and charging on the road
show_navigation: true
nearby:
  - sensor.home_cheapest_diesel_nearby
chargers:
  - sensor.home_charging_stations_nearby
charger_count: 3
charger_min_power: 50
```

![Card with fuel prices and charging stations](../images/card-chargers-en.png)

The section is headed **Charging stations near *name of the tracker*** with the
radius. Each site shows its distance from the tracker, the maximum power in kW
(AC or DC), the connector types, the number of charging points and, with
`show_navigation`, a navigation icon. There are no prices and no live
availability, because there is no free, uniform source for them. The map
dialog also shows the charging sites as blue markers.

#### Connector types

With `charger_types` the section only lists sites that have at least one
connector of a wanted type. The check ignores upper and lower case:

```yaml
chargers:
  - sensor.home_charging_stations_nearby
charger_types:
  - CCS
  - Type 2
```

The names differ between the sources, so the card compares the kind of the
connector, not the exact text: `CCS` also matches "CCS (Type 2)", "CCS/Combo"
and "Combo". `Type 2` (or `Typ 2`) matches only the AC connector Type 2, not
the CCS connector that is built on it. The other kinds are `CHAdeMO`,
`Type 1` (or `J1772`), `Tesla` and `Schuko`. Any other word is searched as
text in the connector name, for example `CEE`.

- The filter works on the 12 nearest sites that the sensor holds, so it can
  leave fewer sites than `charger_count`. The map dialog is not filtered.
- Works together with `charger_min_power`. When the filter hides every site,
  the card says so.
- The card editor has a field for it, with the common types to choose from
  and free input.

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
- The station or charging site you opened is marked with an orange ring and
  is never hidden in a marker group. A click on another marker moves the
  ring. In older Home Assistant versions with a Leaflet map, markers also
  grow with the zoom level. A click on a marker
  shows a details panel (station: prices, address, distance, hours,
  navigation; charging site: operator, address, distance, power, points,
  connectors, cost, access).
- Tap the name of a charging site to open a map centred on that site. If the
  charging sites list both AC and DC connectors, buttons above the map
  filter the markers: AC + DC, DC or AC (like the fuel buttons).
- The card follows the language of your Home Assistant profile (German or
  English).
- The source line with the license of the price data is always shown,
  because the licenses require it. It comes from the attribution of the
  sensors, for example MTS-K via Tankerkönig (CC BY 4.0) in Germany or the
  French price register in France.
- Prices use the unit of the sensor. For other countries the unit is
  €/L, in Denmark DKK/L. A price of 10 or more is shown with two decimals
  and the trend and average use øre instead of cent.

## Troubleshooting

| Symptom | Solution |
| --- | --- |
| Card not found in the picker | Restart Home Assistant, reload the page with `Ctrl+F5`, or add the resource manually (see [Installation](#installation)). |
| "Custom element doesn't exist" | The file is not loaded. Check that `/tankebilliger/tankebilliger-card.js` opens in the browser. |
| "Entity not found" in the card | The entity ID is wrong or the entity was renamed. Copy it again from the entity settings. |
| Shows "No open station with a price" | No open station in the area reports a price for this fuel. Increase the radius in the integration options. |
| Price tile shows a dash | The sensor is unavailable. Check the integration under **Devices & services**. |
| Nearby section says "Sensor unavailable or no tracker set in the integration options" | The sensor has no tracker data. Select a tracker in the integration options (**Configure**), and pick the current sensors in the card (an old, unavailable sensor from an earlier setup shows this). |

## See Also

- [Main documentation](../README.md)
- [Screenshot folder](../images/README.md)
