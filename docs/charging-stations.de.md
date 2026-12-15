# Ladestationen (optional)

[English](charging-stations.md) | Deutsch

Öffentliche Ladestationen für Elektroautos rund um den Tracker. Zurück zur
[Dokumentationsübersicht](README.de.md).

## Inhaltsverzeichnis

- [Quellen](#quellen)
- [Der Key ist optional](#der-key-ist-optional)
- [So bekommst du den optionalen API-Key](#so-bekommst-du-den-optionalen-api-key)
- [So bekommst du den optionalen NOBIL-Key (nordische Länder)](#so-bekommst-du-den-optionalen-nobil-key-nordische-länder)
- [Einschalten](#einschalten)
- [Was du bekommst](#was-du-bekommst)
- [Gut zu wissen](#gut-zu-wissen)

## Quellen

Die Umkreissuche kann auch öffentliche Ladestationen für Elektroautos rund um
den Tracker anzeigen. Die Daten kommen aus bis zu vier Quellen, die
zusammengeführt werden. Eine Quelle, die nicht erreichbar ist, wird nur im Log
gemeldet und übersprungen, die anderen arbeiten weiter:

| Quelle | Key | Lizenz | Stärke |
| --- | --- | --- | --- |
| [OpenStreetMap](https://www.openstreetmap.org) | nein | ODbL | Community-Daten, gut in Städten |
| [Bundesnetzagentur](https://www.bundesnetzagentur.de) (über InfraNode) | nein | CC BY 4.0 | Amtliches Register, vollständig bei DC-Schnellladern |
| [Open Charge Map](https://openchargemap.org) | optional, kostenlos | gemischt, z. B. CC BY-SA 4.0 | Community-Datenbank, liefert weitere Standorte |
| [NOBIL](https://nobil.no) (Enova) | optional, kostenlos | CC BY 4.0 | Amtliches Register für Norwegen, Schweden und Finnland, Leistung je Anschluss |

Du
siehst Standort, Betreiber, Steckertypen, Leistung in kW und die Anzahl der
Ladepunkte. **Es gibt keine Preise und keine Live-Verfügbarkeit:** Die Preise
hängen vom Anbieter und vom Tarif ab, und es gibt dafür keine freie,
einheitliche Quelle. Ob ein Ladepunkt frei oder belegt ist, veröffentlichen
nur die einzelnen Betreiber (über die Mobilithek, mit Konto und
Maschinenzertifikat). Das ist für eine Integration ohne Registrierung zu
aufwendig. Falls es eine einfachere Methode gibt, kann es später ergänzt
werden.

![Karte mit Spritpreisen und Ladestationen](../images/card-chargers-de.png)

## Der Key ist optional

Ladestationen sind **standardmäßig aus**. Wenn du in den Optionen
**Ladestationen anzeigen** einschaltest, funktionieren sie sofort, ohne Konto
und ohne Key. Der kostenlose Open-Charge-Map-Key liefert nur weitere Standorte.
Lass das Feld leer, wenn du ihn nicht möchtest.

## So bekommst du den optionalen API-Key

1. Öffne
   [openchargemap.org/profile/applications](https://openchargemap.org/profile/applications)
   und melde dich an. Ein kostenloses Konto genügt, du kannst dich dort
   registrieren.
2. Klicke unter **My API Keys** auf **Register an Application**.
3. Fülle das Formular aus (der Name ist dir überlassen, zum Beispiel *Home
   Assistant*) und speichere.
4. Der neue Key erscheint in der Liste in der Spalte **API Key**. Kopiere ihn.

![Open Charge Map: My API Keys mit der Schaltfläche Register an Application](../images/ocm-api-keys.png)

## So bekommst du den optionalen NOBIL-Key (nordische Länder)

NOBIL ist das amtliche Ladestationsregister für Norwegen, Schweden und
Finnland. Es wird nur abgefragt, wenn der Tracker in der nordischen Region ist.

1. Öffne [info.nobil.no/api](https://info.nobil.no/api).
2. Nutze das Formular **Be om en API-nøkkel / Ask for an API-key** und
   registriere dein Projekt mit den Angaben, die das Formular verlangt.
3. Nach der Registrierung bestätigt NOBIL, dass dir der Key innerhalb von
   zwei Werktagen zugeschickt wird. Füge ihn nach dem Eingang in den Optionen
   in **NOBIL-API-Key** ein.

Der Key ist kostenlos. Die NOBIL-Daten stehen unter CC BY 4.0. Diese Quelle
wurde nach der veröffentlichten API-Beschreibung (Version 3) geschrieben und
nur offline getestet. Antwortet NOBIL unerwartet, arbeiten die anderen Quellen
weiter und das Home-Assistant-Log nennt das Problem.

## Einschalten

1. **Einstellungen**, **Geräte & Dienste**, **TankeBilliger**,
   **Konfigurieren** öffnen.
2. Einen **Tracker für die Umkreissuche** wählen (Ladestationen brauchen ihn)
   und den **Umkreis der Suche** festlegen.
3. **Ladestationen anzeigen** einschalten. Optional einen Key in
   **Open-Charge-Map-API-Key** und, in den nordischen Ländern, in
   **NOBIL-API-Key** einfügen.
4. Speichern. Ein eingegebener Key wird beim jeweiligen Dienst geprüft. Wird er
   abgelehnt, bleibst du im Formular und siehst eine Fehlermeldung.

Der Eintrag lädt sich neu und legt den Sensor **Ladestationen in der Nähe** an,
zum Beispiel `sensor.zuhause_ladestationen_in_der_nahe`. Füge ihn im neuen
Bereich `chargers` zur Karte hinzu:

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

## Was du bekommst

- Den Sensor **Ladestationen in der Nähe**. Sein Wert ist die Anzahl der
  Ladestandorte im Umkreis. Die Attribute `chargers` (die zwölf nächsten
  Standorte mit Name, Betreiber, Adresse, Entfernung, `max_power_kw`,
  Anschlüssen und Anzahl der Ladepunkte), `tracker`, `radius_km` und
  `nearest_distance_km` kannst du in Automatisierungen nutzen.
- Blaue Kartenmarker mit Blitz und Leistung, zum Beispiel "150 kW", für die
  zwölf nächsten Standorte, in der Quelle `tankebilliger` der Karten-Karte. Der
  Kartendialog der Karte zeigt sie auch.
- In der Karte den Bereich **Ladestationen in der Nähe von *Name des
  Trackers*** mit Entfernung, Leistung (AC oder DC), Steckertypen, Anzahl der
  Ladepunkte und einem Navigations-Symbol. `charger_count` legt fest, wie viele
  Standorte erscheinen (1 bis 10, Standard 3). `charger_min_power` blendet
  langsamere Standorte aus, zum Beispiel zeigt `50` nur Schnelllader.
  `charger_types` listet nur Standorte mit mindestens einem Anschluss der
  angegebenen Typen, zum Beispiel `CCS` und `Type 2`, siehe
  [Steckertypen](card.de.md#steckertypen).

## Gut zu wissen

- Die Ladestationen werden zusammen mit den Tankstellen der Umkreissuche
  gesucht, es gelten also dieselben Regeln: eine neue Suche, nachdem sich der
  Tracker mindestens 1 km bewegt hat, höchstens alle 2 Minuten, dazu das
  normale Aktualisierungsintervall.
- Die Leistung ist die höchste Leistung, die für einen einzelnen Anschluss
  angegeben ist, so wie die Quelle sie liefert. Die Gesamtleistung einer
  Ladeeinrichtung mit mehreren Ladepunkten wird nicht verwendet, vier Punkte
  mit je 11 kW zeigen also 11 kW, nicht 44 kW. Ein Standort mit AC- und
  DC-Anschlüssen zeigt beides, zum Beispiel 150 kW DC und 22 kW AC. AC oder
  DC steht nur da, wenn die Quelle es angibt.
- Es werden nur Standorte gelistet, die nicht als außer Betrieb gemeldet sind.
  Ob ein Ladepunkt gerade frei ist, gehört nicht zu den Daten.
- **Datenschutz:** Wie bei den Tankstellen wird die Position des Trackers, auf
  etwa 100 Meter gerundet, an die Ladequellen gesendet (Overpass für
  OpenStreetMap, und Open Charge Map sowie NOBIL zusammen mit deinen Keys,
  falls du welche eingetragen hast). Die Daten der Bundesnetzagentur werden
  pro Stadt ohne deine Position geladen. Solange die Option aus ist, wird
  nichts gesendet.
- Ein eingegebener Key wird in der Home-Assistant-Konfiguration der Integration
  gespeichert. Gib Sicherungen deiner Konfiguration nicht an andere weiter.
- Jede Quelle hat ihre eigene Lizenz, siehe Tabelle oben. Die Quellen stehen in
  den Attributen und auf der Karte. Open Charge Map ist ein kostenloser Dienst
  mit einer Fair-Use-Regel, wähle also keine sehr kurzen
  Aktualisierungsintervalle.
