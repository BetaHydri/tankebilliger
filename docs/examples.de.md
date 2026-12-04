# Beispiele

[English](examples.md) | Deutsch

Fertige Automatisierungen. Zurück zur
[Dokumentationsübersicht](README.de.md).

## Benachrichtigung, wenn Diesel günstig ist

```yaml
alias: Diesel unter 1,90 Euro
mode: single
triggers:
  - trigger: numeric_state
    entity_id: sensor.zuhause_gunstigster_diesel
    below: 1.90
actions:
  - action: notify.notify
    data:
      title: Diesel ist günstig
      message: >-
        {{ states('sensor.zuhause_gunstigster_diesel') }} €/L bei
        {{ state_attr('sensor.zuhause_gunstigster_diesel', 'station') }},
        {{ state_attr('sensor.zuhause_gunstigster_diesel', 'address') }}
```

Passe die Entitäts-IDs an deine Installation an.
