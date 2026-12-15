# TankeBilliger mit EV Ladestationen

English | [Deutsch](README.de.md)

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=BetaHydri&repository=tankebilliger&category=integration)
[![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=tankebilliger)

Current fuel prices for Germany and seven more European countries directly in
Home Assistant. The integration shows the cheapest station near you, the
average price and the prices of your favourite stations. It includes a
ready-made dashboard card and works with the built-in map card. Optional:
charging stations for electric cars.

![TankeBilliger card](images/card-pylon-en.png)

## Highlights

- **Nearby search around a tracker:** pick your car or phone and a radius. The
  cheapest stations around its current position are searched live, **also in
  other countries**. Ideal for a motorhome trip.
  [More](docs/nearby-search.md)
- **Eight countries:** Germany plus France, Austria, Italy, Portugal, Spain,
  Croatia and Denmark from their official price registers, without any key.
  [More](docs/countries.md)
- **Charging stations (optional):** power in kW and connector types around the
  tracker, filterable by power and connector type, from OpenStreetMap and the
  Bundesnetzagentur without a key, plus optional Open Charge Map and NOBIL
  (Nordic countries) keys.
  [More](docs/charging-stations.md)
- **Per fuel type:** cheapest price with name, address and distance, plus the
  average price. Any combination of Super E5, E10 and Diesel, plus Super 98,
  Super 100, premium diesel, HVO and LPG in Germany (from Mehr-Tanken, not
  MTS-K) and more fuels abroad.
- **Favourite stations**, each as its own device with prices and opening
  status, and several entries, for example "Home" and "Work".
- **Dashboard card** in a dark price pylon style or a plain style, and price
  markers on the built-in **map card**. [More](docs/card.md)
- German and English user interface and documentation.

## Quick start

1. **HACS:** click the first button above, or add
   `https://github.com/BetaHydri/tankebilliger` as a custom repository of the
   category **Integration**, download **TankeBilliger** and restart Home
   Assistant. Home Assistant 2025.1 or newer is required.
2. **Add it:** click the second button above, or go to **Settings**,
   **Devices & services**, **Add integration**, **TankeBilliger**.
3. **Choose the source:** **TankPuls** (location and radius), **InfraNode**
   (city) or **Tankerkönig** (needs a free key) for Germany, **Other European
   countries** for the rest. Everything except Tankerkönig works without a
   registration or an API key; see [API keys](docs/api-keys.md) for what a key
   adds.
4. **Add the card:** **Edit dashboard**, **Add card**, **TankeBilliger**.

Details: [Installation and setup](docs/setup.md).

## Countries

| | |
| --- | --- |
| Germany | TankPuls or InfraNode without a key, Tankerkönig with a free key (all MTS-K) |
| France, Austria, Italy, Portugal, Spain, Croatia, Denmark | Official price registers, no key |
| Sweden, Norway, Finland | No fuel prices (no open source), charging stations via NOBIL |

Fuel types, freshness and limits per country:
[Countries and data sources](docs/countries.md).

## News

- **0.9.5:** optional NOBIL key for charging stations in Norway, Sweden and
  Finland.
- **0.9.4:** Spain works again (fallback to Gasolina hoy), and the Go'on
  option is gone.
- **0.9.0:** the nearby search follows you abroad and uses the price source of
  the country the tracker is in.

More in [News](docs/news.md) and in the [changelog](CHANGELOG.md).

## Documentation

| Topic | What it covers |
| --- | --- |
| [Installation and setup](docs/setup.md) | HACS, adding the integration, fields, options, favourite stations |
| [Countries and data sources](docs/countries.md) | Sources, fuel types, freshness, limits |
| [API keys: without and with](docs/api-keys.md) | What works without a key, what a key adds, how to get the Tankerkönig key |
| [Nearby search around a tracker](docs/nearby-search.md) | Follow a vehicle, also abroad, motorhome example |
| [Charging stations](docs/charging-stations.md) | Sources, optional keys (Open Charge Map, NOBIL), card section |
| [Entities](docs/entities.md) | Sensors, attributes and map markers |
| [Dashboard card](docs/card.md) | All card options, examples, screenshots |
| [Prices on the map](docs/map.md) | Map card and the map dialog of the card |
| [Automation examples](docs/examples.md) | Price alert, morning summary, abroad, low fuel or battery |
| [FAQ and troubleshooting](docs/faq.md) | Common questions, error messages |
| [Data, license and terms of use](docs/data-license.md) | Sources, licenses, terms |
| [Development](docs/development.md) | Tests, smoke tests, card preview |

## Data and license

Prices come from the Markttransparenzstelle für Kraftstoffe (MTS-K) via
[Tankerkönig](https://www.tankerkoenig.de) (CC BY 4.0) and from the official
registers of the other countries. The data is meant for private consumer
information. Details and the terms of each source:
[Data, license and terms of use](docs/data-license.md). This project is
licensed under the MIT license, see [LICENSE](LICENSE). It is an unofficial
project and not affiliated with the named services.
