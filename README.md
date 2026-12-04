# TankeBilliger mit EV Ladestationen

English | [Deutsch](README.de.md)

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=BetaHydri&repository=tankebilliger&category=integration)
[![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=tankebilliger)

Current fuel prices for Germany and seven more European countries directly in
Home Assistant. The integration shows the cheapest station near you, the
average price and the prices of your favourite stations. It includes a
ready-made dashboard card and works with the built-in map card.

> **New: France, Austria, Italy, Portugal, Spain, Croatia and Denmark.**
> Choose **Other European countries** when you add the integration. The prices
> come from the official price registers of these countries, without any key.
> Italy also lists HVO diesel. See
> [Countries and data sources](#countries-and-data-sources).

> **New: nearby search around your car or phone.** Pick a device tracker or a
> person and a radius. The integration then searches the stations around the
> current position of the tracker, with live prices, on a card, on the map and
> as sensors. The search follows you wherever you drive, **also into other
> countries**: abroad it uses the price source of that country, with its
> currency and fuel types. Ideal for a motorhome trip.
> See [Nearby search around a tracker](#nearby-search-around-a-tracker).

> **Also new: charging stations for electric cars (optional).** The nearby
> search can show public charging stations around the tracker as well, with
> power in kW and connector types, including DC fast chargers. This works
> **without any key**, from OpenStreetMap and the Bundesnetzagentur register.
> A free Open Charge Map key is optional and adds more sites. See
> [Charging stations](#charging-stations-optional).

![TankeBilliger card](images/card-pylon-en.png)

## News

- **New in 0.9.4: Spain works again, and the Go'on option is gone.** The
  Spanish ministry service answered with HTTP 503 for days. Spain now falls
  back to the free Gasolina hoy API (preciosgasolina.es, the same ministry
  data) while the ministry service is not available. The Go'on API key option
  for Denmark is hidden, because Go'on's server rejects the keys it sends out.
- **New in 0.9.0: the nearby search follows you abroad.** With a tracker
  selected, the nearby search now uses the price source of the country the
  tracker is in, so a German entry shows Danish prices in Denmark and
  Austrian prices in Austria, without extra entries. Prices and unit follow
  the country (for example DKK/L). The new option **Additional fuel types
  abroad** also searches fuels such as HVO or premium diesel wherever the
  country lists them.
- **New in 0.8.1: plausibility check for country prices.** Obvious entry
  errors in the national price files no longer show up as the cheapest
  price, for example premium diesel listed at 1.000 per litre in Italy. A
  price below half or above twice the national median of its fuel is ignored.
  All country sources were tested along a route with the nearby search.
  Spain could not be checked against live data yet, because the ministry
  service was down.
- **New in 0.8.0: seven more countries.** France, Austria, Italy, Portugal,
  Spain, Croatia and Denmark from their official price registers, with new
  fuel types such as Super 95, Super 98, premium diesel, HVO, LPG and E85.
  Denmark has prices in DKK per litre.
  If a source fails, the last data stays available for up to 6 hours. See
  [Countries and data sources](#countries-and-data-sources).
- **New in 0.5 to 0.7: charging stations.** Power in kW with AC and DC, the
  connector types and AC, DC and AC + DC filter buttons on the map of the
  card. See [Charging stations](#charging-stations-optional).

All changes are listed in the [changelog](CHANGELOG.md).

## Contents

- [News](#news)
- [Features](#features)
- [Countries and data sources](#countries-and-data-sources)
- [Data sources compared](#data-sources-compared)
- [Installation](#installation)
- [Setup](#setup)
- [Changing options later](#changing-options-later)
- [Nearby search around a tracker](#nearby-search-around-a-tracker)
- [Charging stations (optional)](#charging-stations-optional)
- [Entities](#entities)
- [Dashboard card](#dashboard-card)
- [Prices on the map](#prices-on-the-map)
- [Examples](#examples)
- [Frequently asked questions](#frequently-asked-questions)
- [Troubleshooting](#troubleshooting)
- [Data, license and terms of use](#data-license-and-terms-of-use)
- [Development](#development)

## Features

- **New: nearby search around a tracker.** Choose your car or phone and a
  radius, and the cheapest stations around its current position are searched
  dynamically. They show up in their own section of the card, as map markers
  and as sensors. **Abroad it switches to the source of the country the
  tracker is in**, without extra entries.
- **Optional: charging stations for electric cars** around the tracker from
  OpenStreetMap and the Bundesnetzagentur (no key), plus Open Charge Map with
  an optional free key. With power and connector types, no prices.
- Two data sources for Germany: **TankPuls** (location and radius) or
  **InfraNode** (city). Neither needs a registration or an API key.
- **Seven more countries** from their official price registers: France,
  Austria, Italy, Portugal, Spain, Croatia and Denmark, see
  [Countries and data sources](#countries-and-data-sources).
- Any combination of **Super E5**, **Super E10** and **Diesel** for Germany,
  for example if you own several vehicles. The other countries add Super 95,
  Super 98, premium diesel, HVO, LPG and E85 where their source lists them.
- Per fuel type: cheapest price in the area with name, address and distance of
  the station, plus the average price.
- Track **favourite stations**, each as its own device with prices and opening
  status.
- Several entries possible, for example "Home" and "Work".
- A bundled **Lovelace card** in a dark price pylon style or a plain style.
- Prices as markers on the built-in Home Assistant **map card**, with a map
  dialog in the dashboard card that switches between fuel types.
- German and English user interface and documentation.

## Countries and data sources

**Germany** uses the TankPuls or InfraNode data sources. Both get their
prices from the **Markttransparenzstelle für Kraftstoffe (MTS-K)** of the
German Federal Cartel Office, delivered by Tankerkönig. The MTS-K only covers
stations in Germany.

- A location abroad (for example Vienna, Zurich, Paris) returns **no
  stations** with TankPuls or InfraNode. Use **Other European countries**
  instead.
- Locations near the border work, but only stations on the German side are
  listed.
- InfraNode only knows German cities (84 large cities). A city like Vienna is
  rejected.

**Other countries** come from their own official sources. None needs a
registration or an API key:

| Country | Source | Fuel types | Notes |
| --- | --- | --- | --- |
| France | data.economie.gouv.fr (DGCCRF) | E10, E5 (SP95), Super 98, Diesel, LPG, E85 | Time of the last price change per fuel |
| Austria | E-Control Spritpreisrechner | Super 95, Diesel | Live service, but no price times. At most the 10 nearest stations per fuel, the service chooses the area |
| Italy | MIMIT Osservaprezzi | Super 95, Diesel, Premium diesel, HVO, LPG | Daily file of the previous day, so prices are not live (`source_date`). The self-service price is used |
| Portugal | DGEG Preços de Combustíveis | Super 95, Super 98, Diesel, Premium diesel, LPG | Time of the last price change per fuel |
| Spain | Ministerio para la Transición Ecológica | E5, E10, Super 98, Diesel, Premium diesel, LPG, E85 | The ministry file has no price times. Falls back to Gasolina hoy (same data, updated twice a day) while the ministry service is down. That source has no E10 and no E85 |
| Croatia | Ministry of Economy (mzoe-gor.hr) | Super 95, Diesel, LPG | Regulated prices without a date, `source_date` shows the change time of the file. The lowest price counts when a station lists several variants |
| Denmark | OK, Shell, OIL! | Super 95, Diesel, Premium diesel | Time of the last price change per fuel. Prices in DKK. Some chains are missing, see below |

- **Set up:** choose **Other European countries**, the country and the
  location, see [Fields for other countries](#fields-for-other-countries).
- **Currency:** prices are shown in the unit of the country, as the source
  gives them. Denmark uses DKK per litre, the others € per litre.
- **Travelling:** the [nearby search](#nearby-search-around-a-tracker) uses
  these sources for any country the tracker is in, not only the country of
  the entry. The country is detected from the position, with Germany
  (TankPuls) included.
- **Open status:** these sources do not say whether a station is open. A
  station with a price counts as open, so the **Open** sensor is on whenever
  the station has a price.
- **Freshness:** The `price_since` attributes show since when a price is
  valid. France, Portugal and Denmark deliver it per price, Italy delivers a
  daily file of the previous day (attribute `source_date` with the date of the
  file). Austria is a live service without timestamps. Croatia delivers
  regulated prices without a date, there `source_date` shows the change time
  of the file on the server. Spain delivers no timestamps from the ministry
  file. While the ministry service is down, the fallback Gasolina hoy
  delivers them (updated twice a day, around 8:00 and 20:00), and
  `source_date` shows its last update.
- **No CNG:** it is priced per kilogram, not per litre, so it is left out.
- **Entry errors:** in the national files (all countries except France and
  Austria) a price below half or above twice the national median of its fuel
  is ignored, for example a diesel price of exactly 1.000 in the Italian
  file. Everything else is shown as the source gives it.
- **Denmark:** only OK, Shell and OIL! publish their prices with coordinates.
  Q8, F24, Circle K and INGO do not, so their stations are missing. The
  Go'on stations (about 200) are not included either: the API keys that Go'on
  sends out are currently rejected by Go'on's own server, so the option to
  enter a key is not offered.
- **If a source fails:** the last data stays available for up to 6 hours, so
  a short outage does not make the sensors unavailable. A Danish chain that
  fails is skipped while the others keep working.

**Not available:** Sweden, Norway and Finland have no official open price
source, only prices reported by users without a clear license. Slovenia
needs credentials from the ministry, and the United Kingdom needs an OAuth
registration. They are not included.

## Data sources compared

| | TankPuls | InfraNode |
| --- | --- | --- |
| Define the area | Location on a map and radius (1 to 25 km) | City from a list (84 large cities) |
| Search radius | free | fixed, about 5 km around the city centre |
| Tracked station outside the area | fetched individually | not possible |
| Requests per update | one per fuel type | one |
| Anonymous limit | 60 requests per minute and IP | 300 per minute, 6000 per hour |

**Recommendation:** Use TankPuls if you want to cover your home, a commute or
a larger radius. Use InfraNode if prices "in the city" are enough and you do
not want to pick coordinates. Please read the
[terms of use](#data-license-and-terms-of-use) first.

## Installation

### With HACS (custom repository)

The quickest way: click the first button at the top of this page. It opens
the repository in the HACS of your Home Assistant. Or do it by hand:
1. Open HACS, open the menu at the top right and choose **Custom
   repositories**.
2. Add `https://github.com/BetaHydri/tankebilliger` with the category
   **Integration**.
3. Search for **TankeBilliger**, download it and restart Home Assistant.

### Manually

1. Copy the folder `custom_components/tankebilliger` into the directory
   `config/custom_components/` of your Home Assistant installation.
2. Restart Home Assistant.

Home Assistant 2025.1 or newer is required.

## Setup

Click the second button at the top of this page to start the setup directly.
Or do it by hand in the user interface:

1. **Settings**, **Devices & services**, **Add integration**.
2. Search for **TankeBilliger**.
3. Choose the data source: **TankPuls**, **InfraNode** or **Other European
   countries**.
4. Fill in the fields (see below) and submit.

<!-- screenshot: images/config-flow-source.png (choose the data source) -->

When you submit, the integration checks that the data source is reachable. On
an error you stay in the form and can correct your input.

### Fields for TankPuls

| Field | Meaning |
| --- | --- |
| Name | Title of the entry and name of the device, for example "Home". It is part of the entity IDs. |
| Location | Centre of the search. Preset with the location of your Home Assistant installation. Can be moved on the map. |
| Search radius | Radius in kilometres (1 to 25). A larger radius finds more stations, so the cheapest price tends to be lower. |
| Fuel types | One or more types. Each type gets its own sensors. At least one is required. |
| Update interval | Minutes between requests (5 to 120, default 10). |

<!-- screenshot: images/config-flow-tankpuls.png (TankPuls form) -->

### Fields for InfraNode

| Field | Meaning |
| --- | --- |
| City | One of the 84 supported cities. The entry is named after the city. |
| Fuel types | As for TankPuls. |
| Update interval | As for TankPuls. |

<!-- screenshot: images/config-flow-infranode.png (InfraNode form) -->

### Fields for other countries

First choose the country, then fill in:

| Field | Meaning |
| --- | --- |
| Name | Title of the entry and name of the device. |
| Location | Centre of the search. It must be in the chosen country. |
| Search radius | Radius in kilometres (1 to 25). Austria chooses the area itself. |
| Fuel types | Only the types the source of this country lists. |
| Update interval | As for TankPuls. |

If no station is found around the location, the form shows an error.

#### Example: a static search area in another country

The steps for a country such as Portugal, France or Denmark (the
screenshots show the German interface):

1. Add the integration and choose **Other European countries (official
   sources)**.

   ![Choose the data source](images/integration-add.png)

2. Choose the country.

   ![Choose the country](images/integration-region-add.png)

3. Give the entry a name, search for a city or move the marker on the map to
   the centre of the search area, and set the radius and the fuel types. The
   location must be in the chosen country.

   ![Name, location and radius](images/integration-region-config.png)

4. The stations of this area appear with their prices on the map card, here
   around Lisbon.

   ![Price markers in Portugal](images/integration-euregion-map.png)

5. A new entry only has its fuel types and the radius. Everything else, such
   as the tracker, is still empty and optional, see
   [Changing options later](#changing-options-later).

This entry is a **fixed** search area, like your home. You only need one per
place you want to watch all the time. To follow a vehicle or a person instead,
choose a tracker in the options, see
[Nearby search around a tracker](#nearby-search-around-a-tracker). That search
switches to the country the tracker is in by itself, so you do not need an
entry per country for travelling.

### Several vehicles with different fuels

Select all needed types, for example **Super E10** and **Diesel**. The
integration requests them together and creates separate sensors for each type.
You can change the selection at any time in the
[options](#changing-options-later).

### Second location

Add the integration a second time, for example for your workplace. Give each
entry its own name, because the name is part of the entity IDs.

### Several people, each with their own vehicle

The tracker for the nearby search is set per entry. For several people in
one Home Assistant, add one entry per person, for example **Anna** and
**Ben**, with the same home location and fuel types or different ones. In the
options of each entry choose the person's own tracker (a `person` or the
`device_tracker` of their car). Every entry gets its own device and its own
sensors, for example `sensor.anna_cheapest_diesel_nearby` and
`sensor.ben_cheapest_diesel_nearby`, and its own charging stations if you
switch them on. Since 0.9.3 the same location can be added several times as
long as the names differ. Before that, a location could only be added once.

### Tip on the interval

Since 1 April 2026 prices may only rise once a day at 12:00, decreases are
allowed at any time. An interval of 10 to 30 minutes is plenty. Shorter
intervals only burden the free services without any benefit for you.

## Changing options later

**Settings**, **Devices & services**, **TankeBilliger**, then **Configure** on
the entry. The screenshot shows the options of a freshly added entry for
another country, with the optional settings still empty (German interface):

![Options of a new entry](images/integration-configuration.png)

You can change:

| Option | Meaning |
| --- | --- |
| Fuel types | Add or remove types. |
| Search radius | TankPuls and other countries. |
| Update interval | Minutes between requests. |
| Stations on the map | Number of cheapest stations shown as markers (0 = off, default 10). |
| Tracker for the nearby search | Optional. A device tracker or person. Switches the [nearby search](#nearby-search-around-a-tracker) on. |
| Nearby search radius | Radius around the tracker in km (1 to 25, default 5). |
| Additional fuel types abroad | Optional. Fuels that are also searched around the tracker wherever the source of its country lists them, for example HVO or premium diesel. See [Fuel types abroad](#nearby-search-around-a-tracker). |
| Show charging stations | Optional, off by default. Shows [charging stations](#charging-stations-optional) around the tracker. Needs the tracker, no key. |
| Open Charge Map API key | Optional, adds more sites. See [how to get the key](#how-to-get-the-optional-api-key). |
| NOBIL API key | Optional, adds the official Nordic register. See [how to get the NOBIL key](#how-to-get-the-optional-nobil-key-nordic-countries). |
| Tracked stations | Choose individual stations of the area. |

The entry reloads automatically after saving.

<!-- screenshot: images/options.png (options dialog) -->

### Tracking favourite stations

The list **Tracked stations** contains the stations of your area, sorted by
distance (at most the nearest 150). For every selected station a device is
created with

- one price sensor per selected fuel type,
- an **Open** sensor.

Notes:

- The list is only filled when the entry is loaded and has received data. If
  it is empty, open the options again a bit later.
- With TankPuls, tracked stations stay available even if you reduce the
  radius. They are then requested individually and do not count towards
  "Cheapest" and "Average".
- With InfraNode, the station must be part of the city list, otherwise it is
  unavailable.
- If you remove a station from the selection, its device and entities are
  deleted.

## Nearby search around a tracker

Until now the search area was fixed. With the nearby search the centre is a
**device tracker or a person**, for example your car or your phone. The
integration looks for the cheapest stations within a radius around the current
position of the tracker, and the result moves along with you. Drive to another
city and the cheapest stations there appear, with live prices.

![Card with the nearby search](images/card-nearby-en.png)

### Set it up

1. Open **Settings**, **Devices & services**, **TankeBilliger**, **Configure**.
2. Choose a **Tracker for the nearby search** (any `device_tracker` or
   `person`) and set the **Nearby search radius** (1 to 25 km).
3. Save. The entry reloads and creates the sensor **Cheapest *type* nearby**
   for every selected fuel type, for example
   `sensor.home_cheapest_super_e10_nearby`.
4. Add the sensors to the card in the new section `nearby`:

```yaml
type: custom:tankebilliger-card
title: Fuel prices on the road
show_navigation: true
nearby:
  - sensor.home_cheapest_diesel_nearby
  - sensor.home_cheapest_super_e10_nearby
nearby_count: 3
```

The section lists the cheapest open stations per fuel type with price,
address, distance from the tracker, opening hours and a navigation icon.
`nearby_count` sets how many stations are shown per fuel type (1 to 5, default
3). Leave the tracker empty to switch the nearby search off again.

### What you get

- The sensor **Cheapest *type* nearby**. Its value is the lowest price around
  the tracker. The attributes `nearby_stations` (the five cheapest stations),
  `tracker`, `tracker_name`, `radius_km`, `average` and `stations` can be used
  in automations, for example to notify you of a cheap station on your way.
- Map markers for the cheapest stations around the tracker, in the same
  `tankebilliger` source as the other markers. The map dialog of the card also
  shows the tracker itself.
- The section appears in the card as **Near *name of the tracker*** with the
  radius.

### How it behaves

- **Dynamic:** when the tracker has moved at least 1 km, the stations around
  the new position are searched, at most once every 2 minutes, so a moving car
  does not flood the service. In addition the normal update interval applies.
- **At start:** the integration loads the stations of the search area first.
  The nearby search and the charging stations follow in the background a few
  seconds later, so the nearby sensors are briefly empty after a start or
  reload.
- **TankPuls** searches directly around the tracker, even far away from your
  main search area. **InfraNode** has no radius search of its own, so inside
  Germany the nearby search of an InfraNode entry uses TankPuls.
- **Abroad:** the nearby search detects the country of the tracker and asks
  the source of that country (Germany, France, Austria, Italy, Portugal, Spain,
  Croatia, Denmark). Prices and unit follow it, for example DKK/L in
  Denmark. The sensor attributes `country` and `roaming` tell where the
  prices come from. Countries without a source, such as Sweden, show nothing.
  If a source is down, the last result is kept. Austria chooses the area
  itself and returns at most the 10 nearest stations per fuel type, so the
  nearby radius is not exact there.
- **Fuel types abroad:** your selected fuel types are mapped to the ones of
  the country. Super E5 and E10 show the Super 95 price where only Super 95
  exists (and the other way round). Fuels a country does not list are
  skipped. Select **Additional fuel types abroad** (for example HVO or
  premium diesel) to get sensors for them. They show prices wherever the
  source lists them, and stay empty elsewhere, for example at home in
  Germany.
- **Two separate searches:** the sensors **Cheapest *type*** and **Average
  *type*** always use the fixed location of the entry and the **Search
  radius**. Only the sensors **Cheapest *type* nearby** follow the tracker and
  use the **Nearby search radius**.
- A tracker without GPS (for example a router based tracker) that is at home
  uses the home location of Home Assistant. While the position is unknown the
  card says so.
- **Privacy:** the position of the tracker is sent to TankPuls as the centre
  of the search, rounded to about 100 metres. Abroad it can also go to the
  service of that country, where the service searches by position (France,
  Austria); the Italian, Portuguese, Spanish, Croatian and Danish files are
  downloaded whole and filtered in Home Assistant. Nothing else is sent. Do not
  select a tracker if you do not want this.

### Travelling abroad (example: motorhome)

One entry is enough, for example a German one with your motorhome tracker:

1. In the options choose the tracker and select the fuel types you usually
   buy, for example **Diesel**.
2. Under **Additional fuel types abroad** select what you also want where it
   exists, for example **Premium diesel** and **HVO**. The integration then
   creates the sensors **Cheapest Premium diesel nearby** and **Cheapest HVO
   nearby**. At home in Germany they stay empty, because the German source
   does not list them.
3. Add the sensors to the `nearby` section of the card.

Crossing the border works like this:

- The tracker moves into Denmark. Within a few minutes (at most one lookup
  every 2 minutes, after at least 1 km of movement) the sensors switch to the
  Danish sources and show prices in DKK/L. The card title shows the country
  and the unit, for example `Near Motorhome · 5 km · DK · DKK/L`.
- Diesel stays Diesel. Super E5 or E10 show the Super 95 price where only
  Super 95 exists. Premium diesel appears where the country lists it (Italy,
  Portugal, Spain, Denmark with Shell), HVO only in Italy.
- Near a border the source of the entry's own country is asked first. If it
  has no station within the radius, the neighbouring country is tried.
- Back in Germany the sensors show euros again.

The sensors **Cheapest *type* nearby** do not keep long-term statistics,
because their unit changes with the country. Use the attributes `country` and
`roaming` in automations, for example to notify only abroad.

## Charging stations (optional)

The nearby search can also show public charging stations for electric cars
around the tracker. The data comes from up to four sources that are merged. A
source that is not reachable is only logged and skipped, the others keep
working:

| Source | Key | License | Strength |
| --- | --- | --- | --- |
| [OpenStreetMap](https://www.openstreetmap.org) | no | ODbL | Community data, good in cities |
| [Bundesnetzagentur](https://www.bundesnetzagentur.de) (via InfraNode) | no | CC BY 4.0 | Official register, complete for DC fast chargers |
| [Open Charge Map](https://openchargemap.org) | optional, free | mixed, e.g. CC BY-SA 4.0 | Community database, adds more sites |
| [NOBIL](https://nobil.no) (Enova) | optional, free | CC BY 4.0 | Official register for Norway, Sweden and Finland, power per connector |

You see the
location, operator, connector types, power in kW and the number of charging
points. **There are no prices and no live availability:** prices depend on the
provider and the tariff, and there is no free, uniform source for them.
Whether a charging point is free or in use is published only per operator
(via the Mobilithek, with an account and a machine certificate), which is too
complicated for an integration without registration. If an easier method
becomes available, it may be added later.

![Card with fuel prices and charging stations](images/card-chargers-en.png)

### The key is optional

Charging stations are **off by default**. When you switch on **Show charging
stations** they work right away, without any account or key. The free Open
Charge Map key only adds more sites. Leave the field empty if you do not want
it.

### How to get the optional API key

1. Open
   [openchargemap.org/profile/applications](https://openchargemap.org/profile/applications)
   and sign in. A free account is enough, you can register there.
2. Under **My API Keys** click **Register an Application**.
3. Fill in the form (the name is up to you, for example *Home Assistant*) and
   save.
4. The new key appears in the list in the column **API Key**. Copy it.

![Open Charge Map: My API Keys with the Register an Application button](images/ocm-api-keys.png)

### How to get the optional NOBIL key (Nordic countries)

NOBIL is the official charging register for Norway, Sweden and Finland. It is
only asked when the tracker is in the Nordic region.

1. Open [info.nobil.no/api](https://info.nobil.no/api).
2. Use the form **Be om en API-nøkkel / Ask for an API-key** and register
   your project with the details the form asks for.
3. After the registration NOBIL confirms that the key is sent to you within
   two working days. Paste it into **NOBIL API key** in the options when it
   arrives.

The key is free. NOBIL data is licensed under CC BY 4.0. This source was
written from the published API description (version 3) and is tested offline
only. If NOBIL answers in an unexpected way, the other sources keep working
and the Home Assistant log names the problem.

### Switch it on

1. Open **Settings**, **Devices & services**, **TankeBilliger**, **Configure**.
2. Select a **Tracker for the nearby search** (charging stations need it) and
   set the **Nearby search radius**.
3. Switch on **Show charging stations**. Optionally paste a key into **Open
   Charge Map API key** and, in the Nordic countries, into **NOBIL API key**.
4. Save. A key you entered is checked with its service. If it is
   rejected you stay in the form and see an error.

The entry reloads and creates the sensor **Charging stations nearby**, for
example `sensor.home_charging_stations_nearby`. Add it to the card in the new
section `chargers`:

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

### What you get

- The sensor **Charging stations nearby**. Its value is the number of charging
  sites within the radius. The attributes `chargers` (the twelve closest sites
  with name, operator, address, distance, `max_power_kw`, connectors and number
  of points), `tracker`, `radius_km` and `nearest_distance_km` can be used in
  automations.
- Blue map markers with a lightning bolt and the power, for example
  "150 kW", for the twelve closest sites, in the `tankebilliger` source of the
  map card. The map dialog of the card shows them too.
- In the card, the section **Charging stations near *name of the tracker***
  with distance, power (AC or DC), connector types, number of points and a
  navigation icon. `charger_count` sets how many sites are shown (1 to 10,
  default 3). `charger_min_power` hides slower sites, for example `50` shows
  fast chargers only.

### Good to know

- Charging stations are searched together with the stations of the nearby
  search, so the same rules apply: a new search after the tracker moved at
  least 1 km, at most once every 2 minutes, plus the normal update interval.
- Only sites that are not reported as out of service are listed. Whether a
  charging point is free right now is not part of the data.
- The power is the highest power listed for a single connector, as the source
  gives it. The total of a charging device with several points is not used,
  so four points of 11 kW show 11 kW, not 44 kW. A site with AC and DC
  connectors shows both, for example 150 kW DC and 22 kW AC. AC or DC is only
  shown when the source says so.
- **Privacy:** like for the fuel stations, the position of the tracker, rounded
  to about 100 metres, is sent to the charging sources (Overpass for
  OpenStreetMap, and Open Charge Map and NOBIL together with your keys if you
  set them).
  The Bundesnetzagentur data is downloaded per city without your position.
  Nothing is sent as long as the option is off.
- A key you entered is stored in the Home Assistant configuration of the
  integration. Do not share backups of your configuration with others.
- Each source has its own license, see the table above. The sources are named
  in the attributes and on the card. Open Charge Map is a free service with a
  fair use policy, so do not set very short update intervals.

## Entities

Names depend on the language. Entity IDs are built from the name of the entry
and the sensor name, for example `sensor.home_cheapest_super_e10`. You find the
exact ID in the entity settings.

### Device "name of the entry"

| Sensor | Value | Attributes |
| --- | --- | --- |
| Cheapest *type* | Lowest price in €/L among the open stations | `fuel`, `station`, `brand`, `address`, `distance_km`, `station_id`, `station_latitude`, `station_longitude`, `open_24h`, `opening_hours`, `price_since`, `average`, `median`, `stations` |
| Average *type* | Mean in €/L among the open stations | `fuel`, `median`, `stations` (number of stations considered) |
| Open stations | Number of currently open stations (diagnostic) | `total_stations`, `retrieved_at` |
| Cheapest *type* nearby | Lowest price around the tracker, in the currency of the country the tracker is in (€/L, DKK/L; only with a tracker, see [nearby search](#nearby-search-around-a-tracker)) | `fuel`, `tracker`, `tracker_name`, `tracker_located`, `radius_km`, `country`, `home_country`, `roaming`, `station`, `address`, `distance_km`, `average`, `stations`, `nearby_stations` |
| Charging stations nearby | Number of charging sites around the tracker (only with [charging stations](#charging-stations-optional) switched on) | `chargers`, `tracker`, `tracker_name`, `tracker_located`, `radius_km`, `nearest_distance_km`, `max_power_kw` |

Closed stations are not part of Cheapest and Average. If there is no open
station with a price the value is **unknown**.

### Device "station name" (per tracked station)

| Entity | Value | Attributes |
| --- | --- | --- |
| Sensor *type* | Price in €/L | `fuel`, `station`, `brand`, `station_id`, `address`, `distance_km`, `latitude`, `longitude`, `is_open`, `open_24h`, `opening_hours`, `price_since` |
| Binary sensor Open | on when the station is open | |

If a station reports no price for a type, the matching sensor is
**unavailable**.

### Map markers (`geo_location`)

For the cheapest stations (number set by **Stations on the map**) and for all
tracked stations the integration creates a `geo_location` entity per selected
fuel type. With a tracker for the
[nearby search](#nearby-search-around-a-tracker) the cheapest stations around
the tracker get markers as well. The picture of a marker is a round price
badge in the fuel colour (E5 red, E10 green, Diesel yellow). The state is the
distance in km, the attributes
contain `fuel`, `price`, `e5`, `e10`, `diesel`, `address`, `brand`, `is_open`
and `station_id`. Markers appear and disappear as the ranking changes.

The markers have a unique ID, so you can switch off a fuel type on the map:
open **Settings**, **Devices & services**, **Entities**, search for
`geo_location`, select the markers of that fuel type (for example all
*Super E5* ones) and disable them. A disabled marker stays disabled when the
ranking changes. The dashboard card then offers only the remaining fuel types
in its map dialog.

## Dashboard card

The integration brings its own Lovelace card, `custom:tankebilliger-card`. It
loads automatically, there is nothing to install. It shows

- the cheapest price per fuel type like on a station price pylon,
- how much cheaper it is than the average of the area,
- your favourite stations with opening status, the best price highlighted,
- the cheapest stations around your car or phone (new, see
  [nearby search](#nearby-search-around-a-tracker)).

```yaml
type: custom:tankebilliger-card
title: Fuel prices
entities:
  - sensor.home_cheapest_super_e10
  - sensor.home_cheapest_diesel
stations:
  - sensor.aral_riehler_strasse_super_e10
  - sensor.aral_riehler_strasse_diesel
```

| Price pylon | Plain style | Favourite stations |
| --- | --- | --- |
| ![Pylon](images/card-pylon-en.png) | ![Plain](images/card-plain-en.png) | ![Stations](images/card-stations-en.png) |

Full documentation with all options: [docs/card.md](docs/card.md).

Opening hours and trend: a station shows "Closes at 20:30", "Opens at 06:00"
or "24/7" (data source TankPuls only), and a small red arrow up or green arrow
down tells you that the price rose or fell. The arrow comes from the Home
Assistant recorder history, so it needs no extra requests. Hover over it to see
the old price. Switch them off with `show_hours: false` and `show_trend: false`.

Optional navigation: with `show_navigation: true` every station gets a small
navigation icon. A tap opens directions to the station in Google Maps, or in
Apple Maps on an iPhone or iPad (`navigation_provider: auto`, also `google` or
`apple`). On a phone this starts the Maps app. The destination is the GPS
position of the station. Nothing is sent to Google or Apple until you tap the
icon.

![Card with navigation icons](images/card-navigation-en.png)

<!-- screenshot: images/dashboard.png (your real dashboard) -->

## Prices on the map

The integration creates map markers (see [Entities](#entities)) that show the
price as a badge. Add them to a **Map** card with the source `tankebilliger`:

```yaml
type: map
auto_fit: true
geo_location_sources:
  - tankebilliger
entities:
  - zone.home
```

In the dashboard card, a click on a station name opens a map dialog with these
markers, centred on the station. Buttons at the top switch the fuel type.
A plain map card shows the markers of all fuel types at once, so several
badges can sit on top of each other at the same station.

In the map dialog the station or charging site you opened is marked with an
orange ring and is never hidden in a group, so you find it at once. A click on
another marker moves the ring. In older Home Assistant versions with a
Leaflet map, the markers also grow with the zoom level. A click on a marker
shows a details panel below
the map instead of the history dialog. For a station it lists prices,
address, distance, opening hours, the time since the price and a navigation
link. For a charging site it lists operator, address, distance, power (AC
and DC), number of points, connectors, cost and access. The name of a
charging site in the card list opens a map centred on that site. If the
charging sites list both AC and DC connectors, buttons above that map
filter the markers (AC + DC, DC or AC), like the fuel buttons. The
details panel works in the card's dialog only, not in a plain map card.

Markers that are close together are grouped by the map (clustering). A group
shows the initials of the stations instead of prices, for example "ESD ESS
ESS +5". Click the cluster button at the top right of the map (the dotted
icon below the zoom buttons) to switch clustering off, then every marker
shows its price. In a map card you can set `cluster: false` instead.

![Map dialog with price markers](images/map-markers-en.png)

The map is the built-in map card of Home Assistant, so tiles and style follow
your installation. The screenshot is an illustration with sample data from
Cologne. The small link below the map opens the location in Google Maps, only
when you click it.

You can also place individual price sensors on a map card, because they carry
`latitude` and `longitude` attributes:

```yaml
type: map
auto_fit: true
entities:
  - entity: sensor.aral_riehler_strasse_super_e10
    label_mode: state
  - entity: sensor.total_holzmarkt_super_e10
    label_mode: state
  - zone.home
```

More tips in [docs/card.md](docs/card.md#prices-on-the-home-assistant-map).

## Examples

### Notification when diesel is cheap

```yaml
alias: Diesel below 1.90 euro
mode: single
triggers:
  - trigger: numeric_state
    entity_id: sensor.home_cheapest_diesel
    below: 1.90
actions:
  - action: notify.notify
    data:
      title: Diesel is cheap
      message: >-
        {{ states('sensor.home_cheapest_diesel') }} €/L at
        {{ state_attr('sensor.home_cheapest_diesel', 'station') }},
        {{ state_attr('sensor.home_cheapest_diesel', 'address') }}
```

Adjust the entity IDs to your installation.

## Frequently asked questions

**Does the integration work abroad?**
Yes, in France, Austria, Italy, Portugal, Spain, Croatia and Denmark, see
[Countries and data sources](#countries-and-data-sources). TankPuls and
InfraNode only cover Germany.

**Is there HVO diesel?**
Only in Italy. The Italian file lists HVO, so it is offered as a fuel type
there. No other country source lists it.

**Do charging stations work abroad?**
OpenStreetMap and Open Charge Map cover other countries as well. The register
of the Bundesnetzagentur only covers Germany, and no country-specific
register is added. Abroad this has not been tested yet.

**How do I find stations while I am travelling?**
Select your car or phone as tracker in the options, see
[Nearby search around a tracker](#nearby-search-around-a-tracker). The
stations around the current position are searched dynamically.

**Can I see charging stations for electric cars and their prices?**
Charging stations yes, prices no. See
[Charging stations](#charging-stations-optional). Prices differ by provider and
tariff, and there is no free, uniform source.

**Can I see whether a charging point is free?**
No. The data sources only know location, power and connectors. Live status
exists only per operator and needs a registration, so it is not included. It
may be added if an easier method becomes available.

**Do I need an account for the charging stations?**
No. OpenStreetMap and the Bundesnetzagentur need neither an account nor a key.
A free Open Charge Map API key is optional and adds more sites, see
[how to get the key](#how-to-get-the-optional-api-key).

**Why do I not see a charging station?**
Check that **Show charging stations** is on, a tracker is selected and the
sensor is in the `chargers` list of the card. Lower `charger_min_power` or
increase `charger_count` and the radius. Unreachable sources are named in the
log as a warning, see [Troubleshooting](#troubleshooting).

**Can I see Super Plus, premium diesel, LPG or CNG?**
In Germany no. By law, stations only report Super E5, Super E10 and Diesel to
the MTS-K, so TankPuls and InfraNode contain only these three types. The
sources of the other countries add Super 98, premium diesel, LPG, E85 and (in
Italy) HVO where they list them. CNG is not offered anywhere, because it is
priced per kilogram.

**Why does the price differ from the sign at the station?**
The MTS-K receives prices from the operators. A few minutes can pass between a
price change and its display in Home Assistant.

**Why is the InfraNode average not a city average?**
InfraNode only looks at a radius of about 5 km around the city centre.
Cheapest and average therefore only apply to this area.

**Can I see price history?**
Home Assistant stores sensor values in its history and long-term statistics,
so the standard history and statistics cards work.

**Does it cost anything?**
No. Both services are free and need no registration in the way they are used
here.

## Troubleshooting

| Message or symptom | Cause and solution |
| --- | --- |
| "Failed to connect to the service" | Check the internet connection of Home Assistant. The service may be down briefly, try again later. |
| "Rate limit reached" | Too many requests from your IP address. Increase the interval. |
| "Unknown city" | The city is not available at InfraNode. Pick one from the list or use TankPuls. |
| Sensor "Cheapest" is unknown | No open station in the area reports a price for the type. Increase the radius. |
| "No stations found around this location in the chosen country." | The chosen country has no station with a price around the location. Check that the location is in that country or increase the radius. |
| Tracked station unavailable | The station reports no price for the type, or with InfraNode it is not in the city list. |
| The list of stations is empty | The entry is not loaded yet. Wait a few seconds and open the options again. |
| "NOBIL rejected the API key" | Check that you copied the whole key you got from NOBIL after the registration at [info.nobil.no/api](https://info.nobil.no/api). |
| "Open Charge Map rejected the API key" | Check that you copied the whole key from [openchargemap.org/profile/applications](https://openchargemap.org/profile/applications). Register a new application there if needed. |
| "Select a tracker for the nearby search" | Charging stations need a tracker. Select one in the options. |
| The card is not found | Restart Home Assistant and reload the page with `Ctrl+F5`, see [docs/card.md](docs/card.md#installation). |

Error messages are under **Settings**, **System**, **Logs**. For more detail
enable debug logging:

```yaml
logger:
  logs:
    custom_components.tankebilliger: debug
```

## Data, license and terms of use

- **Source of the prices:** Markttransparenzstelle für Kraftstoffe (MTS-K) of
  the Federal Cartel Office, obtained via
  [Tankerkönig](https://www.tankerkoenig.de) under the license CC BY 4.0. The
  source is named in the sensor attributes and the card and must be credited
  when you publish the data.
- **Purpose:** The data is meant for consumer information. Use by the mineral
  oil industry is excluded (section 6 MTSKraftV). The integration is meant for
  private use.
- **TankPuls:** Anonymous use with limits according to the
  [TankPuls documentation](https://api.tankpuls.de/docs).
- **InfraNode:** According to
  [InfraNode](https://infranode.dev/daten/spritpreise-api/) the terms of the
  data source apply as well, among them "retrieval only on actual user action,
  no automated permanent retrieval in the background and no permanent storage
  of the prices". Regular updates in Home Assistant strictly speaking do not
  fit this. Use InfraNode with a long interval or prefer TankPuls.
- **Other countries:** The prices come from the services named in
  [Countries and data sources](#countries-and-data-sources). France uses the
  Licence Ouverte 2.0 and Italy the IODL 2.0. The source is named in the
  sensor attributes and the card. For the other countries the terms of the
  respective service apply. The integration only requests the data in the
  update interval you set. In Denmark the prices are those the chains must
  publish by law. If the Spanish ministry service is not available, Spain
  uses Gasolina hoy (preciosgasolina.es, CC BY 4.0, with the data of the
  ministry), which is then named in the attribution.
- **Charging stations (optional):** Only used when you switch them on.
  OpenStreetMap data is licensed under the ODbL, the register of the
  Bundesnetzagentur under CC BY 4.0 (delivered by InfraNode). Open Charge Map
  is optional and has mixed licenses depending on the data provider, for
  example CC BY-SA 4.0. For its API key the
  [terms of Open Charge Map](https://openchargemap.org/site/about/terms) and
  its fair use policy apply. NOBIL (Enova), also optional, is licensed under
  CC BY 4.0.
- **This project:** MIT license, see [LICENSE](LICENSE).

The integration is an unofficial project and is not affiliated with the named
services.

## Development

The data source layer (`api.py`) does not depend on Home Assistant and can be
tested on its own.

```powershell
python -m venv $env:TEMP\tankebilliger-venv
& $env:TEMP\tankebilliger-venv\Scripts\python.exe -m pip install aiohttp pytest
& $env:TEMP\tankebilliger-venv\Scripts\python.exe -m pytest tests
& $env:TEMP\tankebilliger-venv\Scripts\python.exe tests/smoke_live.py
& $env:TEMP\tankebilliger-venv\Scripts\python.exe tests/smoke_countries.py FR AT
```

`smoke_live.py` calls the real services and prints sample data.
`smoke_countries.py` does the same for the country sources, optionally for
selected country codes. The card can be
previewed offline with `tests/card-preview.html` (serve the folder with
`python -m http.server` and open the page, `?lang=de` switches the language).

Screenshots go into [images/](images/README.md).

## See Also

- [Card documentation](docs/card.md)
- [Changelog](CHANGELOG.md)
- [TankPuls API](https://api.tankpuls.de/docs)
- [InfraNode fuel price API](https://infranode.dev/daten/spritpreise-api/)
- [Tankerkönig](https://www.tankerkoenig.de)
- [Open Charge Map API](https://openchargemap.io/develop/api)
