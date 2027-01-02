# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/).

## [0.13.2] - 2027-01-02

### Fixed

- Home Assistant no longer warns about the deprecated `via_device` of the station
  devices, or about how devices of removed stations are deleted. Both would have
  stopped working in Home Assistant 2027.8. Older versions keep working.

## [0.13.1] - 2026-12-26

### Fixed

- The price lists of Portugal and Denmark were parsed on the event loop, which
  reads time zone data from disk and holds up the rest of Home Assistant. They
  are now parsed in a thread, as is the plausibility check of all country
  lists.

### Security

- The detail panel of a charging site escapes the number of charging points,
  and only whole numbers are taken over from Open Charge Map.

## [0.13.0] - 2026-12-14

### Added

- Card option **`charger_types`** (issue #1): the charging section only lists
  sites that have at least one connector of a wanted type, for example
  `CCS` and `Type 2`. The check ignores case, and an empty list switches the
  filter off. The card compares the kind of the connector, because the sources
  name them differently: `CCS` also matches "CCS (Type 2)", "CCS/Combo" and
  "Combo", while `Type 2` does not match a CCS connector. `CHAdeMO`, `Type 1`,
  `Tesla` and `Schuko` are known as well, any other word is searched as text.
  It works together with `charger_min_power`, and the card editor has a field
  for it. When the filter hides every site, the card says so.

## [0.12.1] - 2026-12-14

### Fixed

- With Tankerkönig as the source, the "24/7" mark of the stations was gone.
  Tankerkönig lists opening hours for only about half of the stations (48 of 93
  around Munich) and has no 24 hour flag. Stations without hours are now
  checked against Mehr-Tanken, which marks the 24 hour stations (one cached
  extra request per update, never used for prices). A failure of Mehr-Tanken
  leaves the stations as they are.
- A rejected Tankerkönig key was hidden when it stood in for TankPuls, the
  prices silently came from Mehr-Tanken. The log now says once that the key
  was rejected.

### Documentation

- The API keys page and the news no longer say that most stations have
  opening hours with Tankerkönig. It is about half of them.

## [0.12.0] - 2026-12-14

### Added

- **Tankerkönig** as a data source for Germany, with a free personal API key.
  Choose **Tankerkönig** when you add the integration, or enter the key in the
  options of an existing entry. One request returns the stations with all
  fuels, the open status and, for most stations, opening hours. Tracked
  stations outside the search radius are fetched by id. While Tankerkönig is
  rate limited or down, Mehr-Tanken stands in; a rejected key is shown as an
  error. The key is sent as a query parameter, so error messages hide it.
- The option **Tankerkönig API key** also works for TankPuls, InfraNode and
  country entries: with a key, Tankerkönig stands in for TankPuls before
  Mehr-Tanken, in the main search, the nearby search and when you travel in
  Germany. Tracked stations outside the radius are then available again.
- Documentation page **API keys** (English and German): what works without a
  key, what a key adds, an overview by country, and how to request the
  Tankerkönig key at onboarding.tankerkoenig.de.

### Changed

- Time stamps with a `T` separator and a short offset (`+01`) are converted
  to ISO 8601 as well.

## [0.11.1] - 2026-12-14

### Fixed

- 0.11.0 broke the setup of every TankPuls entry with "'float' object has
  no attribute 'strip'": the new API key was passed in the place of the
  search radius. The entry loads again and the stand-in for TankPuls works.

## [0.11.0] - 2026-12-14

### Added

- Mehr-Tanken stands in for TankPuls. TankPuls now answers every anonymous
  request with HTTP 403 (not a `limit` problem; the API documentation moved
  behind a login). While TankPuls fails (403, 429, unreachable or an
  unreadable answer), TankPuls entries, the nearby search and roaming in
  Germany take E5, E10 and diesel from Mehr-Tanken: only MTS-K stations and
  MTS-K prices, with the MTS-K id and the report time. The prices are asked
  fresh at each update, the attribution names Mehr-Tanken, and TankPuls is
  tried again every 15 minutes. The log says so once when the switch
  happens and when TankPuls is back.
- Option **TankPuls API key**, sent to TankPuls as `Authorization: Bearer`
  and `X-API-Key` (TankPuls has not published the scheme, so this is
  untested against a real key). The key is checked directly against TankPuls
  when saving, without the stand-in.

### Known limitations

- While the stand-in is active, tracked stations outside the search radius
  are not available, and stations have no opening hours (only open or closed)
  and carry the brand as their name.

## [0.10.8] - 2026-12-14

### Fixed

- TankPuls: the search asked for up to 500 stations, and TankPuls now
  rejects every `limit` above 100 with HTTP 400. The setup failed with
  "Bad Request" and kept retrying. The search now asks for 100, the
  maximum TankPuls accepts. TankPuls returns the nearest stations first, so
  in very dense areas only the 100 nearest stations per fuel are listed.

## [0.10.7] - 2026-12-08

### Fixed

- Nearby search after a start: when the tracker has no position yet or the
  sources are not reachable, the first lookup is retried every 30 seconds
  (for up to 10 minutes) until it succeeds. Before, the nearby stations and
  map markers could stay empty until the next update interval or until the
  tracker moved.

## [0.10.6] - 2026-12-08

### Fixed

- Map markers (stations and charging sites) that drop out of the nearby
  search while you travel are now removed from the entity registry. Before,
  every marker stayed behind as a "no longer provided" entity. Leftovers from
  earlier runs are removed once after the first nearby lookup. Markers you
  disabled yourself are kept.

## [0.10.5] - 2026-12-08

### Changed

- Card: when a nearby or charging sensor has no tracker data (unavailable
  sensor or no tracker in the options), the section says so instead of "No
  open station with a price within the radius".

## [0.10.4] - 2026-12-08

### Fixed

- A TankPuls station is only shown as closed when TankPuls reports it as
  closed. Stations without opening hours or without MTS-K prices are no longer
  treated as closed and are no longer dropped from the cheapest, average and
  nearby results.
- Super 98, Super 100, premium diesel, HVO and LPG prices are now matched to
  more stations: Mehr-Tanken and the MTS-K sometimes place a station a few
  hundred metres apart, so a station with the same postcode within 450 m is
  paired as well.

### Added

- Stations that Mehr-Tanken lists in the search radius but that have no MTS-K
  price (for example LPG-only stations) now appear for the extra fuel types.

## [0.10.3] - 2026-12-08

### Fixed

- Station names, brands, streets and cities no longer show HTML entities such
  as `&amp;` (for example "OIL! tank &amp; go").

## [0.10.2] - 2026-12-08

### Fixed

- Card map: switching the fuel type in the map dialog no longer jumps to the
  home area when the opened station has no marker for that fuel. The map stays
  around the opened station: markers of the chosen fuel within 10 km stay in
  view, otherwise the map stays on the tracker (or the home zone, if you
  opened a station there).

### Changed

- Nearby search: the extra German fuels (Mehr-Tanken) are asked for at most
  every 5 minutes while the tracker moves, which keeps the number of requests
  low. About 3 minutes after the tracker stopped, one more lookup with fresh
  prices follows.

## [0.10.1] - 2026-12-08

### Changed

- The README names the extra fuel types for Germany and their source.

## [0.10.0] - 2026-12-08

### Added

- Germany: the fuel types **Super 98** (Super Plus), **Super 100**,
  **Premium diesel**, **HVO** and **LPG** for TankPuls and InfraNode entries,
  the nearby search and tracked stations, also outside the search radius. They
  come from the key-free web API of Mehr-Tanken because the MTS-K only knows
  E5, E10 and diesel. A source is only queried when one of these fuels is
  selected. Prices not reported for more than 7 days are hidden, and the
  attribution names the extra source.
- New fuel type **Super 100** (Ultimate 102, V-Power Racing, Super 100).

## [0.9.6] - 2026-12-06

### Added

- The nearby section of the card can be sorted by price or by distance.
  Buttons in the section switch the order, the card option `nearby_sort`
  sets the start order. The sensor "Cheapest type nearby" has a new
  attribute `nearby_stations_by_distance` with the five nearest stations, so
  the distance order shows the nearest stations and not only the nearest of
  the five cheapest.

## [0.9.5] - 2026-12-04

### Added

- Optional charging source NOBIL (Enova), the official register of Norway,
  Sweden and Finland, with power per connector and CC BY 4.0 data. It is used
  when you enter a **NOBIL API key** in the options and the tracker is in the
  Nordic region. The README explains how to ask for the free key at
  info.nobil.no/api. The source was written from the published API
  description and is tested offline only; if NOBIL answers unexpectedly it is
  skipped and the log names the problem. The key is never written to the log.

## [0.9.4] - 2026-12-04

### Added

- Spain falls back to the free Gasolina hoy API (preciosgasolina.es, CC BY 4.0,
  with the data of the ministry) while the service of the Ministerio para la
  Transición Ecológica is not available. The service answered with HTTP 503
  for days. The fallback delivers Super 95 (as E5), Super 98, diesel, premium
  diesel and LPG with the time of each price, but no E10 and no E85. The
  source is named in the attribution while the fallback is in use.

### Removed

- The option **Go'on API key** is no longer offered. The Go'on server rejects
  every key with `invalid_key`, including a key it sent out itself. The
  Danish prices of OK, Shell and OIL! are not affected.

## [0.9.3] - 2026-12-04

### Changed

- The same location can now be added several times as long as the entries
  have different names, so every person in a household can have an entry
  with their own tracker. Before, a location could only be added once.
  Existing entries are not affected.

### Documentation

- New example with screenshots for adding a fixed search area in another
  country, and a section for several people with their own vehicle.

## [0.9.2] - 2026-12-03

### Added

- The sensors **Cheapest *type*** and **Cheapest *type* nearby** have a new
  attribute `source_date`. For Italy it holds the date of the daily price file
  (`Estrazione del`), for Croatia the change time of the file on the server.
  Both sources deliver no usable time per price. It is empty for the other
  sources.

### Notes

- Live check of all sources: Germany, France, Portugal and Denmark deliver
  prices with times of today, Italy the file of the previous day. Austria and
  Croatia deliver no times, and the Spanish service could not be reached.

## [0.9.1] - 2026-12-03

### Fixed

- The integration loaded slowly with a tracker, because the setup waited for
  the nearby and charging station lookups. With slow OpenStreetMap servers
  that took minutes, and all sensors were unavailable meanwhile. The setup now
  only loads the stations of the search area; the nearby search and the
  charging stations follow in the background right after.
- The option **Tracked stations** showed only IDs and an empty list while the
  integration was reloading, for example right after saving the options. The
  station names of the last update are now remembered across a reload.

## [0.9.0] - 2026-12-03

### Added

- The nearby search follows the tracker into other countries. It detects the
  country from the position of the tracker and asks the price source of that
  country (Germany, France, Austria, Italy, Portugal, Spain, Croatia,
  Denmark). A German entry now shows Danish prices in Denmark without an extra
  entry. Near a border the entry's own country is asked first and the
  neighbouring country is tried when it has no station in the radius. A
  country without a source, such as Sweden, shows no stations.
- Prices and unit of the nearby sensors follow the country, for example DKK/L
  in Denmark. The new attributes `country`, `home_country` and `roaming` tell
  where the prices come from. The card title names the country and the unit
  abroad.
- New option **Additional fuel types abroad**. These fuels, for example HVO or
  premium diesel, are also searched in the nearby search wherever the source
  of the current country lists them, and get their own nearby sensors and map
  markers.
- The selected fuel types are mapped to those of the country. Super E5, Super
  E10 and Super 95 stand in for each other, so E10 shows the Super 95 price
  in Denmark. Fuels a country does not list are skipped.
- The Go'on API key option is available for every entry and is used when the
  tracker is in Denmark.

### Changed

- The sensors **Cheapest *type* nearby** no longer have a state class and so
  no long-term statistics, because their unit changes with the country. Home
  Assistant may show a one-time repair notice for existing sensors.
- The nearby search of an InfraNode entry in Germany now uses TankPuls, as
  InfraNode only knows its own city.

### Fixed

- A charging source that failed no longer shows its last result from a
  different place. The last result is only kept while the tracker is within
  2 km of where it was fetched, so charging sites from the previous location
  do not appear after a long drive.

## [0.8.2] - 2026-12-03

### Fixed

- The hassfest check failed because the country names in the translations
  used upper-case keys such as `AT`. The keys are now lower case (`at`). The
  country list in the setup looks the same, and existing entries are not
  affected.

## [0.8.1] - 2026-12-03

### Fixed

- Obvious entry errors in the country price files no longer show up as the
  cheapest price. A price below half or above twice the national median of its
  fuel is ignored. In the Italian file, for example, premium diesel and HVO
  stations listed a price of exactly 1.000 per litre.

### Notes

- All country sources except Spain were tested along a route of cities, coast,
  mountain and rural areas with the nearby search. The Spanish ministry
  service answered with HTTP 503 during the whole test, so Spain is still not
  checked against live data. Its parser is covered by a test with the
  documented record format.

## [0.8.0] - 2026-12-03

### Added

- Seven more countries from their official price sources: France, Austria,
  Italy, Portugal, Spain, Croatia and Denmark. Choose **Other European
  countries** when you add the integration, then the country and the location.
  No registration is needed.
- New fuel types where a source lists them: Super 95, Super 98, premium
  diesel, HVO (Italy only), LPG and E85. CNG is left out because it is priced
  per kilogram.
- Denmark: prices from OK, Shell and OIL!, plus Go'on with an optional free
  API key in the options. Q8, F24, Circle K and INGO publish no coordinates and
  are not included.
- Prices keep the unit of the country. Denmark uses DKK per litre, and the
  card, the map markers and the sensors follow it.

### Changed

- When a country source fails, the last data stays available for up to 6
  hours instead of making the sensors unavailable. A failing Danish chain is
  skipped while the others keep working, and the Italian station list is
  reused when it cannot be refreshed.
- Data that cannot be read is treated like an unreachable source, so the
  integration keeps loading and retries. The optional nearby search and the
  charging stations can no longer break the main update.

### Notes

- The country sources do not say whether a station is open. A station with a
  price counts as open.
- The Spanish source could not be tested against the live service.
- Sweden, Norway and Finland are not included, because there is no official
  open price source.

## [0.7.2] - 2026-12-03

### Changed

- The Bundesnetzagentur register now ranks before OpenStreetMap when the
  same charging site comes from both, because it lists the power per
  connector. OpenStreetMap only adds what is missing, such as the street, the
  site name or cost and access.

## [0.7.1] - 2026-12-03

### Fixed

- When the same charging site comes from several sources, the first source
  now keeps its power and connectors. Before, the source with the higher
  power replaced the connector list of the other. A later source only fills
  in the power data when the first one lists none.

## [0.7.0] - 2026-12-03

### Added

- Card: the map of a charging site has AC + DC, DC and AC buttons, like the
  fuel buttons. They filter the charging markers by the connector current in
  the data and only show up when both AC and DC connectors are listed.

## [0.6.0] - 2026-12-03

### Changed

- Card: a charging site with AC and DC connectors now shows both powers, for
  example "150 kW DC" and "22 kW AC", in the list and in the details panel.
  The details panel also names AC or DC for every connector line.
- AC or DC is only shown when the source says so. The Bundesnetzagentur type
  must start with AC or DC, otherwise it stays empty instead of being
  guessed as AC. The same goes for unknown OpenStreetMap socket types.

## [0.5.9] - 2026-12-03

### Fixed

- Charging stations from the Bundesnetzagentur showed the total power of the
  whole charging device as the power of a point (for example 44 kW AC for
  four points of 11 kW). The power is now only the one listed for the
  connectors, as in the register.
- Card: AC or DC next to the power is taken from the connector that has this
  power, not from any connector of the site.

## [0.5.8] - 2026-12-03

### Fixed

- Card: the highlight in the map dialog works with the new map of Home
  Assistant 2026.11, which no longer uses Leaflet. The selected station is
  now marked as selected in the map itself, so it is not hidden in a marker
  group, and it gets a clear orange ring.

## [0.5.7] - 2026-12-03

### Fixed

- Card: the highlight in the map dialog was not visible. The ring is now
  its own map layer at the position of the station, so it no longer depends
  on the marker elements of the Home Assistant map. It is also shown with
  **Show all**.

## [0.5.6] - 2026-12-03

### Added

- Card: the station names in the nearby section are links as well (with
  `show_map_link`). They open the map dialog for exactly that station.

### Changed

- Card: the highlighted marker in the map dialog now has a clear orange
  ring with a white edge and a glow. It is also found by its position when
  the map does not tell the entity of a marker, and a click on a marker
  highlights that one.

## [0.5.5] - 2026-12-03

### Changed

- Card: when a station or charging site name opens the map dialog, its
  marker is now highlighted (larger, with a halo and drawn on top), so it is
  clear which one it is when several are close together.

## [0.5.4] - 2026-12-03

### Added

- Card: the name of a charging site in the list is a link (with
  `show_map_link`) that opens a map of the site, with all charging markers.

### Changed

- All twelve charging sites of the sensor get a map marker (was ten).

## [0.5.3] - 2026-12-03

### Added

- Card: a click on a marker in the map dialog now shows a details panel
  instead of the history dialog of Home Assistant. For a charging site it
  shows operator, address, distance, power (AC or DC), points, connectors,
  cost and access. For a station it shows all prices, address, distance,
  opening hours and since when the price is valid. Both have a navigation
  button.

## [0.5.2] - 2026-12-03

### Fixed
- Move the Open Charge Map URL into a description placeholder so that
  hassfest passes.

## [0.5.1] - 2026-12-03

### Changed

- Card: the markers in the map dialog (prices and charging stations) now grow
  when you zoom in. The map card of Home Assistant itself draws markers in a
  fixed size, this cannot be changed from the integration.

## [0.5.0] - 2026-12-03

### Added

- Charging stations also come from OpenStreetMap and the Bundesnetzagentur
  register (via InfraNode), both without a key. This adds the DC fast
  chargers that Open Charge Map often lacks. Open Charge Map stays optional.
- Card: the sections stations, nearby and charging can start collapsed
  (`stations_collapsed`, `nearby_collapsed`, `chargers_collapsed`).
- Card: `charger_min_power` hides slow chargers, `charger_count` goes up to
  10. The charging sensor now carries the 12 nearest sites.
- Card editor: help texts, and each list offers only the fitting sensors. A
  new card preselects the cheapest, nearby and charging sensors.

### Changed

- A charging source that is not reachable no longer affects the integration.
  It is logged once as a warning, its last data is kept, and the other
  sources keep working.

## [0.4.0] - 2026-12-03

### Added

- Add optional charging stations for electric cars around the tracker of the
  nearby search, from Open Charge Map. Switch them on with the new option
  "Show charging stations". A free Open Charge Map API key is only needed (and
  only checked) when the option is on; the README explains how to get it.
- Add the sensor "Charging stations nearby" with the attributes `chargers`,
  `tracker`, `radius_km`, `nearest_distance_km` and `max_power_kw`.
- Add blue map markers with the power for the closest charging sites.
- Add the card option `chargers` with a section for the charging sites, and
  `charger_count` (1 to 5, default 3).

### Notes

- There are no prices and no live availability for charging stations.
- The position of the tracker, rounded to about 100 metres, is sent to Open
  Charge Map together with the API key, but only while the option is on.

## [0.3.0] - 2026-12-03

### Added

- Add the nearby search around a tracker. Select a device tracker or a person
  (for example your car or phone) and a radius in the integration options. The
  integration searches the stations around the current position of the
  tracker. A new search starts when the tracker moved at least 1 km, at most
  every 2 minutes.
- Add the sensor "Cheapest *type* nearby" per fuel type with the attributes
  `nearby_stations`, `tracker`, `tracker_name`, `tracker_located`, `radius_km`,
  `average` and `stations`.
- Add map markers for the cheapest stations around the tracker.
- Add the card option `nearby` with a new section for the stations around the
  tracker, and `nearby_count` (1 to 5, default 3). The map dialog also shows
  the tracker.

### Notes

- With TankPuls the search runs directly around the tracker. InfraNode has no
  radius search, so only the stations of the chosen city are filtered.
- The position of the tracker is sent to TankPuls as the search centre,
  rounded to about 100 metres.

## [0.2.1] - 2026-12-03

### Changed

- Made the price trend arrows larger so they are easy to see on phones.
- Refreshed the documentation screenshots.

## [0.2.0] - 2026-12-03

### Added

- Show opening hours in the card: "Closes at 20:30", "Opens at 06:00" or
  "24/7". Add the attributes `opening_hours` and `open_24h` to the price
  sensors of the data source TankPuls. InfraNode does not provide opening
  hours. Switch off with the card option `show_hours`.
- Show a price trend arrow in the card: red up when the price rose, green down
  when it fell. The card compares the current price with the last different
  price in the Home Assistant recorder history (`trend_hours`, default 24).
  Switch off with the card option `show_trend`.

### Changed

- Let the station name wrap in the favourite station tiles.
- Refresh the card screenshots.

## [0.1.6] - 2026-12-03

### Added

- Add the card option `navigation_provider` (`auto`, `google`, `apple`). With
  the default `auto`, the navigation icon opens Apple Maps on an iPhone or
  iPad and Google Maps on all other devices. The option is also in the visual
  card editor.

## [0.1.5] - 2026-12-03

### Added

- Add the card option `show_navigation` (off by default). It shows a small
  navigation icon next to each station name that opens Google Maps with
  directions to the station, for example in the Maps app on a phone. The
  destination is the GPS position of the station, or the address if the
  station has no position. The option is also in the visual card editor.
- Add screenshots `card-navigation-en.png` and `card-navigation-de.png`.

## [0.1.4] - 2026-12-03

### Added

- Give the map marker entities a unique ID. You can now disable the markers of
  a fuel type you do not want on the map under **Settings**, **Devices &
  services**, **Entities**. The fuel buttons in the map dialog of the card
  then show only the fuel types that are still enabled.

## [0.1.3] - 2026-12-03

### Changed

- Remove the map position (`latitude`, `longitude`) from the **Cheapest**
  sensors. The cheapest station changes over time, and maps that draw movement
  paths connected the stations with lines. The position is now in the
  attributes `station_latitude` and `station_longitude`. The map markers are
  not affected.

## [0.1.2] - 2026-12-03

### Added

- Add map markers per station and fuel type (E5, E10, Diesel). Each marker
  entity has the attribute `fuel`.
- Add fuel buttons to the map dialog of the dashboard card to switch the fuel
  type.
- Add a map section with screenshot to the documentation (Cologne sample).

### Changed

- Replace the marker entities of 0.1.1, which showed only the first fuel type.
  The new entities are created after a restart.

## [0.1.1] - 2026-12-03

### Fixed

- Fix the import of the map marker platform (`GeolocationEvent`).
- Allow an empty card configuration in the visual editor.

## [0.1.0] - 2026-12-03

### Added

- Add the integration with the data sources TankPuls and InfraNode.
- Add sensors for the cheapest price and the average price per fuel type.
- Add favourite stations as devices with prices and opening status.
- Add the Lovelace card `custom:tankebilliger-card` in a dark price pylon style
  and a plain style.
- Add price badge map markers (`geo_location`) and a map dialog in the card.
- Add German and English user interface and documentation.

[0.1.3]: https://github.com/BetaHydri/tankebilliger/releases/tag/v0.1.3
[0.1.2]: https://github.com/BetaHydri/tankebilliger/releases/tag/v0.1.2
[0.1.1]: https://github.com/BetaHydri/tankebilliger/commit/dcecb6b
[0.1.0]: https://github.com/BetaHydri/tankebilliger/commit/6744280

