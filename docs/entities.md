# Entities

English | [Deutsch](entities.de.md)

Sensors, binary sensors and map markers the integration creates. Back to the
[documentation overview](README.md).

Names depend on the language. Entity IDs are built from the name of the entry
and the sensor name, for example `sensor.home_cheapest_super_e10`. You find the
exact ID in the entity settings.

## Device "name of the entry"

| Sensor | Value | Attributes |
| --- | --- | --- |
| Cheapest *type* | Lowest price in €/L among the open stations | `fuel`, `station`, `brand`, `address`, `distance_km`, `station_id`, `station_latitude`, `station_longitude`, `open_24h`, `opening_hours`, `price_since`, `average`, `median`, `stations` |
| Average *type* | Mean in €/L among the open stations | `fuel`, `median`, `stations` (number of stations considered) |
| Open stations | Number of currently open stations (diagnostic) | `total_stations`, `retrieved_at` |
| Cheapest *type* nearby | Lowest price around the tracker, in the currency of the country the tracker is in (€/L, DKK/L; only with a tracker, see [nearby search](nearby-search.md)) | `fuel`, `tracker`, `tracker_name`, `tracker_located`, `radius_km`, `country`, `home_country`, `roaming`, `station`, `address`, `distance_km`, `average`, `stations`, `nearby_stations` |
| Charging stations nearby | Number of charging sites around the tracker (only with [charging stations](charging-stations.md) switched on) | `chargers`, `tracker`, `tracker_name`, `tracker_located`, `radius_km`, `nearest_distance_km`, `max_power_kw` |

Closed stations are not part of Cheapest and Average. If there is no open
station with a price the value is **unknown**.

## Device "station name" (per tracked station)

| Entity | Value | Attributes |
| --- | --- | --- |
| Sensor *type* | Price in €/L | `fuel`, `station`, `brand`, `station_id`, `address`, `distance_km`, `latitude`, `longitude`, `is_open`, `open_24h`, `opening_hours`, `price_since` |
| Binary sensor Open | on when the station is open | |

If a station reports no price for a type, the matching sensor is
**unavailable**.

## Map markers (`geo_location`)

For the cheapest stations (number set by **Stations on the map**) and for all
tracked stations the integration creates a `geo_location` entity per selected
fuel type. With a tracker for the
[nearby search](nearby-search.md) the cheapest stations around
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

See [Prices on the map](map.md) for how to show the markers.
