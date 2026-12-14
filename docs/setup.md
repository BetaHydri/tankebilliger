# Installation and setup

English | [Deutsch](setup.de.md)

How to install TankeBilliger, add it to Home Assistant and change its options.
Back to the [documentation overview](README.md).

## Contents

- [Installation](#installation)
- [Setup](#setup)
- [Changing options later](#changing-options-later)
- [Tracking favourite stations](#tracking-favourite-stations)

## Installation

### With HACS (custom repository)

The quickest way: click the first button at the top of the
[main page](../README.md). It opens the repository in the HACS of your Home
Assistant. Or do it by hand:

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

Click the second button at the top of the [main page](../README.md) to start
the setup directly. Or do it by hand in the user interface:

1. **Settings**, **Devices & services**, **Add integration**.
2. Search for **TankeBilliger**.
3. Choose the data source: **TankPuls**, **Tankerkönig** (needs a free key),
   **InfraNode** or **Other European countries**. Which source needs a key and
   what a key adds is explained on the [API keys](api-keys.md) page.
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
| Fuel types | One or more types. Each type gets its own sensors. At least one is required. Super 98, Super 100, premium diesel, HVO and LPG come from Mehr-Tanken, see the [FAQ](faq.md#can-i-see-super-plus-premium-diesel-lpg-or-cng). |
| Update interval | Minutes between requests (5 to 120, default 10). |

<!-- screenshot: images/config-flow-tankpuls.png (TankPuls form) -->

### Fields for Tankerkönig

The same fields as for TankPuls (the radius is at most 25 km), plus:

| Field | Meaning |
| --- | --- |
| Tankerkönig API key | Required. The free personal key from Tankerkönig. See [how to get the key](api-keys.md#how-to-get-the-tankerkönig-key). The key is checked when you submit. |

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

   ![Choose the data source](../images/integration-add.png)

2. Choose the country.

   ![Choose the country](../images/integration-region-add.png)

3. Give the entry a name, search for a city or move the marker on the map to
   the centre of the search area, and set the radius and the fuel types. The
   location must be in the chosen country.

   ![Name, location and radius](../images/integration-region-config.png)

4. The stations of this area appear with their prices on the map card, here
   around Lisbon.

   ![Price markers in Portugal](../images/integration-euregion-map.png)

5. A new entry only has its fuel types and the radius. Everything else, such
   as the tracker, is still empty and optional, see
   [Changing options later](#changing-options-later).

This entry is a **fixed** search area, like your home. You only need one per
place you want to watch all the time. To follow a vehicle or a person instead,
choose a tracker in the options, see
[Nearby search around a tracker](nearby-search.md). That search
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

![Options of a new entry](../images/integration-configuration.png)

You can change:

| Option | Meaning |
| --- | --- |
| Fuel types | Add or remove types. |
| Search radius | TankPuls and other countries. |
| Update interval | Minutes between requests. |
| Stations on the map | Number of cheapest stations shown as markers (0 = off, default 10). |
| Tracker for the nearby search | Optional. A device tracker or person. Switches the [nearby search](nearby-search.md) on. |
| Nearby search radius | Radius around the tracker in km (1 to 25, default 5). |
| Additional fuel types abroad | Optional. Fuels that are also searched around the tracker wherever the source of its country lists them, for example HVO or premium diesel. See [Fuel types abroad](nearby-search.md#how-it-behaves). |
| Show charging stations | Optional, off by default. Shows [charging stations](charging-stations.md) around the tracker. Needs the tracker, no key. |
| Tankerkönig API key | Required for entries of the type Tankerkönig, optional for the others. With a key, Tankerkönig stands in when TankPuls does not answer. See [how to get the key](api-keys.md#how-to-get-the-tankerkönig-key). The key is checked when you save. |
| TankPuls API key | Optional. TankPuls blocked anonymous access, so Mehr-Tanken stands in meanwhile, see the [FAQ](faq.md#why-does-the-attribution-say-mehr-tanken-for-the-main-fuels). With a key from TankPuls the integration uses TankPuls again. The key is checked when you save. |
| Open Charge Map API key | Optional, adds more sites. See [how to get the key](charging-stations.md#how-to-get-the-optional-api-key). |
| NOBIL API key | Optional, adds the official Nordic register. See [how to get the NOBIL key](charging-stations.md#how-to-get-the-optional-nobil-key-nordic-countries). |
| Tracked stations | Choose individual stations of the area. |

The entry reloads automatically after saving.

<!-- screenshot: images/options.png (options dialog) -->

## Tracking favourite stations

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
