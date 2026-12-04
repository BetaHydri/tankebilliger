# Automation examples

English | [Deutsch](examples.de.md)

Ready-made automations for the sensors of the integration. Back to the
[documentation overview](README.md).

## Contents

- [Before you start](#before-you-start)
- [Alert when the price drops below a limit](#alert-when-the-price-drops-below-a-limit)
- [Morning price summary](#morning-price-summary)
- [A favourite station opens](#a-favourite-station-opens)
- [Prices after crossing a border](#prices-after-crossing-a-border)
- [Low fuel and a cheap station nearby](#low-fuel-and-a-cheap-station-nearby)
- [Low battery and a charging station nearby](#low-battery-and-a-charging-station-nearby)

## Before you start

- Adjust the entity IDs to your installation. You find the exact ID in the
  entity settings, see [Entities](entities.md).
- Replace `notify.notify` with your own service, for example
  `notify.mobile_app_my_phone`. The `url` field in the examples opens a link
  when you tap the notification in the Home Assistant app.
- A `numeric_state` trigger fires once when the value crosses the limit, not
  on every update, so you do not get a message every few minutes. A sensor
  that is unknown or unavailable never triggers.
- The "nearby" and "charging stations nearby" sensors only exist when you
  have chosen a tracker, see [Nearby search](nearby-search.md).

## Alert when the price drops below a limit

Create the limit as a helper: **Settings**, **Devices & services**,
**Helpers**, **Create helper**, **Number**, name it `Diesel limit` (this
gives `input_number.diesel_limit`). You can then change the limit on a
dashboard without editing the automation.

```yaml
alias: Diesel below my limit
mode: single
triggers:
  - trigger: numeric_state
    entity_id: sensor.home_cheapest_diesel
    below: input_number.diesel_limit
actions:
  - action: notify.notify
    data:
      title: Diesel is cheap
      message: >-
        {{ states('sensor.home_cheapest_diesel') }} €/L at
        {{ state_attr('sensor.home_cheapest_diesel', 'station') }},
        {{ state_attr('sensor.home_cheapest_diesel', 'address') }}
      data:
        url: >-
          https://www.google.com/maps/dir/?api=1&destination={{
          state_attr('sensor.home_cheapest_diesel', 'station_latitude') }},{{
          state_attr('sensor.home_cheapest_diesel', 'station_longitude') }}
```

## Morning price summary

A message on working days with the cheapest price and how far it is below the
average.

```yaml
alias: Fuel price in the morning
mode: single
triggers:
  - trigger: time
    at: "06:30:00"
conditions:
  - condition: time
    weekday: [mon, tue, wed, thu, fri]
  - condition: not
    conditions:
      - condition: state
        entity_id: sensor.home_cheapest_super_e10
        state: [unavailable, unknown]
actions:
  - action: notify.notify
    data:
      title: Super E10 today
      message: >-
        {{ states('sensor.home_cheapest_super_e10') }} €/L at
        {{ state_attr('sensor.home_cheapest_super_e10', 'station') }}
        ({{ state_attr('sensor.home_cheapest_super_e10', 'distance_km') }} km),
        average {{ states('sensor.home_average_super_e10') }} €/L.
```

## A favourite station opens

Every tracked station has an **Open** binary sensor.

```yaml
alias: Favourite station is open
mode: single
triggers:
  - trigger: state
    entity_id: binary_sensor.aral_riehler_strasse_open
    to: "on"
actions:
  - action: notify.notify
    data:
      message: >-
        {{ state_attr('sensor.aral_riehler_strasse_diesel', 'station') }}
        is open, diesel {{ states('sensor.aral_riehler_strasse_diesel') }} €/L.
```

## Prices after crossing a border

With a tracker the nearby search uses the price source of the country the
tracker is in. The `roaming` attribute turns `true` as soon as the tracker is
outside the country of the entry.

```yaml
alias: Fuel prices abroad
mode: single
triggers:
  - trigger: state
    entity_id: sensor.home_cheapest_diesel_nearby
    attribute: roaming
    to: true
actions:
  - action: notify.notify
    data:
      title: >-
        Diesel in {{ state_attr('sensor.home_cheapest_diesel_nearby',
        'country') }}
      message: >-
        {{ states('sensor.home_cheapest_diesel_nearby') }}
        {{ state_attr('sensor.home_cheapest_diesel_nearby',
        'unit_of_measurement') }} at
        {{ state_attr('sensor.home_cheapest_diesel_nearby', 'station') }},
        {{ state_attr('sensor.home_cheapest_diesel_nearby',
        'distance_km') }} km away.
```

## Low fuel and a cheap station nearby

The fuel level sensor comes from your vehicle integration, the name below is
an example.

```yaml
alias: Low fuel, cheapest station nearby
mode: single
triggers:
  - trigger: numeric_state
    entity_id: sensor.my_car_fuel_level
    below: 25
conditions:
  - condition: not
    conditions:
      - condition: state
        entity_id: sensor.home_cheapest_diesel_nearby
        state: [unavailable, unknown]
actions:
  - action: notify.notify
    data:
      title: Fuel is getting low
      message: >-
        Cheapest nearby: {{ state_attr('sensor.home_cheapest_diesel_nearby',
        'station') }}, {{ states('sensor.home_cheapest_diesel_nearby') }}
        {{ state_attr('sensor.home_cheapest_diesel_nearby',
        'unit_of_measurement') }},
        {{ state_attr('sensor.home_cheapest_diesel_nearby',
        'distance_km') }} km.
```

## Low battery and a charging station nearby

Needs [charging stations](charging-stations.md) switched on. The battery
sensor comes from your vehicle integration.

```yaml
alias: Low battery, charging station nearby
mode: single
triggers:
  - trigger: numeric_state
    entity_id: sensor.my_car_battery_level
    below: 20
conditions:
  - condition: numeric_state
    entity_id: sensor.home_charging_stations_nearby
    above: 0
actions:
  - action: notify.notify
    data:
      title: Battery is getting low
      message: >-
        {{ states('sensor.home_charging_stations_nearby') }} charging sites
        nearby, the nearest
        {{ state_attr('sensor.home_charging_stations_nearby',
        'nearest_distance_km') }} km away, up to
        {{ state_attr('sensor.home_charging_stations_nearby',
        'max_power_kw') }} kW.
```
