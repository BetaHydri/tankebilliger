# System Patterns

## Struktur (`custom_components/tankebilliger/`)

| Datei | Aufgabe |
| --- | --- |
| `api.py` | HA-unabhängig. Clients, Dataclasses, Parser, Fehlerklassen |
| `const.py` | Domain, Konfigschlüssel, Defaults |
| `coordinator.py` | `DataUpdateCoordinator`, `TankeBilligerConfigEntry` |
| `__init__.py` | Setup, Client-Auswahl, Aufräumen verwaister Geräte |
| `config_flow.py` | Menü (Quelle), Schritte, Options-Flow |
| `entity.py` | Basisklassen Area und Station |
| `sensor.py` / `binary_sensor.py` | Entitäten |
| `strings.json`, `translations/{de,en}.json` | Texte |

## Entscheidungen

- Gemeinsames Modell `Station` und `TankData` für beide Quellen. Clients
  haben `async_fetch(fuels, tracked)`.
- `api.py` ohne relative Importe, damit sie ohne HA testbar ist.
  `const.py` importiert aus `api.py`.
- Konfiguration: `entry.data` = Quelle und Standort bzw. Stadt.
  `entry.options` = Kraftstoffe, Radius, Intervall, beobachtete Stationen.
  Änderung der Optionen lädt den Eintrag neu.
- Günstigster/Durchschnitt: nur geöffnete Stationen im Gebiet
  (`in_area`) mit Preis. Gleichstand entscheidet die Entfernung.
- TankPuls: Stationen außerhalb des Radius werden einzeln nachgeladen
  (`in_area=False`), zählen nicht in die Statistik.
- Einheit `€/L`, Sensoren ohne device_class (MONETARY passt nicht zu €/L).
- Entitätsnamen über Übersetzungen mit Platzhalter `{fuel}`.
- Eindeutige IDs: Gebiet `<entry>_<cheapest|average>_<fuel>`, Station
  `<entry>_<station>_<fuel>` und `..._open`.
