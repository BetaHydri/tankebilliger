# Images / Bilder

English | [Deutsch](#bilder-deutsch)

This folder holds the screenshots used in the documentation.

## Included previews

The card previews were rendered from
[tests/card-preview.html](../tests/card-preview.html) with sample data from
Cologne. Replace them with real screenshots from your dashboard whenever you
like. Keep the file names so the documentation keeps working.

| File | Used in |
| --- | --- |
| `card-pylon-en.png`, `card-pylon-de.png` | Card with dark "price pylon" style |
| `card-plain-en.png`, `card-plain-de.png` | Card with plain (theme) style |
| `card-stations-en.png`, `card-stations-de.png` | Card with favourite stations |
| `map-markers-en.png`, `map-markers-de.png` | Map dialog with price markers (Cologne sample) |
| `card-navigation-en.png`, `card-navigation-de.png` | Card with navigation icons (`show_navigation`) |
| `card-nearby-en.png`, `card-nearby-de.png` | Card with the nearby search around a tracker (`nearby`) |
| `card-chargers-en.png`, `card-chargers-de.png` | Card with fuel prices and charging stations (`chargers`) |
| `integration-add.png` | Setup: choose the data source (German interface) |
| `integration-region-add.png` | Setup: choose the country (German interface) |
| `integration-region-config.png` | Setup: name, location on the map and radius (German interface) |
| `integration-euregion-map.png` | Price markers of a fixed search area in Portugal |
| `integration-configuration.png` | Options of a freshly added entry, optional settings still empty (German interface) |

## Suggested screenshots to add

Add these files and the documentation will show them where marked
(see the `<!-- screenshot -->` comments in the pages under `docs/`).

| File | What to capture |
| --- | --- |
| `config-flow-source.png` | First setup step: choose TankPuls or InfraNode |
| `config-flow-tankpuls.png` | TankPuls setup form |
| `config-flow-infranode.png` | InfraNode setup form |
| `options.png` | Options dialog with tracked stations |
| `entities.png` | Device page with all sensors |
| `card-editor.png` | Visual card editor |
| `dashboard.png` | Your real dashboard |

Recommended: PNG, about 1000 pixels wide, no personal data (address, exact
location).

## Bilder (Deutsch)

Dieser Ordner enthält die Screenshots der Dokumentation.

### Enthaltene Vorschauen

Die Kartenvorschauen wurden aus
[tests/card-preview.html](../tests/card-preview.html) mit Beispieldaten aus
Köln erzeugt. Du kannst sie jederzeit durch echte Screenshots deines
Dashboards ersetzen. Behalte dabei die Dateinamen bei, damit die Dokumentation
weiter funktioniert.

Die Kartendialog-Bilder (`map-markers-*.png`) entstehen mit
`tests/make_map_preview.py` und `tests/map-preview.template.html` aus
lebenden Preisen in Köln.

### Empfohlene Screenshots zum Ergänzen

Lege die oben genannten Dateien (Tabelle "Suggested screenshots to add") hier
ab. In den Seiten unter `docs/` markieren `<!-- screenshot -->`-Kommentare die
passenden Stellen.

Empfehlung: PNG, etwa 1000 Pixel breit, ohne persönliche Daten (Adresse,
genauer Standort).
