# Automatisierungsbeispiele

[English](examples.md) | Deutsch

Fertige Automatisierungen für die Sensoren der Integration. Zurück zur
[Dokumentationsübersicht](README.de.md).

## Inhaltsverzeichnis

- [Vorab](#vorab)
- [Hinweis, wenn der Preis unter ein Limit fällt](#hinweis-wenn-der-preis-unter-ein-limit-fällt)
- [Preiszusammenfassung am Morgen](#preiszusammenfassung-am-morgen)
- [Eine Lieblingstankstelle öffnet](#eine-lieblingstankstelle-öffnet)
- [Preise nach dem Grenzübertritt](#preise-nach-dem-grenzübertritt)
- [Tank fast leer und günstige Tankstelle in der Nähe](#tank-fast-leer-und-günstige-tankstelle-in-der-nähe)
- [Akku fast leer und Ladestation in der Nähe](#akku-fast-leer-und-ladestation-in-der-nähe)

## Vorab

- Passe die Entitäts-IDs an deine Installation an. Die genaue ID siehst du in
  den Entitätseinstellungen, siehe [Entitäten](entities.de.md).
- Ersetze `notify.notify` durch deinen eigenen Dienst, zum Beispiel
  `notify.mobile_app_mein_handy`. Das Feld `url` in den Beispielen öffnet
  beim Antippen der Benachrichtigung in der Home-Assistant-App einen Link.
- Ein `numeric_state`-Trigger löst einmal aus, wenn der Wert die Grenze
  überschreitet, nicht bei jeder Aktualisierung. Du bekommst also nicht alle
  paar Minuten eine Nachricht. Ein unbekannter oder nicht verfügbarer Sensor
  löst nie aus.
- Die Sensoren "in der Nähe" und "Ladestationen in der Nähe" gibt es nur mit
  gewähltem Tracker, siehe [Umkreissuche](nearby-search.de.md).

## Hinweis, wenn der Preis unter ein Limit fällt

Lege das Limit als Helfer an: **Einstellungen**, **Geräte & Dienste**,
**Helfer**, **Helfer erstellen**, **Zahl**, Name `Diesel Limit` (ergibt
`input_number.diesel_limit`). Dann änderst du das Limit auf einem Dashboard,
ohne die Automatisierung zu bearbeiten.

```yaml
alias: Diesel unter meinem Limit
mode: single
triggers:
  - trigger: numeric_state
    entity_id: sensor.zuhause_gunstigster_diesel
    below: input_number.diesel_limit
actions:
  - action: notify.notify
    data:
      title: Diesel ist günstig
      message: >-
        {{ states('sensor.zuhause_gunstigster_diesel') }} €/L bei
        {{ state_attr('sensor.zuhause_gunstigster_diesel', 'station') }},
        {{ state_attr('sensor.zuhause_gunstigster_diesel', 'address') }}
      data:
        url: >-
          https://www.google.com/maps/dir/?api=1&destination={{
          state_attr('sensor.zuhause_gunstigster_diesel',
          'station_latitude') }},{{
          state_attr('sensor.zuhause_gunstigster_diesel',
          'station_longitude') }}
```

## Preiszusammenfassung am Morgen

Eine Nachricht an Werktagen mit dem günstigsten Preis und dem Durchschnitt.

```yaml
alias: Spritpreis am Morgen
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
        entity_id: sensor.zuhause_gunstigster_super_e10
        state: [unavailable, unknown]
actions:
  - action: notify.notify
    data:
      title: Super E10 heute
      message: >-
        {{ states('sensor.zuhause_gunstigster_super_e10') }} €/L bei
        {{ state_attr('sensor.zuhause_gunstigster_super_e10', 'station') }}
        ({{ state_attr('sensor.zuhause_gunstigster_super_e10',
        'distance_km') }} km), Durchschnitt
        {{ states('sensor.zuhause_durchschnitt_super_e10') }} €/L.
```

## Eine Lieblingstankstelle öffnet

Jede beobachtete Tankstelle hat einen Binärsensor **Geöffnet**.

```yaml
alias: Lieblingstankstelle ist geöffnet
mode: single
triggers:
  - trigger: state
    entity_id: binary_sensor.aral_riehler_strasse_geoffnet
    to: "on"
actions:
  - action: notify.notify
    data:
      message: >-
        {{ state_attr('sensor.aral_riehler_strasse_diesel', 'station') }}
        ist geöffnet, Diesel
        {{ states('sensor.aral_riehler_strasse_diesel') }} €/L.
```

## Preise nach dem Grenzübertritt

Mit Tracker nutzt die Umkreissuche die Preisquelle des Landes, in dem der
Tracker ist. Das Attribut `roaming` wird `true`, sobald der Tracker außerhalb
des Landes des Eintrags ist.

```yaml
alias: Spritpreise im Ausland
mode: single
triggers:
  - trigger: state
    entity_id: sensor.zuhause_gunstigster_diesel_in_der_nahe
    attribute: roaming
    to: true
actions:
  - action: notify.notify
    data:
      title: >-
        Diesel in {{ state_attr('sensor.zuhause_gunstigster_diesel_in_der_nahe',
        'country') }}
      message: >-
        {{ states('sensor.zuhause_gunstigster_diesel_in_der_nahe') }}
        {{ state_attr('sensor.zuhause_gunstigster_diesel_in_der_nahe',
        'unit_of_measurement') }} bei
        {{ state_attr('sensor.zuhause_gunstigster_diesel_in_der_nahe',
        'station') }},
        {{ state_attr('sensor.zuhause_gunstigster_diesel_in_der_nahe',
        'distance_km') }} km entfernt.
```

## Tank fast leer und günstige Tankstelle in der Nähe

Der Tankfüllstand kommt aus deiner Fahrzeug-Integration, der Name unten ist
ein Beispiel.

```yaml
alias: Tank fast leer, günstigste Tankstelle in der Nähe
mode: single
triggers:
  - trigger: numeric_state
    entity_id: sensor.mein_auto_tankfullstand
    below: 25
conditions:
  - condition: not
    conditions:
      - condition: state
        entity_id: sensor.zuhause_gunstigster_diesel_in_der_nahe
        state: [unavailable, unknown]
actions:
  - action: notify.notify
    data:
      title: Der Tank wird knapp
      message: >-
        Günstigste in der Nähe:
        {{ state_attr('sensor.zuhause_gunstigster_diesel_in_der_nahe',
        'station') }},
        {{ states('sensor.zuhause_gunstigster_diesel_in_der_nahe') }}
        {{ state_attr('sensor.zuhause_gunstigster_diesel_in_der_nahe',
        'unit_of_measurement') }},
        {{ state_attr('sensor.zuhause_gunstigster_diesel_in_der_nahe',
        'distance_km') }} km.
```

## Akku fast leer und Ladestation in der Nähe

Braucht eingeschaltete [Ladestationen](charging-stations.de.md). Der
Akkustand kommt aus deiner Fahrzeug-Integration.

```yaml
alias: Akku fast leer, Ladestation in der Nähe
mode: single
triggers:
  - trigger: numeric_state
    entity_id: sensor.mein_auto_akkustand
    below: 20
conditions:
  - condition: numeric_state
    entity_id: sensor.zuhause_ladestationen_in_der_nahe
    above: 0
actions:
  - action: notify.notify
    data:
      title: Der Akku wird knapp
      message: >-
        {{ states('sensor.zuhause_ladestationen_in_der_nahe') }} Ladestandorte
        in der Nähe, der nächste
        {{ state_attr('sensor.zuhause_ladestationen_in_der_nahe',
        'nearest_distance_km') }} km entfernt, bis zu
        {{ state_attr('sensor.zuhause_ladestationen_in_der_nahe',
        'max_power_kw') }} kW.
```
