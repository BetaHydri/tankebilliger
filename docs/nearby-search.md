# Nearby search around a tracker

English | [Deutsch](nearby-search.de.md)

The search area follows your car or phone, also into other countries. Back to
the [documentation overview](README.md).

## Contents

- [Set it up](#set-it-up)
- [What you get](#what-you-get)
- [How it behaves](#how-it-behaves)
- [Travelling abroad (example: motorhome)](#travelling-abroad-example-motorhome)

Until now the search area was fixed. With the nearby search the centre is a
**device tracker or a person**, for example your car or your phone. The
integration looks for the cheapest stations within a radius around the current
position of the tracker, and the result moves along with you. Drive to another
city and the cheapest stations there appear, with live prices.

![Card with the nearby search](../images/card-nearby-en.png)

## Set it up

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

## What you get

- The sensor **Cheapest *type* nearby**. Its value is the lowest price around
  the tracker. The attributes `nearby_stations` (the five cheapest stations),
  `nearby_stations_by_distance` (the five nearest stations),
  `tracker`, `tracker_name`, `radius_km`, `average` and `stations` can be used
  in automations, for example to notify you of a cheap station on your way.
- Map markers for the cheapest stations around the tracker, in the same
  `tankebilliger` source as the other markers. The map dialog of the card also
  shows the tracker itself.
- The section appears in the card as **Near *name of the tracker*** with the
  radius. Buttons in the section switch the list between the cheapest and
  the nearest stations (default: option `nearby_sort` of the card).

## How it behaves

- **Dynamic:** when the tracker has moved at least 1 km, the stations around
  the new position are searched, at most once every 2 minutes, so a moving car
  does not flood the service. In addition the normal update interval applies.
  The extra fuels in Germany (Super 98, Super 100, premium diesel, HVO, LPG)
  are asked for at most every 5 minutes while you drive; stations without a
  known price for them wait for the next lookup. About 3 minutes after the
  tracker stopped, one more lookup with fresh prices follows.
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

## Travelling abroad (example: motorhome)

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
