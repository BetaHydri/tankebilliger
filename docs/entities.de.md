# Entitäten

[English](entities.md) | Deutsch

Sensoren, Binärsensoren und Kartenmarker, die die Integration anlegt. Zurück
zur [Dokumentationsübersicht](README.de.md).

Die Namen hängen von der Sprache ab. Die Entitäts-IDs entstehen aus dem Namen
des Eintrags und dem Sensornamen, zum Beispiel
`sensor.zuhause_gunstigster_super_e10`. Die genaue ID siehst du in den
Entitätseinstellungen.

## Gerät "Name des Eintrags"

| Sensor | Wert | Attribute |
| --- | --- | --- |
| Günstigster *Sorte* | Niedrigster Preis in €/L unter den geöffneten Tankstellen | `fuel`, `station`, `brand`, `address`, `distance_km`, `station_id`, `station_latitude`, `station_longitude`, `open_24h`, `opening_hours`, `price_since`, `average`, `median`, `stations` |
| Durchschnitt *Sorte* | Mittelwert in €/L unter den geöffneten Tankstellen | `fuel`, `median`, `stations` (Anzahl der berücksichtigten Tankstellen) |
| Geöffnete Tankstellen | Anzahl der aktuell geöffneten Tankstellen (Diagnose) | `total_stations`, `retrieved_at` |
| Günstigster *Sorte* in der Nähe | Niedrigster Preis rund um den Tracker, in der Währung des Landes, in dem der Tracker ist (€/L, DKK/L; nur mit Tracker, siehe [Umkreissuche](nearby-search.de.md)) | `fuel`, `tracker`, `tracker_name`, `tracker_located`, `radius_km`, `country`, `home_country`, `roaming`, `station`, `address`, `distance_km`, `average`, `stations`, `nearby_stations` |
| Ladestationen in der Nähe | Anzahl der Ladestandorte rund um den Tracker (nur mit eingeschalteten [Ladestationen](charging-stations.de.md)) | `chargers`, `tracker`, `tracker_name`, `tracker_located`, `radius_km`, `nearest_distance_km`, `max_power_kw` |

Geschlossene Tankstellen gehen nicht in Günstigster und Durchschnitt ein.
Gibt es keine geöffnete Tankstelle mit Preis, ist der Wert **unbekannt**.

## Gerät "Tankstellenname" (je beobachteter Tankstelle)

| Entität | Wert | Attribute |
| --- | --- | --- |
| Sensor *Sorte* | Preis in €/L | `fuel`, `station`, `brand`, `station_id`, `address`, `distance_km`, `latitude`, `longitude`, `is_open`, `open_24h`, `opening_hours`, `price_since` |
| Binärsensor Geöffnet | an, wenn die Tankstelle geöffnet ist | |

Meldet eine Tankstelle für eine Sorte keinen Preis, ist der zugehörige Sensor
**nicht verfügbar**.

## Kartenmarker (`geo_location`)

Für die günstigsten Tankstellen (Anzahl über **Tankstellen auf der Karte**)
und für alle beobachteten Tankstellen legt die Integration je gewählter
Kraftstoffart eine `geo_location`-Entität an. Mit einem Tracker für die
[Umkreissuche](nearby-search.de.md) bekommen auch die
günstigsten Tankstellen rund um den Tracker Marker. Ihr Bild ist ein runder
Preis-Button in der Kraftstofffarbe (E5 rot, E10 grün, Diesel gelb). Der
Zustand ist die Entfernung in km, die Attribute enthalten `fuel`, `price`,
`e5`, `e10`, `diesel`, `address`, `brand`, `is_open` und `station_id`. Marker
erscheinen und verschwinden, wenn sich die Rangfolge ändert.

Die Marker haben eine eindeutige ID, du kannst also eine Kraftstoffart auf
der Karte abschalten: Öffne **Einstellungen**, **Geräte & Dienste**,
**Entitäten**, suche nach `geo_location`, wähle die Marker dieser
Kraftstoffart (zum Beispiel alle *Super E5*) und deaktiviere sie. Ein
deaktivierter Marker bleibt auch bei einer neuen Rangfolge deaktiviert. Der
Kartendialog der Dashboard-Karte bietet dann nur noch die übrigen
Kraftstoffarten an.

Wie du die Marker anzeigst, steht unter [Preise auf der Karte](map.de.md).
