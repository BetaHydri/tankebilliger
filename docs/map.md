# Prices on the map

English | [Deutsch](map.de.md)

Show the price markers on the Home Assistant map card and in the map dialog of
the dashboard card. Back to the [documentation overview](README.md).

The integration creates map markers (see [Entities](entities.md)) that show
the price as a badge. Add them to a **Map** card with the source
`tankebilliger`:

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

![Map dialog with price markers](../images/map-markers-en.png)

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

More tips in [card.md](card.md#prices-on-the-home-assistant-map).
