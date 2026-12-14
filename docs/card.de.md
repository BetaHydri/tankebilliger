# TankeBilliger-Karte

[English](card.md) | Deutsch

Eine Lovelace-Karte für die Integration [TankeBilliger](../README.de.md). Sie
zeigt den günstigsten Preis je Kraftstoff wie auf einer Preistafel, vergleicht
ihn mit dem Durchschnitt der Umgebung und kann Lieblingstankstellen auflisten.
Neu: ein Bereich mit den günstigsten Tankstellen rund um dein Auto oder
Handy, siehe [nearby](#nearby).

![Stil Preistafel](../images/card-pylon-de.png)

## Inhalt

- [Installation](#installation)
- [Karte hinzufügen](#karte-hinzufügen)
- [Konfiguration](#konfiguration)
- [Beispiele](#beispiele)
- [Preise auf der Home-Assistant-Karte](#preise-auf-der-home-assistant-karte)
- [Funktionsweise](#funktionsweise)
- [Fehlerbehebung](#fehlerbehebung)

## Installation

Es ist nichts separat zu installieren. Die Integration stellt die Kartendatei
selbst bereit und lädt sie auf jedem Dashboard:

- Datei: `custom_components/tankebilliger/frontend/tankebilliger-card.js`
- URL: `/tankebilliger/tankebilliger-card.js`

Starte Home Assistant nach der Installation oder einem Update neu und lade die
Browserseite neu (`Strg+F5`). In der Companion-App hilft **Einstellungen**,
**Companion-App**, **Fehlerbehebung**, **Frontend-Cache zurücksetzen**.

Wird die Karte trotzdem nicht angeboten, füge die Datei manuell hinzu:
**Einstellungen**, **Dashboards**, drei Punkte, **Ressourcen**, **Ressource
hinzufügen**, URL `/tankebilliger/tankebilliger-card.js`, Typ
**JavaScript-Modul**.

## Karte hinzufügen

1. Dashboard öffnen, **Dashboard bearbeiten** und **Karte hinzufügen** wählen.
2. Nach **TankeBilliger** suchen.
3. Den visuellen Editor nutzen oder in den Code-Editor wechseln und eine
   Konfiguration aus den [Beispielen](#beispiele) einfügen.

![Visueller Editor der Karte](../images/card-editor.png)

## Konfiguration

| Option | Typ | Standard | Beschreibung |
| --- | --- | --- | --- |
| `type` | Text | Pflicht | `custom:tankebilliger-card` |
| `entities` | Liste | | Sensoren "Günstigster ..." der Integration, einer je Kraftstoff |
| `stations` | Liste | | Preissensoren beobachteter Tankstellen (siehe unten) |
| `nearby` | Liste | | Sensoren "Günstigster ... in der Nähe", einer je Kraftstoff (siehe unten) |
| `nearby_count` | Zahl | `3` | Tankstellen je Kraftstoff im Bereich Umkreis (1 bis 5) |
| `nearby_sort` | `price` oder `distance` | `price` | Start-Sortierung der Umkreisliste; Buttons im Bereich schalten um |
| `chargers` | Liste | | Sensor "Ladestationen in der Nähe" (optionale Funktion, funktioniert ohne Key) |
| `charger_count` | Zahl | `3` | Angezeigte Ladestandorte im Bereich Laden (1 bis 10) |
| `charger_min_power` | Zahl | `0` | Standorte unter dieser Leistung in kW ausblenden, z. B. `50` nur für Schnelllader |
| `charger_types` | Liste | leer | Nur Standorte mit mindestens einem Anschluss dieser Typen anzeigen, z. B. `CCS` und `Type 2`. Eine leere Liste schaltet den Filter aus, siehe [Steckertypen](#steckertypen) |
| `stations_collapsed` | Wahrheitswert | `false` | Bereich Tankstellen zu Beginn eingeklappt |
| `nearby_collapsed` | Wahrheitswert | `false` | Bereich Umkreis zu Beginn eingeklappt |
| `chargers_collapsed` | Wahrheitswert | `false` | Bereich Laden zu Beginn eingeklappt |
| `title` | Text | "Spritpreise" | Titel der Karte |
| `style` | Text | `pylon` | `pylon` (dunkle Preistafel) oder `plain` (folgt dem Theme) |
| `show_average` | Wahrheitswert | `true` | Durchschnitt und Differenz in Cent anzeigen |
| `show_address` | Wahrheitswert | `true` | Adresse der Tankstelle anzeigen |
| `show_map_link` | Wahrheitswert | `true` | Namen von Stationen und Ladestandorten öffnen einen Kartendialog |
| `show_navigation` | Wahrheitswert | `false` | Kleines Navigations-Symbol neben dem Stationsnamen, öffnet die Route in einer Karten-App |
| `show_hours` | Wahrheitswert | `true` | "Schließt um 20:30", "Öffnet um 06:00" oder "24/7" anzeigen (nur TankPuls) |
| `show_trend` | Wahrheitswert | `true` | Roten Pfeil nach oben oder grünen Pfeil nach unten bei Preisänderung anzeigen (benötigt den Recorder) |
| `trend_hours` | Zahl | `24` | Wie weit der Trend nach der letzten Preisänderung zurückschaut, in Stunden |
| `navigation_provider` | Text | `auto` | `auto` (Apple Karten auf iPhone und iPad, sonst Google Maps), `google` oder `apple` |
| `map_label` | Text | `state` | Nur ohne Kartenmarker: Beschriftung der Sensor-Marker, `state` (Preis) oder `icon` |

Mindestens `entities`, `stations` oder `nearby` ist erforderlich.

Der visuelle Editor bietet nur die Sensoren an, die zur jeweiligen Liste
passen, und erklärt sie. Eine neue Karte wählt bereits die günstigsten
Sensoren, die Umkreis-Sensoren und den Ladestationen-Sensor vor. Ein
eingeklappter Bereich zeigt eine Zusammenfassung in einer Zeile und öffnet
sich per Klick.

### entities

Trage die Sensoren **Günstigster Super E10**, **Günstigster Diesel** usw. ein
(englisch: **Cheapest ...**). Jeder Sensor enthält Durchschnitt, Name, Adresse
und Entfernung der Tankstelle bereits als Attribute, weitere Entitäten sind
nicht nötig. Die Reihenfolge der Liste ist die Reihenfolge auf der Karte.

Für jeden Eintrag zeigt die Karte:

- die Kraftstoffart als farbiges Etikett (E5 rot, E10 grün, Diesel gelb),
- den Preis mit hochgestellter letzter Ziffer wie an der Tankstelle,
- Marke, Name, Adresse und Entfernung der Tankstelle,
- wie viele Cent der Preis unter dem Durchschnitt des Gebiets liegt,
- den Durchschnittspreis, die Anzahl der Tankstellen und seit wann der Preis
  gilt.

### stations

Trage die Preissensoren der beobachteten Tankstellen ein (angelegt in den
Optionen der Integration unter **Beobachtete Tankstellen**). Sensoren
derselben Tankstelle werden zu einer Kachel zusammengefasst. Du kannst also
alle Kraftstoffe aller Tankstellen in einer Liste angeben. Jede Kachel zeigt
den Öffnungsstatus. Der niedrigste Preis je Kraftstoff unter deinen
Tankstellen ist grün umrandet.

### nearby

Die Umkreissuche folgt einem Device-Tracker oder einer Person, zum Beispiel
deinem Auto oder Handy. Wähle in den Optionen der Integration den Tracker und
einen Umkreis (**Tracker für die Umkreissuche**, **Umkreis der Suche**). Die
Integration legt dann die Sensoren **Günstigster *Sorte* in der Nähe** an.
Trage sie unter `nearby` ein:

```yaml
type: custom:tankebilliger-card
title: Spritpreise unterwegs
show_navigation: true
nearby:
  - sensor.zuhause_gunstigster_diesel_in_der_nahe
  - sensor.zuhause_gunstigster_super_e10_in_der_nahe
nearby_count: 3
```

![Karte mit der Umkreissuche](../images/card-nearby-de.png)

Im Ausland nutzt der Bereich die Preisquelle des Landes, in dem der Tracker
ist. Die Überschrift nennt dann auch das Land und die Einheit der Preise,
zum Beispiel `In der Nähe von Wohnmobil · 5 km · DK · DKK/L`, und die Sensoren
listen die Preise dieses Landes. Sensoren für Sorten, die das Land nicht
führt (zum Beispiel HVO in Dänemark), melden, dass keine Tankstelle gefunden
wurde. Die Sorten, die du im Ausland willst, wählst du in der Option
**Zusätzliche Kraftstoffe im Ausland**.

Der Bereich trägt die Überschrift **In der Nähe von *Name des Trackers***
mit dem Umkreis. Je Kraftstoffart listet er die günstigsten geöffneten
Tankstellen rund um die aktuelle Position des Trackers, die günstigste zuerst
und in Grün, mit Adresse, Entfernung vom Tracker, Öffnungszeiten und mit
`show_navigation` einem Navigations-Symbol. Die Liste ändert sich, wenn sich
der Tracker bewegt, denn die Integration sucht nach mindestens 1 km erneut
(höchstens alle 2 Minuten). Solange die Position des Trackers unbekannt ist,
sagt der Bereich das. Der Kartendialog zeigt auch den Tracker.

Weitere Einzelheiten stehen unter
[Umkreissuche rund um einen Tracker](nearby-search.de.md).

### chargers

Optional: öffentliche Ladestationen für Elektroautos rund um denselben Tracker,
von OpenStreetMap und der Bundesnetzagentur (ohne Key) und optional Open Charge
Map. Sie sind standardmäßig aus. Wie du die Funktion einschaltest, steht unter
[Ladestationen](charging-stations.de.md). Füge dann den Sensor
**Ladestationen in der Nähe** unter `chargers` ein:

```yaml
type: custom:tankebilliger-card
title: Spritpreise und Laden unterwegs
show_navigation: true
nearby:
  - sensor.zuhause_gunstigster_diesel_in_der_nahe
chargers:
  - sensor.zuhause_ladestationen_in_der_nahe
charger_count: 3
charger_min_power: 50
```

![Karte mit Spritpreisen und Ladestationen](../images/card-chargers-de.png)

Der Bereich trägt die Überschrift **Ladestationen in der Nähe von *Name des
Trackers*** mit dem Umkreis. Jeder Standort zeigt die Entfernung vom Tracker,
die maximale Leistung in kW (AC oder DC), die Steckertypen, die Anzahl der
Ladepunkte und mit `show_navigation` ein Navigations-Symbol. Es gibt keine
Preise und keine Live-Verfügbarkeit, weil es dafür keine freie, einheitliche
Quelle gibt. Der Kartendialog zeigt die Ladestandorte auch als blaue Marker.

#### Steckertypen

Mit `charger_types` listet der Bereich nur Standorte, die mindestens einen
Anschluss eines gewünschten Typs haben. Die Prüfung ignoriert Groß- und
Kleinschreibung:

```yaml
chargers:
  - sensor.zuhause_ladestationen_in_der_nahe
charger_types:
  - CCS
  - Type 2
```

Die Bezeichnungen unterscheiden sich je nach Quelle, deshalb vergleicht die
Karte die Art des Anschlusses und nicht den genauen Text: `CCS` trifft auch
"CCS (Type 2)", "CCS/Combo" und "Combo". `Type 2` (oder `Typ 2`) trifft nur
den Wechselstrom-Anschluss Type 2, nicht den darauf aufbauenden CCS-Anschluss.
Weitere Arten sind `CHAdeMO`, `Type 1` (oder `J1772`), `Tesla` und `Schuko`.
Jedes andere Wort wird als Text im Namen des Anschlusses gesucht, zum Beispiel
`CEE`.

- Der Filter wirkt auf die 12 nächsten Standorte, die der Sensor enthält, und
  kann daher weniger Standorte übrig lassen als `charger_count`. Der
  Kartendialog wird nicht gefiltert.
- Er funktioniert zusammen mit `charger_min_power`. Blendet der Filter jeden
  Standort aus, sagt die Karte das.
- Der Karteneditor hat ein Feld dafür, mit den häufigen Typen zur Auswahl und
  freier Eingabe.

## Beispiele

### Zwei Kraftstoffarten (zwei Fahrzeuge)

```yaml
type: custom:tankebilliger-card
title: Spritpreise
entities:
  - sensor.zuhause_gunstigster_super_e10
  - sensor.zuhause_gunstigster_diesel
```

### Schlichter Stil, folgt dem Theme

```yaml
type: custom:tankebilliger-card
style: plain
entities:
  - sensor.zuhause_gunstigster_super_e5
  - sensor.zuhause_gunstigster_super_e10
  - sensor.zuhause_gunstigster_diesel
show_address: false
```

![Schlichter Stil](../images/card-plain-de.png)

### Lieblingstankstellen

```yaml
type: custom:tankebilliger-card
title: Lieblingstankstellen
stations:
  - sensor.aral_riehler_strasse_super_e10
  - sensor.aral_riehler_strasse_diesel
  - sensor.total_holzmarkt_super_e10
  - sensor.total_holzmarkt_diesel
```

![Lieblingstankstellen](../images/card-stations-de.png)

### Günstigste Preise und Lieblingstankstellen in einer Karte

```yaml
type: custom:tankebilliger-card
title: Spritpreise
entities:
  - sensor.zuhause_gunstigster_super_e10
stations:
  - sensor.aral_riehler_strasse_super_e10
  - sensor.total_holzmarkt_super_e10
```

<!-- screenshot: images/dashboard.png (dein echtes Dashboard) -->

## Preise auf der Home-Assistant-Karte

Die Integration erzeugt für die günstigsten und für beobachtete Tankstellen
je Kraftstoffart eine `geo_location`-Entität mit Preis-Button (siehe Option
**Tankstellen auf der Karte**). Zeige sie mit der eingebauten **Karten**-Karte:

```yaml
type: map
auto_fit: true
geo_location_sources:
  - tankebilliger
entities:
  - zone.home
```

Eine Karten-Karte mit `geo_location_sources` zeigt die Buttons aller
Kraftstoffarten gleichzeitig. Für nur eine Sorte deaktiviere die
Marker-Entitäten der anderen Sorten unter **Einstellungen**, **Geräte &
Dienste**, **Entitäten** (suche nach `geo_location`) oder trage die gewünschten
Marker unter `entities` ein. Der Kartendialog der Dashboard-Karte hat
Schaltflächen zum Wechseln der Kraftstoffart und bietet nur die noch
aktivierten Sorten an.

Auch die Preissensoren deiner Lieblingstankstellen lassen sich anzeigen.
Dafür ist nichts weiter einzurichten: Sie haben die Attribute `latitude` und
`longitude`, und die Karten-Karte kann den Zustand einer Entität als
Beschriftung des Markers zeigen (`label_mode: state`).

```yaml
type: map
title: Super-E10-Preise
auto_fit: true
default_zoom: 13
entities:
  - entity: sensor.aral_riehler_strasse_super_e10
    label_mode: state
    focus: true
  - entity: sensor.total_holzmarkt_super_e10
    label_mode: state
  - zone.home
```

Tipps:

- Nutze eine Karten-Karte je Kraftstoffart. Zwei Sensoren derselben
  Tankstelle haben dieselbe Position und würden zu einer Blase zusammengefasst.
- Der Sensor **Günstigster ...** hat absichtlich keine Kartenposition. Seine
  Tankstelle wechselt, und eine Karte, die Bewegungspfade zeichnet, würde die
  Tankstellen mit Linien verbinden. Nutze für die günstigsten Tankstellen die
  Marker (`geo_location_sources`). Die Position steht in den Attributen
  `station_latitude` und `station_longitude`.
- Mit `cluster: false` in der Karten-Karte bleiben alle Marker einzeln. Mit
  Clustering werden nahe Marker gruppiert und zeigen statt der Preise
  Kürzel der Tankstellen (zum Beispiel "ESD ESS ESS +5"). In der
  Vollbild-Karte schaltet die Cluster-Schaltfläche oben rechts (unter den
  Zoom-Knöpfen) das um.

## Öffnungszeiten und Preistrend

Die Karte zeigt, wann eine Tankstelle schließt und ob der Preis gestiegen oder
gesunken ist.

- **Öffnungszeiten:** Eine Stationskarte zeigt "Schließt um 20:30" oder bei
  einer geschlossenen Tankstelle, die heute noch öffnet, "Öffnet um 06:00".
  Tankstellen, die nie schließen, zeigen "24/7". Die Zeiten folgen der
  deutschen Ortszeit. Die Daten stammen aus den Attributen `opening_hours` und
  `open_24h`, die nur die Datenquelle TankPuls liefert. Bei InfraNode zeigt die
  Karte nur geöffnet oder geschlossen. Mit `show_hours: false` schaltest du es
  ab.
- **Preistrend:** Ein kleiner **roter Pfeil nach oben** heißt, der Preis ist
  gestiegen, ein **grüner Pfeil nach unten**, er ist gesunken. Die Karte liest
  den Verlauf des Sensors aus dem Home-Assistant-Recorder und vergleicht den
  aktuellen Preis mit dem letzten anderen Preis innerhalb von `trend_hours`
  (Standard 24 Stunden). Wenn du mit der Maus über den Pfeil fährst, siehst du
  den alten Preis, die Differenz in Cent und den Zeitpunkt der Änderung. Ohne
  Recorder-Verlauf oder wenn sich der Preis in dieser Zeit nicht geändert hat,
  erscheint kein Pfeil. Mit `show_trend: false` schaltest du ihn ab.

Die Karte fragt den Verlauf nur ab, wenn sich ein Preis geändert hat, die
Preisdienste werden dadurch nicht zusätzlich belastet.

![Karte mit Öffnungszeiten und Preistrend](../images/card-navigation-de.png)

## Navigations-Link

Mit `show_navigation: true` zeigt die Karte neben jedem Stationsnamen ein
kleines blaues Navigations-Symbol. Ein Tipp öffnet die Route zur Tankstelle in
Google Maps, auf einem iPhone oder iPad in Apple Karten. Auf dem Handy startet
das die Karten-App, du kannst also direkt zur Tankstelle navigieren.

```yaml
type: custom:tankebilliger-card
show_navigation: true
entities:
  - sensor.zuhause_gunstigster_super_e10
stations:
  - sensor.aral_riehler_strasse_super_e10
```

![Karte mit Navigations-Symbolen](../images/card-navigation-de.png)

Ziel ist die GPS-Position der Tankstelle aus den Sensor-Attributen
(`latitude` und `longitude` bei Stationssensoren, `station_latitude` und
`station_longitude` bei den Sensoren "Günstigster ..."). Hat eine Tankstelle
keine Position, wird die Adresse verwendet. Die Option ist standardmäßig aus,
und erst beim Tippen auf das Symbol geht eine Anfrage an Google. Sie lässt
sich auch im visuellen Karteneditor einschalten.

Mit `navigation_provider` wählst du die Karten-App. Beim Standard `auto`
nutzen iPhone und iPad Apple Karten (`maps.apple.com`), alle anderen Geräte
Google Maps. Mit `google` oder `apple` erzwingst du eine der beiden. Auf dem
iPhone funktioniert auch der Google-Link: Er öffnet die Google-Maps-App, wenn
sie installiert ist, sonst die Google-Maps-Webseite.

## Funktionsweise

- Die Entitäts-IDs hängen vom Namen des Eintrags und von der Sprache ab, die
  Home Assistant beim Anlegen der Entitäten verwendet hat. Du findest sie unter
  **Einstellungen**, **Geräte & Dienste**, **TankeBilliger** oder in den
  **Entwicklerwerkzeugen**, **Zustände** (nach `gunstigster` oder `cheapest`
  filtern).
- Ein Tipp auf den Preis öffnet den Verlaufsdialog des Sensors.
- Ein Tipp auf den Stationsnamen öffnet einen Kartendialog mit den
  Preis-Markern (den `geo_location`-Entitäten der Integration), zentriert auf
  die Tankstelle. Schaltflächen oben wechseln die Kraftstoffart.
  **Alle anzeigen** passt die Ansicht an alle Marker an. Die Karte ist die
  eingebaute Karten-Karte von Home Assistant. Darunter steht ein Link zu
  Google Maps, der nur beim Anklicken geöffnet wird. Mit
  `show_map_link: false` deaktivierst du den Dialog.
- Die geöffnete Tankstelle oder der Ladestandort ist mit einem orangen Ring
  markiert und wird nie in einer Markergruppe versteckt. Ein Klick auf einen
  anderen Marker verschiebt den Ring. In älteren Home-Assistant-Versionen
  mit Leaflet-Karte wachsen die Marker zusätzlich mit der Zoomstufe. Ein
  Klick auf einen
  Marker zeigt ein Detailfeld (Tankstelle: Preise, Adresse, Entfernung,
  Öffnungszeiten, Navigation; Ladestandort: Betreiber, Adresse,
  Entfernung, Leistung, Ladepunkte, Anschlüsse, Kosten, Zugang).
- Ein Tipp auf den Namen eines Ladestandorts öffnet eine Karte, die auf
  diesen Standort zentriert ist. Listen die Ladestandorte AC- und
  DC-Anschlüsse, filtern Buttons über der Karte die Marker: AC + DC, DC oder
  AC (wie die Kraftstoff-Buttons).
- Die Karte folgt der Sprache deines Home-Assistant-Profils (Deutsch oder
  Englisch).
- Die Quellenzeile mit der Lizenz der Preisdaten ist immer sichtbar, da die
  Lizenzen sie verlangen. Sie stammt aus der Attribution der Sensoren, zum
  Beispiel MTS-K über Tankerkönig (CC BY 4.0) in Deutschland oder das
  französische Preisregister in Frankreich.
- Preise nutzen die Einheit des Sensors. In den anderen Ländern ist das
  €/L, in Dänemark DKK/L. Ein Preis ab 10 wird mit zwei Nachkommastellen
  gezeigt, und Trend und Durchschnitt nutzen Øre statt Cent.

## Fehlerbehebung

| Symptom | Lösung |
| --- | --- |
| Karte erscheint nicht in der Auswahl | Home Assistant neu starten, Seite mit `Strg+F5` neu laden oder die Ressource manuell hinzufügen (siehe [Installation](#installation)). |
| "Custom element doesn't exist" | Die Datei wird nicht geladen. Prüfe, ob sich `/tankebilliger/tankebilliger-card.js` im Browser öffnen lässt. |
| "Entität nicht gefunden" in der Karte | Die Entitäts-ID ist falsch oder die Entität wurde umbenannt. ID erneut aus den Entitätseinstellungen kopieren. |
| Zeigt "Keine geöffnete Tankstelle mit Preis" | Keine geöffnete Tankstelle im Gebiet meldet einen Preis für diese Sorte. Radius in den Optionen der Integration vergrößern. |
| Preiskachel zeigt einen Strich | Der Sensor ist nicht verfügbar. Integration unter **Geräte & Dienste** prüfen. |
| Bereich Umkreis meldet "Sensor nicht verfügbar oder kein Tracker in den Integrationsoptionen gesetzt" | Der Sensor hat keine Tracker-Daten. In den Integrationsoptionen (**Konfigurieren**) einen Tracker wählen und in der Karte die aktuellen Sensoren auswählen (ein alter, nicht verfügbarer Sensor aus einer früheren Einstellung zeigt diese Meldung). |

## See Also

- [Hauptdokumentation](../README.de.md)
- [Screenshot-Ordner](../images/README.md)
