# Technical Context

## APIs (verifiziert gegen OpenAPI und Live-Aufrufe, 2026-12-03)

### TankPuls (`https://api.tankpuls.de`)

- Die vom Nutzer genannten Pfade (`/v1/stations?lat&lon...`) stimmen nicht.
  Echte Pfade stehen unter `/api/...`.
- Suche: `GET /api/stations/search?lat&lng&rad&fuel&limit` (rad bis 50 km,
  limit bis 500). Ein Kraftstoff pro Aufruf.
- Station: `GET /api/stations/{id}`, Preise `GET /api/prices/{id}/current`.
- Verlauf: `/api/history/{id}?days`, Region: `/api/history/nuts/{code}`.
- Preise in Zehntelcent (`1799` = 1,799 EUR/L). Status `open`, `closed`,
  `no_prices`.
- Anonym: Gruppe Listen 60 pro Minute, Details 120 pro Minute.

### InfraNode (`https://infranode.dev/api/v1`)

- `GET /cities` (Liste, Felder `slug`, `name_de`, `geo`), 84 Städte.
- `GET /cities/{slug}/fuel-prices`: Umschlag `data.payload.stations[]` mit
  `station_id`, `name`, `brand`, `e5`, `e10`, `diesel`, `is_open`,
  `distance_km`, Adresse. Unbekannte Stadt: 404. `source_status` kann
  `ok`, `no_data` oder `disabled` sein.
- Limits: 300 pro Minute, 6000 pro Stunde.
- Nutzungsbedingungen der Quelle: kein automatisierter Dauerabruf, keine
  dauerhafte Speicherung. Im README dokumentiert.

## Nur Deutschland

Live-Test TankPuls: Wien, Zürich, Paris liefern 0 Tankstellen, Salzburg 14
(deutsche Seite), Berlin 100. InfraNode `wien` liefert 404.

## Preisregel

Seit 2026-04-01 dürfen Preise nur einmal täglich um 12 Uhr steigen. Daher
Standardintervall 10 Minuten, Minimum 5.

## Tooling

- Python 3.14 lokal, venv außerhalb OneDrive: `$env:TEMP\tankplus-venv`
  (aiohttp, pytest). Kein Home Assistant installiert, daher sind Import-
  Warnungen der HA-Dateien im Editor erwartbar.
- Tests: `tests/test_api.py` (offline), `tests/smoke_live.py` (echte APIs).
