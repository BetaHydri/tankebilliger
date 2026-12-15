# Charging stations (optional)

English | [Deutsch](charging-stations.de.md)

Public charging stations for electric cars around the tracker. Back to the
[documentation overview](README.md).

## Contents

- [Sources](#sources)
- [The key is optional](#the-key-is-optional)
- [How to get the optional API key](#how-to-get-the-optional-api-key)
- [How to get the optional NOBIL key (Nordic countries)](#how-to-get-the-optional-nobil-key-nordic-countries)
- [Switch it on](#switch-it-on)
- [What you get](#what-you-get)
- [Good to know](#good-to-know)

## Sources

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

![Card with fuel prices and charging stations](../images/card-chargers-en.png)

## The key is optional

Charging stations are **off by default**. When you switch on **Show charging
stations** they work right away, without any account or key. The free Open
Charge Map key only adds more sites. Leave the field empty if you do not want
it.

## How to get the optional API key

1. Open
   [openchargemap.org/profile/applications](https://openchargemap.org/profile/applications)
   and sign in. A free account is enough, you can register there.
2. Under **My API Keys** click **Register an Application**.
3. Fill in the form (the name is up to you, for example *Home Assistant*) and
   save.
4. The new key appears in the list in the column **API Key**. Copy it.

![Open Charge Map: My API Keys with the Register an Application button](../images/ocm-api-keys.png)

## How to get the optional NOBIL key (Nordic countries)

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

## Switch it on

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

## What you get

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
  fast chargers only. `charger_types` only lists sites with at least one
  connector of the given types, for example `CCS` and `Type 2`, see
  [Connector types](card.md#connector-types).

## Good to know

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
