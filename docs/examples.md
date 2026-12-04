# Examples

English | [Deutsch](examples.de.md)

Ready-made automations. Back to the [documentation overview](README.md).

## Notification when diesel is cheap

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
