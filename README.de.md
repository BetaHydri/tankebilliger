# TankeBilliger

[English](README.md) | Deutsch

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=BetaHydri&repository=tankebilliger&category=integration)
[![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=tankebilliger)

Aktuelle Spritpreise für Deutschland und sieben weitere europäische Länder
direkt in Home Assistant. Die Integration zeigt dir die günstigste Tankstelle
in deiner Umgebung, den Durchschnittspreis und die Preise ausgewählter
Tankstellen.
Du kannst mehrere Kraftstoffarten gleichzeitig beobachten, zum Beispiel wenn
du mehrere Fahrzeuge hast. Eine fertige Dashboard-Karte ist enthalten, und die
Preise lassen sich auch auf der eingebauten Karte anzeigen.

> **Neu: Frankreich, Österreich, Italien, Portugal, Spanien, Kroatien und
> Dänemark.** Wähle beim Hinzufügen **Andere europäische Länder**. Die Preise
> stammen aus den amtlichen Preisregistern dieser Länder, ohne Key. Italien
> führt auch HVO-Diesel. Siehe
> [Länder und Datenquellen](#länder-und-datenquellen).

> **Neu: Umkreissuche rund um dein Auto oder Handy.** Wähle einen
> Device-Tracker oder eine Person und einen Umkreis. Die Integration sucht
> dann die Tankstellen rund um die aktuelle Position des Trackers, mit
> aktuellen Preisen, auf einer Karte, auf der Karten-Karte und als Sensoren.
> Die Suche fährt mit dir mit, **auch in andere Länder**: Im Ausland nutzt
> sie die Preisquelle des jeweiligen Landes, mit dessen Währung und Sorten.
> Ideal für eine Wohnmobilreise.
> Siehe
> [Umkreissuche rund um einen Tracker](#umkreissuche-rund-um-einen-tracker).

> **Ebenfalls neu: Ladestationen für Elektroautos (optional).** Die
> Umkreissuche kann auch öffentliche Ladestationen rund um den Tracker
> anzeigen, mit Leistung in kW und Steckertypen, auch DC-Schnelllader. Das
> funktioniert **ohne Key**, mit Daten von OpenStreetMap und der
> Bundesnetzagentur. Ein kostenloser Open-Charge-Map-Key ist optional und
> liefert weitere Standorte. Siehe [Ladestationen](#ladestationen-optional).

![TankeBilliger-Karte](images/card-pylon-de.png)

## Neuigkeiten

- **Neu in 0.9.4: Spanien funktioniert wieder, die Go'on-Option entfällt.**
  Der spanische Ministeriumsdienst antwortete tagelang mit HTTP 503. Spanien
  weicht jetzt auf die kostenlose Gasolina-hoy-API (preciosgasolina.es, dieselben
  Daten des Ministeriums) aus, solange der Ministeriumsdienst nicht erreichbar
  ist. Die Option für den Go'on-API-Key in Dänemark ist ausgeblendet, weil der
  Go'on-Server die verschickten Keys ablehnt.
- **Neu in 0.9.0: Die Umkreissuche fährt mit ins Ausland.** Mit gewähltem
  Tracker nutzt die Umkreissuche jetzt die Preisquelle des Landes, in dem der
  Tracker ist. Ein deutscher Eintrag zeigt in Dänemark dänische Preise und in
  Österreich österreichische, ohne zusätzliche Einträge. Preise und Einheit
  folgen dem Land (zum Beispiel DKK/L). Die neue Option **Zusätzliche
  Kraftstoffe im Ausland** sucht auch Sorten wie HVO oder Premium-Diesel,
  wo das Land sie führt.
- **Neu in 0.8.1: Plausibilitätsprüfung für Länderpreise.** Offensichtliche
  Eingabefehler in den landesweiten Preisdateien erscheinen nicht mehr als
  günstigster Preis, zum Beispiel Premium-Diesel mit 1,000 pro Liter in
  Italien. Ein Preis unter der Hälfte oder über dem Doppelten des
  landesweiten Medians seiner Kraftstoffart wird ignoriert. Alle
  Länderquellen wurden entlang einer Route mit der Umkreissuche getestet.
  Spanien konnte noch nicht mit echten Daten geprüft werden, weil der Dienst
  des Ministeriums ausgefallen war.
- **Neu in 0.8.0: sieben weitere Länder.** Frankreich, Österreich, Italien,
  Portugal, Spanien, Kroatien und Dänemark aus ihren amtlichen
  Preisregistern, mit neuen Kraftstoffarten wie Super 95, Super 98,
  Premium-Diesel, HVO, Autogas und E85. Dänemark hat Preise in DKK pro Liter. Fällt eine Quelle
  aus, bleiben die letzten Daten bis zu 6 Stunden verfügbar. Siehe
  [Länder und Datenquellen](#länder-und-datenquellen).
- **Neu in 0.5 bis 0.7: Ladestationen.** Leistung in kW mit AC und DC, die
  Steckertypen und die Filter AC, DC und AC + DC auf der Karte der
  Dashboard-Karte. Siehe [Ladestationen](#ladestationen-optional).

Alle Änderungen stehen im [Changelog](CHANGELOG.md).

## Inhaltsverzeichnis

- [Neuigkeiten](#neuigkeiten)
- [Funktionen](#funktionen)
- [Länder und Datenquellen](#länder-und-datenquellen)
- [Datenquellen im Vergleich](#datenquellen-im-vergleich)
- [Installation](#installation)
- [Einrichtung](#einrichtung)
- [Optionen nachträglich ändern](#optionen-nachträglich-ändern)
- [Umkreissuche rund um einen Tracker](#umkreissuche-rund-um-einen-tracker)
- [Ladestationen (optional)](#ladestationen-optional)
- [Entitäten](#entitäten)
- [Dashboard-Karte](#dashboard-karte)
- [Preise auf der Karte](#preise-auf-der-karte)
- [Beispiele](#beispiele)
- [Häufige Fragen](#häufige-fragen)
- [Fehlerbehebung](#fehlerbehebung)
- [Daten, Lizenz und Nutzungsbedingungen](#daten-lizenz-und-nutzungsbedingungen)
- [Entwicklung](#entwicklung)

## Funktionen

- **Neu: Umkreissuche rund um einen Tracker.** Wähle dein Auto oder Handy und
  einen Umkreis, und die günstigsten Tankstellen rund um die aktuelle Position
  werden dynamisch gesucht. Sie erscheinen in einem eigenen Bereich der Karte,
  als Kartenmarker und als Sensoren. **Im Ausland wechselt sie zur Quelle
  des Landes, in dem der Tracker ist**, ohne zusätzliche Einträge.
- **Optional: Ladestationen für Elektroautos** rund um den Tracker von
  OpenStreetMap und der Bundesnetzagentur (ohne Key), dazu Open Charge Map mit
  optionalem kostenlosem Key. Mit Leistung und Steckertypen, ohne Preise.
- Zwei Datenquellen für Deutschland: **TankPuls** (Standort und Radius) oder
  **InfraNode** (Stadt). Beide benötigen weder Registrierung noch API-Key.
- **Sieben weitere Länder** aus ihren amtlichen Preisregistern: Frankreich,
  Österreich, Italien, Portugal, Spanien, Kroatien und Dänemark, siehe
  [Länder und Datenquellen](#länder-und-datenquellen).
- Beliebige Kombination aus **Super E5**, **Super E10** und **Diesel** für
  Deutschland. Die anderen Länder ergänzen Super 95, Super 98,
  Premium-Diesel, HVO, Autogas und E85, soweit ihre Quelle sie führt.
- Pro Kraftstoff: günstigster Preis im Gebiet mit Name, Adresse und
  Entfernung der Tankstelle sowie der Durchschnittspreis.
- Einzelne Lieblingstankstellen beobachten, jeweils mit Preisen und
  Öffnungsstatus als eigenes Gerät.
- Mehrere Einträge möglich, zum Beispiel "Zuhause" und "Arbeit".
- Mitgelieferte **Lovelace-Karte** als dunkle Preistafel oder im schlichten
  Stil.
- Preise als Marker auf der eingebauten **Karten-Karte** von Home Assistant,
  mit einem Kartendialog in der Dashboard-Karte, der zwischen den
  Kraftstoffarten umschaltet.
- Deutsche und englische Oberfläche und Dokumentation.

## Länder und Datenquellen

**Deutschland** nutzt die Datenquellen TankPuls und InfraNode. Beide beziehen
ihre Preise von der **Markttransparenzstelle für Kraftstoffe (MTS-K)** des
Bundeskartellamts, geliefert über Tankerkönig. Die MTS-K erfasst
ausschließlich Tankstellen in Deutschland.

- Ein Standort im Ausland (zum Beispiel Wien, Zürich, Paris) liefert bei
  TankPuls und InfraNode **keine Tankstellen**. Nimm dafür **Andere
  europäische Länder**.
- Grenznahe Standorte funktionieren, zeigen aber nur die Tankstellen auf
  deutscher Seite.
- InfraNode kennt nur deutsche Städte (84 Großstädte). Eine Stadt wie Wien
  wird abgelehnt.

**Andere Länder** nutzen ihre eigenen amtlichen Quellen. Keine braucht eine
Registrierung oder einen API-Key:

| Land | Quelle | Kraftstoffarten | Hinweise |
| --- | --- | --- | --- |
| Frankreich | data.economie.gouv.fr (DGCCRF) | E10, E5 (SP95), Super 98, Diesel, Autogas, E85 | Zeit der letzten Preisänderung je Sorte |
| Österreich | E-Control Spritpreisrechner | Super 95, Diesel | Live-Dienst, aber ohne Preiszeiten. Höchstens die 10 nächsten Tankstellen je Sorte, den Umkreis wählt der Dienst |
| Italien | MIMIT Osservaprezzi | Super 95, Diesel, Premium-Diesel, HVO, Autogas | Tagesdatei vom Vortag, die Preise sind also nicht live (`source_date`). Es gilt der Preis für Selbstbedienung |
| Portugal | DGEG Preços de Combustíveis | Super 95, Super 98, Diesel, Premium-Diesel, Autogas | Zeit der letzten Preisänderung je Sorte |
| Spanien | Ministerio para la Transición Ecológica | E5, E10, Super 98, Diesel, Premium-Diesel, Autogas, E85 | Die Ministeriumsdatei hat keine Preiszeiten. Weicht auf Gasolina hoy (gleiche Daten, zweimal täglich aktualisiert) aus, solange der Ministeriumsdienst ausfällt. Diese Quelle kennt kein E10 und kein E85 |
| Kroatien | Wirtschaftsministerium (mzoe-gor.hr) | Super 95, Diesel, Autogas | Regulierte Preise ohne Datum, `source_date` zeigt die Änderungszeit der Datei. Bei mehreren Varianten einer Tankstelle gilt der niedrigste Preis |
| Dänemark | OK, Shell, OIL! | Super 95, Diesel, Premium-Diesel | Zeit der letzten Preisänderung je Sorte. Preise in DKK. Einige Ketten fehlen, siehe unten |

- **Einrichten:** Wähle **Andere europäische Länder**, das Land und den
  Standort, siehe [Felder bei anderen Ländern](#felder-bei-anderen-ländern).
- **Währung:** Die Preise erscheinen in der Einheit des Landes, so wie die
  Quelle sie liefert. Dänemark nutzt DKK pro Liter, die anderen € pro Liter.
- **Auf Reisen:** Die [Umkreissuche](#umkreissuche-rund-um-einen-tracker)
  nutzt diese Quellen für jedes Land, in dem der Tracker ist, nicht nur für
  das Land des Eintrags. Das Land wird anhand der Position erkannt, auch
  Deutschland (TankPuls) gehört dazu.
- **Öffnungsstatus:** Diese Quellen sagen nicht, ob eine Tankstelle geöffnet
  ist. Eine Tankstelle mit Preis gilt als geöffnet, der Sensor **Geöffnet** ist
  also an, solange die Tankstelle einen Preis hat.
- **Aktualität:** Die Attribute `price_since` zeigen, seit wann ein Preis gilt.
  Frankreich, Portugal und Dänemark liefern sie je Preis, Italien liefert
  eine Tagesdatei vom Vortag (Attribut `source_date` mit dem Datum der
  Datei). Österreich ist ein Live-Dienst ohne Zeitstempel. Kroatien liefert
  regulierte Preise ohne Datum, `source_date` zeigt dort die
  Änderungszeit der Datei auf dem Server. Spanien liefert in der
  Ministeriumsdatei keine Zeitstempel. Fällt der Ministeriumsdienst aus, liefert
  der Ausweichdienst Gasolina hoy sie (zweimal täglich aktualisiert, gegen 8:00
  und 20:00), und `source_date` zeigt dessen letzte Aktualisierung.
- **Kein Erdgas:** Es wird pro Kilogramm statt pro Liter bepreist und fehlt
  deshalb.
- **Eingabefehler:** In den landesweiten Dateien (alle Länder außer
  Frankreich und Österreich) wird ein Preis unter der Hälfte oder über dem
  Doppelten des landesweiten Medians seiner Sorte ignoriert, zum Beispiel ein
  Dieselpreis von genau 1,000 in der italienischen Datei. Alles andere wird so
  gezeigt, wie die Quelle es liefert.
- **Dänemark:** Nur OK, Shell und OIL! veröffentlichen ihre Preise mit
  Koordinaten. Q8, F24, Circle K und INGO tun das nicht, ihre Tankstellen
  fehlen daher. Die Go'on-Tankstellen (etwa 200) fehlen ebenfalls: Die
  API-Keys, die Go'on verschickt, lehnt der Go'on-Server derzeit selbst ab,
  deshalb gibt es die Option zum Eintragen eines Keys nicht.
- **Wenn eine Quelle ausfällt:** Die letzten Daten bleiben bis zu 6 Stunden
  erhalten, ein kurzer Ausfall macht die Sensoren also nicht unverfügbar. Eine
  ausfallende dänische Kette wird übersprungen, die anderen laufen weiter.

**Nicht verfügbar:** Für Schweden, Norwegen und Finnland gibt es keine
amtliche offene Preisquelle, nur von Nutzern gemeldete Preise ohne klare
Lizenz. Slowenien verlangt Zugangsdaten vom Ministerium, und das Vereinigte
Königreich eine OAuth-Registrierung. Sie sind nicht enthalten.

## Datenquellen im Vergleich

| | TankPuls | InfraNode |
| --- | --- | --- |
| Gebiet festlegen | Standort auf der Karte und Radius (1 bis 25 km) | Stadt aus einer Liste (84 Großstädte) |
| Suchradius | frei wählbar | fest, etwa 5 km um die Stadtmitte |
| Beobachtete Tankstelle außerhalb des Gebiets | wird einzeln nachgeladen | nicht möglich |
| Abfragen pro Aktualisierung | eine pro Kraftstoff | eine |
| Anonymes Limit | 60 Abfragen pro Minute und IP | 300 pro Minute, 6000 pro Stunde |

**Empfehlung:** Nimm TankPuls, wenn du deinen Wohnort, einen Pendelweg oder
einen größeren Umkreis abdecken willst. Nimm InfraNode, wenn dir die
Preise "in der Stadt" genügen und du keine Koordinaten wählen möchtest.
Lies vorher den Abschnitt zu den
[Nutzungsbedingungen](#daten-lizenz-und-nutzungsbedingungen).

## Installation

### Über HACS (benutzerdefiniertes Repository)

Am schnellsten geht es mit dem ersten Knopf oben auf dieser Seite. Er öffnet
das Repository im HACS deines Home Assistant. Oder manuell:
1. HACS öffnen und oben rechts **Benutzerdefinierte Repositories** wählen.
2. `https://github.com/BetaHydri/tankebilliger` eintragen und als Kategorie
   **Integration** wählen.
3. **TankeBilliger** suchen, herunterladen und Home Assistant neu starten.

### Manuell

1. Den Ordner `custom_components/tankebilliger` in das Verzeichnis
   `config/custom_components/` deiner Home-Assistant-Installation kopieren.
2. Home Assistant neu starten.

Voraussetzung ist Home Assistant 2025.1 oder neuer.

## Einrichtung

Mit dem zweiten Knopf oben auf dieser Seite startest du die Einrichtung direkt.
Oder manuell in der Oberfläche:

1. **Einstellungen**, **Geräte & Dienste**, **Integration hinzufügen**.
2. Nach **TankeBilliger** suchen.
3. Datenquelle wählen: **TankPuls**, **InfraNode** oder **Andere europäische
   Länder**.
4. Die Felder ausfüllen (siehe unten) und absenden.

<!-- screenshot: images/config-flow-source.png (Auswahl der Datenquelle) -->

Die Integration prüft beim Absenden, ob die Datenquelle erreichbar ist. Bei
einem Fehler bleibst du im Formular und kannst die Eingaben anpassen.

### Felder bei TankPuls

| Feld | Bedeutung |
| --- | --- |
| Name | Titel des Eintrags und Name des Geräts, zum Beispiel "Zuhause". Er ist Teil der Entitäts-IDs. |
| Standort | Mittelpunkt der Suche. Vorbelegt mit dem Standort deiner Home-Assistant-Installation. Auf der Karte verschiebbar. |
| Suchradius | Umkreis in Kilometern (1 bis 25). Größere Radien liefern mehr Tankstellen, der günstigste Preis wird dadurch tendenziell niedriger. |
| Kraftstoffarten | Eine oder mehrere Sorten. Für jede Sorte entstehen eigene Sensoren. Mindestens eine Sorte ist Pflicht. |
| Aktualisierungsintervall | Abstand der Abfragen in Minuten (5 bis 120, Standard 10). |

<!-- screenshot: images/config-flow-tankpuls.png (Formular TankPuls) -->

### Felder bei InfraNode

| Feld | Bedeutung |
| --- | --- |
| Stadt | Eine der 84 unterstützten Städte. Der Eintrag erhält den Namen der Stadt. |
| Kraftstoffarten | Wie bei TankPuls. |
| Aktualisierungsintervall | Wie bei TankPuls. |

<!-- screenshot: images/config-flow-infranode.png (Formular InfraNode) -->

### Felder bei anderen Ländern

Wähle zuerst das Land und fülle dann aus:

| Feld | Bedeutung |
| --- | --- |
| Name | Titel des Eintrags und Name des Geräts. |
| Standort | Mittelpunkt der Suche. Er muss im gewählten Land liegen. |
| Suchradius | Umkreis in Kilometern (1 bis 25). Österreich wählt den Umkreis selbst. |
| Kraftstoffarten | Nur die Sorten, die die Quelle dieses Landes führt. |
| Aktualisierungsintervall | Wie bei TankPuls. |

Findet sich um den Standort keine Tankstelle, zeigt das Formular einen Fehler.

#### Beispiel: ein fester Suchbereich in einem anderen Land

So geht es für ein Land wie Portugal, Frankreich oder Dänemark:

1. Füge die Integration hinzu und wähle **Weitere europäische Länder
   (amtliche Quellen)**.

   ![Datenquelle wählen](images/integration-add.png)

2. Wähle das Land.

   ![Land wählen](images/integration-region-add.png)

3. Vergib einen Namen, suche eine Stadt oder verschiebe die Markierung auf
   der Karte in den Mittelpunkt des Suchbereichs und stelle Radius und
   Kraftstoffarten ein. Der Standort muss im gewählten Land liegen.

   ![Name, Standort und Radius](images/integration-region-config.png)

4. Die Tankstellen dieses Bereichs erscheinen mit ihren Preisen auf der
   Karten-Karte, hier rund um Lissabon.

   ![Preismarker in Portugal](images/integration-euregion-map.png)

5. Ein neuer Eintrag hat nur seine Kraftstoffarten und den Radius. Alles
   andere, etwa der Tracker, ist noch leer und optional, siehe
   [Optionen nachträglich ändern](#optionen-nachträglich-ändern).

Dieser Eintrag ist ein **fester** Suchbereich, wie dein Zuhause. Du brauchst
nur einen pro Ort, den du dauerhaft beobachten willst. Willst du stattdessen
ein Fahrzeug oder eine Person verfolgen, wähle in den Optionen einen Tracker,
siehe [Umkreissuche rund um einen Tracker](#umkreissuche-rund-um-einen-tracker).
Diese Suche wechselt selbstständig in das Land, in dem der Tracker ist, du
brauchst für die Reise also keinen Eintrag pro Land.

### Mehrere Fahrzeuge mit unterschiedlichem Kraftstoff

Wähle einfach alle benötigten Sorten an, zum Beispiel **Super E10** und
**Diesel**. Die Integration fragt sie gemeinsam ab und legt für jede Sorte
eigene Sensoren an. Du kannst die Auswahl jederzeit in den
[Optionen](#optionen-nachträglich-ändern) ändern.

### Zweiter Standort

Füge die Integration ein weiteres Mal hinzu, zum Beispiel für den
Arbeitsplatz. Gib jedem Eintrag einen eigenen Namen, denn der Name ist Teil
der Entitäts-IDs.

### Mehrere Personen, jede mit eigenem Fahrzeug

Der Tracker der Umkreissuche wird pro Eintrag festgelegt. Für mehrere
Personen in einem Home Assistant legst du pro Person einen Eintrag an, zum
Beispiel **Anna** und **Ben**, mit demselben Heimatstandort und denselben
Kraftstoffarten oder mit anderen. In den Optionen jedes Eintrags wählst du den
eigenen Tracker der Person (eine `person` oder den `device_tracker` ihres
Autos). Jeder Eintrag bekommt ein eigenes Gerät und eigene Sensoren, zum
Beispiel `sensor.anna_gunstigster_diesel_in_der_nahe` und
`sensor.ben_gunstigster_diesel_in_der_nahe`, und bei Bedarf eigene
Ladestationen. Seit 0.9.3 lässt sich derselbe Standort mehrfach anlegen, solange
die Namen verschieden sind. Vorher konnte ein Standort nur einmal angelegt
werden.

### Tipp zum Intervall

Seit dem 1. April 2026 dürfen Preise nur einmal täglich um 12 Uhr steigen,
Senkungen sind jederzeit erlaubt. Ein Intervall von 10 bis 30 Minuten
reicht daher völlig aus. Kürzere Intervalle belasten die kostenlosen
Dienste, ohne dir einen Vorteil zu bringen.

## Optionen nachträglich ändern

**Einstellungen**, **Geräte & Dienste**, **TankeBilliger**, beim Eintrag auf
**Konfigurieren** klicken. Der Screenshot zeigt die Optionen eines frisch
angelegten Eintrags für ein anderes Land, mit noch leeren optionalen
Einstellungen:

![Optionen eines neuen Eintrags](images/integration-configuration.png)

Änderbar sind:

| Option | Bedeutung |
| --- | --- |
| Kraftstoffarten | Sorten hinzufügen oder entfernen. |
| Suchradius | Bei TankPuls und anderen Ländern. |
| Aktualisierungsintervall | Abstand der Abfragen in Minuten. |
| Tankstellen auf der Karte | Anzahl der günstigsten Tankstellen als Marker (0 = aus, Standard 10). |
| Tracker für die Umkreissuche | Optional. Ein Device-Tracker oder eine Person. Schaltet die [Umkreissuche](#umkreissuche-rund-um-einen-tracker) ein. |
| Umkreis der Suche | Umkreis um den Tracker in km (1 bis 25, Standard 5). |
| Zusätzliche Kraftstoffe im Ausland | Optional. Sorten, die rund um den Tracker zusätzlich gesucht werden, wo die Quelle seines Landes sie führt, zum Beispiel HVO oder Premium-Diesel. Siehe [Kraftstoffe im Ausland](#umkreissuche-rund-um-einen-tracker). |
| Ladestationen anzeigen | Optional, standardmäßig aus. Zeigt [Ladestationen](#ladestationen-optional) rund um den Tracker. Braucht den Tracker, keinen Key. |
| Open-Charge-Map-API-Key | Optional, liefert weitere Standorte. Siehe [so bekommst du den Key](#so-bekommst-du-den-optionalen-api-key). |
| NOBIL-API-Key | Optional, liefert das amtliche nordische Register. Siehe [so bekommst du den NOBIL-Key](#so-bekommst-du-den-optionalen-nobil-key-nordische-länder). |
| Beobachtete Tankstellen | Auswahl einzelner Tankstellen aus dem Gebiet. |

Nach dem Speichern lädt sich der Eintrag automatisch neu.

<!-- screenshot: images/options.png (Optionen-Dialog) -->

### Einzelne Tankstellen beobachten

In der Liste **Beobachtete Tankstellen** stehen die Tankstellen deines
Gebiets, sortiert nach Entfernung (maximal die nächsten 150). Für jede
gewählte Tankstelle entsteht ein eigenes Gerät mit

- einem Preissensor je gewählter Kraftstoffart,
- einem Sensor **Geöffnet**.

Hinweise:

- Die Liste ist nur gefüllt, wenn der Eintrag geladen ist und Daten
  geliefert hat. Öffne die Optionen sonst später erneut.
- Bei TankPuls bleiben beobachtete Tankstellen auch dann verfügbar, wenn du
  den Radius verkleinerst. Sie werden dann einzeln abgefragt und fließen
  nicht in "Günstigster" und "Durchschnitt" ein.
- Bei InfraNode muss die Tankstelle in der Stadtliste enthalten sein, sonst
  ist sie nicht verfügbar.
- Entfernst du eine Tankstelle aus der Auswahl, wird ihr Gerät samt
  Entitäten gelöscht.

## Umkreissuche rund um einen Tracker

Bisher war das Suchgebiet fest. Bei der Umkreissuche ist der Mittelpunkt ein
**Device-Tracker oder eine Person**, zum Beispiel dein Auto oder dein Handy.
Die Integration sucht die günstigsten Tankstellen in einem Umkreis um die
aktuelle Position des Trackers, und das Ergebnis wandert mit dir mit. Fährst
du in eine andere Stadt, erscheinen dort die günstigsten Tankstellen mit
aktuellen Preisen.

![Karte mit der Umkreissuche](images/card-nearby-de.png)

### Einrichten

1. **Einstellungen**, **Geräte & Dienste**, **TankeBilliger**,
   **Konfigurieren** öffnen.
2. Einen **Tracker für die Umkreissuche** wählen (jeder `device_tracker` oder
   jede `person`) und den **Umkreis der Suche** festlegen (1 bis 25 km).
3. Speichern. Der Eintrag lädt sich neu und legt für jede gewählte
   Kraftstoffart den Sensor **Günstigster *Sorte* in der Nähe** an, zum
   Beispiel `sensor.zuhause_gunstigster_super_e10_in_der_nahe`.
4. Die Sensoren im neuen Bereich `nearby` zur Karte hinzufügen:

```yaml
type: custom:tankebilliger-card
title: Spritpreise unterwegs
show_navigation: true
nearby:
  - sensor.zuhause_gunstigster_diesel_in_der_nahe
  - sensor.zuhause_gunstigster_super_e10_in_der_nahe
nearby_count: 3
```

Der Bereich listet je Kraftstoffart die günstigsten geöffneten Tankstellen mit
Preis, Adresse, Entfernung vom Tracker, Öffnungszeiten und einem
Navigations-Symbol. `nearby_count` legt fest, wie viele Tankstellen je
Kraftstoffart erscheinen (1 bis 5, Standard 3). Lässt du den Tracker leer,
ist die Umkreissuche wieder aus.

### Was du bekommst

- Den Sensor **Günstigster *Sorte* in der Nähe**. Sein Wert ist der niedrigste
  Preis rund um den Tracker. Die Attribute `nearby_stations` (die fünf
  günstigsten Tankstellen), `tracker`, `tracker_name`, `radius_km`, `average`
  und `stations` kannst du in Automatisierungen nutzen, zum Beispiel für eine
  Benachrichtigung über eine günstige Tankstelle auf deinem Weg.
- Kartenmarker für die günstigsten Tankstellen rund um den Tracker, in
  derselben Quelle `tankebilliger` wie die anderen Marker. Der Kartendialog
  der Karte zeigt auch den Tracker selbst.
- In der Karte erscheint der Bereich als **In der Nähe von *Name des
  Trackers*** mit dem Umkreis.

### So verhält es sich

- **Dynamisch:** Hat sich der Tracker mindestens 1 km bewegt, werden die
  Tankstellen rund um die neue Position gesucht, höchstens alle 2 Minuten.
  Ein fahrendes Auto überflutet den Dienst also nicht. Zusätzlich gilt das
  normale Aktualisierungsintervall.
- **Beim Start:** Die Integration lädt zuerst die Tankstellen des
  Suchgebiets. Umkreissuche und Ladestationen folgen wenige Sekunden später im
  Hintergrund, die Umkreis-Sensoren sind nach einem Start oder Neuladen also
  kurz leer.
- **TankPuls** sucht direkt um den Tracker, auch weit weg von deinem
  Hauptgebiet. **InfraNode** hat keine eigene Radiussuche, daher nutzt die
  Umkreissuche eines InfraNode-Eintrags in Deutschland TankPuls.
- **Im Ausland:** Die Umkreissuche erkennt das Land des Trackers und fragt die
  Quelle dieses Landes (Deutschland, Frankreich, Österreich, Italien,
  Portugal, Spanien, Kroatien, Dänemark). Preise und Einheit folgen ihr, in
  Dänemark zum Beispiel DKK/L. Die Sensor-Attribute `country` und `roaming`
  zeigen, woher die Preise stammen. Länder ohne Quelle, etwa Schweden, zeigen
  nichts. Fällt eine Quelle aus, bleibt das letzte Ergebnis erhalten.
  Österreich wählt den Umkreis selbst und liefert höchstens die 10 nächsten
  Tankstellen je Sorte, der Umkreis ist dort also nicht exakt.
- **Kraftstoffe im Ausland:** Deine gewählten Sorten werden auf die des
  Landes abgebildet. Super E5 und E10 zeigen den Super-95-Preis, wo es nur
  Super 95 gibt (und umgekehrt). Sorten, die ein Land nicht führt, entfallen.
  Wähle **Zusätzliche Kraftstoffe im Ausland** (zum Beispiel HVO oder
  Premium-Diesel), um dafür Sensoren zu bekommen. Sie zeigen Preise, wo die
  Quelle sie führt, und bleiben sonst leer, etwa zu Hause in Deutschland.
- **Zwei getrennte Suchen:** Die Sensoren **Günstigster *Sorte*** und
  **Durchschnitt *Sorte*** nutzen immer den festen Standort des Eintrags und
  den **Suchradius**. Nur die Sensoren **Günstigster *Sorte* in der Nähe**
  folgen dem Tracker und nutzen den **Umkreis der Suche**.
- Ein Tracker ohne GPS (zum Beispiel ein Router-Tracker), der zu Hause ist,
  nutzt den Standort deiner Home-Assistant-Installation. Solange die Position
  unbekannt ist, sagt die Karte das.
- **Datenschutz:** Die Position des Trackers wird als Suchmittelpunkt an
  TankPuls gesendet, auf etwa 100 Meter gerundet. Im Ausland kann sie auch an
  den Dienst des Landes gehen, sofern er nach Position sucht (Frankreich,
  Österreich); die Dateien von Italien, Portugal, Spanien, Kroatien und
  Dänemark werden komplett geladen und in Home Assistant gefiltert. Sonst wird
  nichts gesendet. Wähle keinen Tracker, wenn du das nicht möchtest.

### Auf Reisen im Ausland (Beispiel: Wohnmobil)

Ein Eintrag genügt, zum Beispiel ein deutscher mit dem Tracker deines
Wohnmobils:

1. In den Optionen den Tracker wählen und die Sorten auswählen, die du
   meist tankst, zum Beispiel **Diesel**.
2. Unter **Zusätzliche Kraftstoffe im Ausland** wählen, was du dort zusätzlich
   willst, wo es das gibt, zum Beispiel **Premium-Diesel** und **HVO**. Die
   Integration legt dann die Sensoren **Günstigster Premium-Diesel in der
   Nähe** und **Günstigster HVO in der Nähe** an. Zu Hause in Deutschland
   bleiben sie leer, weil die deutsche Quelle sie nicht führt.
3. Die Sensoren im Bereich `nearby` zur Karte hinzufügen.

So läuft ein Grenzübertritt ab:

- Der Tracker fährt nach Dänemark. Nach wenigen Minuten (höchstens eine
  Abfrage alle 2 Minuten, nach mindestens 1 km Bewegung) wechseln die Sensoren
  zu den dänischen Quellen und zeigen Preise in DKK/L. Der Titel der Karte
  nennt Land und Einheit, zum Beispiel `In der Nähe von Wohnmobil · 5 km ·
  DK · DKK/L`.
- Diesel bleibt Diesel. Super E5 oder E10 zeigen den Super-95-Preis, wo es
  nur Super 95 gibt. Premium-Diesel erscheint, wo das Land ihn führt
  (Italien, Portugal, Spanien, Dänemark mit Shell), HVO nur in Italien.
- Nahe der Grenze wird zuerst die Quelle des eigenen Landes des Eintrags
  gefragt. Hat sie keine Tankstelle im Umkreis, wird das Nachbarland
  versucht.
- Zurück in Deutschland zeigen die Sensoren wieder Euro.

Die Sensoren **Günstigster *Sorte* in der Nähe** führen keine
Langzeitstatistik, weil sich ihre Einheit mit dem Land ändert. Nutze die
Attribute `country` und `roaming` in Automatisierungen, zum Beispiel um nur im
Ausland zu benachrichtigen.

## Ladestationen (optional)

Die Umkreissuche kann auch öffentliche Ladestationen für Elektroautos rund um
den Tracker an. Die Daten kommen aus bis zu vier Quellen, die zusammengeführt
werden. Eine Quelle, die nicht erreichbar ist, wird nur im Log gemeldet und
übersprungen, die anderen arbeiten weiter:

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

![Karte mit Spritpreisen und Ladestationen](images/card-chargers-de.png)

### Der Key ist optional

Ladestationen sind **standardmäßig aus**. Wenn du in den Optionen
**Ladestationen anzeigen** einschaltest, funktionieren sie sofort, ohne Konto
und ohne Key. Der kostenlose Open-Charge-Map-Key liefert nur weitere Standorte.
Lass das Feld leer, wenn du ihn nicht möchtest.

### So bekommst du den optionalen API-Key

1. Öffne
   [openchargemap.org/profile/applications](https://openchargemap.org/profile/applications)
   und melde dich an. Ein kostenloses Konto genügt, du kannst dich dort
   registrieren.
2. Klicke unter **My API Keys** auf **Register an Application**.
3. Fülle das Formular aus (der Name ist dir überlassen, zum Beispiel *Home
   Assistant*) und speichere.
4. Der neue Key erscheint in der Liste in der Spalte **API Key**. Kopiere ihn.

![Open Charge Map: My API Keys mit der Schaltfläche Register an Application](images/ocm-api-keys.png)

### So bekommst du den optionalen NOBIL-Key (nordische Länder)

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

### Einschalten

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

### Was du bekommst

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

### Gut zu wissen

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
  falls du welche eingetragen hast). Die Daten der Bundesnetzagentur werden pro Stadt ohne
  deine Position geladen. Solange die Option aus ist, wird nichts gesendet.
- Ein eingegebener Key wird in der Home-Assistant-Konfiguration der Integration
  gespeichert. Gib Sicherungen deiner Konfiguration nicht an andere weiter.
- Jede Quelle hat ihre eigene Lizenz, siehe Tabelle oben. Die Quellen stehen in
  den Attributen und auf der Karte. Open Charge Map ist ein kostenloser Dienst
  mit einer Fair-Use-Regel, wähle also keine sehr kurzen
  Aktualisierungsintervalle.

## Entitäten

Die Namen hängen von der Sprache ab. Die Entitäts-IDs entstehen aus dem Namen
des Eintrags und dem Sensornamen, zum Beispiel
`sensor.zuhause_gunstigster_super_e10`. Die genaue ID siehst du in den
Entitätseinstellungen.

### Gerät "Name des Eintrags"

| Sensor | Wert | Attribute |
| --- | --- | --- |
| Günstigster *Sorte* | Niedrigster Preis in €/L unter den geöffneten Tankstellen | `fuel`, `station`, `brand`, `address`, `distance_km`, `station_id`, `station_latitude`, `station_longitude`, `open_24h`, `opening_hours`, `price_since`, `average`, `median`, `stations` |
| Durchschnitt *Sorte* | Mittelwert in €/L unter den geöffneten Tankstellen | `fuel`, `median`, `stations` (Anzahl der berücksichtigten Tankstellen) |
| Geöffnete Tankstellen | Anzahl der aktuell geöffneten Tankstellen (Diagnose) | `total_stations`, `retrieved_at` |
| Günstigster *Sorte* in der Nähe | Niedrigster Preis rund um den Tracker, in der Währung des Landes, in dem der Tracker ist (€/L, DKK/L; nur mit Tracker, siehe [Umkreissuche](#umkreissuche-rund-um-einen-tracker)) | `fuel`, `tracker`, `tracker_name`, `tracker_located`, `radius_km`, `country`, `home_country`, `roaming`, `station`, `address`, `distance_km`, `average`, `stations`, `nearby_stations` |
| Ladestationen in der Nähe | Anzahl der Ladestandorte rund um den Tracker (nur mit eingeschalteten [Ladestationen](#ladestationen-optional)) | `chargers`, `tracker`, `tracker_name`, `tracker_located`, `radius_km`, `nearest_distance_km`, `max_power_kw` |

Geschlossene Tankstellen gehen nicht in Günstigster und Durchschnitt ein.
Gibt es keine geöffnete Tankstelle mit Preis, ist der Wert **unbekannt**.

### Gerät "Tankstellenname" (je beobachteter Tankstelle)

| Entität | Wert | Attribute |
| --- | --- | --- |
| Sensor *Sorte* | Preis in €/L | `fuel`, `station`, `brand`, `station_id`, `address`, `distance_km`, `latitude`, `longitude`, `is_open`, `open_24h`, `opening_hours`, `price_since` |
| Binärsensor Geöffnet | an, wenn die Tankstelle geöffnet ist | |

Meldet eine Tankstelle für eine Sorte keinen Preis, ist der zugehörige Sensor
**nicht verfügbar**.

### Kartenmarker (`geo_location`)

Für die günstigsten Tankstellen (Anzahl über **Tankstellen auf der Karte**)
und für alle beobachteten Tankstellen legt die Integration je gewählter
Kraftstoffart eine `geo_location`-Entität an. Mit einem Tracker für die
[Umkreissuche](#umkreissuche-rund-um-einen-tracker) bekommen auch die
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

## Dashboard-Karte

Die Integration bringt eine eigene Lovelace-Karte mit,
`custom:tankebilliger-card`.
Sie wird automatisch geladen, es ist nichts zu installieren. Sie zeigt

- den günstigsten Preis je Kraftstoff wie auf einer Preistafel,
- wie viel günstiger er als der Durchschnitt des Gebiets ist,
- deine Lieblingstankstellen mit Öffnungsstatus, der beste Preis hervorgehoben,
- die günstigsten Tankstellen rund um dein Auto oder Handy (neu, siehe
  [Umkreissuche](#umkreissuche-rund-um-einen-tracker)).

```yaml
type: custom:tankebilliger-card
title: Spritpreise
entities:
  - sensor.zuhause_gunstigster_super_e10
  - sensor.zuhause_gunstigster_diesel
stations:
  - sensor.aral_riehler_strasse_super_e10
  - sensor.aral_riehler_strasse_diesel
```

| Preistafel | Schlichter Stil | Lieblingstankstellen |
| --- | --- | --- |
| ![Preistafel](images/card-pylon-de.png) | ![Schlicht](images/card-plain-de.png) | ![Tankstellen](images/card-stations-de.png) |

Vollständige Dokumentation mit allen Optionen:
[docs/card.de.md](docs/card.de.md).

Öffnungszeiten und Trend: Eine Tankstelle zeigt "Schließt um 20:30", "Öffnet
um 06:00" oder "24/7" (nur Datenquelle TankPuls), und ein kleiner roter Pfeil
nach oben oder grüner Pfeil nach unten zeigt, dass der Preis gestiegen oder
gesunken ist. Der Pfeil stammt aus dem Verlauf im Home-Assistant-Recorder und
braucht keine zusätzlichen Anfragen. Mit der Maus siehst du den alten Preis.
Mit `show_hours: false` und `show_trend: false` schaltest du beides ab.

Optionale Navigation: Mit `show_navigation: true` bekommt jede Tankstelle ein
kleines Navigations-Symbol. Ein Tipp öffnet die Route zur Tankstelle in
Google Maps,
auf einem iPhone oder iPad in Apple Karten (`navigation_provider: auto`, auch
`google` oder `apple`). Auf dem Handy startet das die Karten-App. Ziel ist die
GPS-Position der Tankstelle. Erst beim Tippen auf das Symbol wird etwas an
Google oder Apple gesendet.

![Karte mit Navigations-Symbolen](images/card-navigation-de.png)

<!-- screenshot: images/dashboard.png (dein echtes Dashboard) -->

## Preise auf der Karte

Die Integration erzeugt Kartenmarker (siehe [Entitäten](#entitäten)), die den
Preis als Button zeigen. Füge sie mit der Quelle `tankebilliger` zu einer
**Karten**-Karte hinzu:

```yaml
type: map
auto_fit: true
geo_location_sources:
  - tankebilliger
entities:
  - zone.home
```

In der Dashboard-Karte öffnet ein Klick auf den Stationsnamen einen
Kartendialog mit diesen Markern, zentriert auf die Tankstelle. Schaltflächen
oben wechseln die Kraftstoffart. Eine normale Karten-Karte zeigt die Marker
aller Kraftstoffarten gleichzeitig, an einer Tankstelle können deshalb
mehrere Buttons übereinander liegen.

Im Kartendialog ist die geöffnete Tankstelle oder der Ladestandort mit einem
orangen Ring markiert und wird nie in einer Gruppe versteckt, du findest sie
also sofort. Ein Klick auf einen anderen Marker verschiebt den Ring. In
älteren Home-Assistant-Versionen mit Leaflet-Karte wachsen die Marker
zusätzlich mit der Zoomstufe. Ein Klick auf einen Marker zeigt unter der
Karte ein Detailfeld
statt des Verlaufsdialogs. Bei einer Tankstelle enthält es Preise, Adresse,
Entfernung, Öffnungszeiten, die Zeit seit dem Preis und einen
Navigationslink. Bei einem Ladestandort enthält es Betreiber, Adresse,
Entfernung, Leistung (AC und DC), Anzahl der Ladepunkte, Anschlüsse,
Kosten und Zugang. Der Name eines Ladestandorts in der Kartenliste öffnet
eine Karte, die auf diesen Standort zentriert ist. Listen die Ladestandorte
AC- und DC-Anschlüsse, filtern Buttons über dieser Karte die Marker (AC + DC,
DC oder AC), wie die Kraftstoff-Buttons. Das Detailfeld gibt es
nur im Dialog der Karte, nicht in einer normalen Karten-Karte.

Marker, die nah beieinander liegen, fasst die Karte zu Gruppen zusammen
(Clustering). Eine Gruppe zeigt statt der Preise die Kürzel der Tankstellen,
zum Beispiel "ESD ESS ESS +5". Mit der Cluster-Schaltfläche oben rechts in
der Karte (das gepunktete Symbol unter den Zoom-Knöpfen) schaltest du das
Clustering aus, dann zeigt jeder Marker seinen Preis. In einer Karten-Karte
kannst du stattdessen `cluster: false` setzen.

![Kartendialog mit Preismarkern](images/map-markers-de.png)

Die Karte ist die eingebaute Karten-Karte von Home Assistant, Kacheln und
Stil folgen also deiner Installation. Der Screenshot ist eine Illustration
mit Beispieldaten aus Köln. Der kleine Link unter der Karte öffnet den
Standort in Google Maps, aber erst bei einem Klick.

Auch einzelne Preissensoren lassen sich auf einer Karten-Karte platzieren, da
sie die Attribute `latitude` und `longitude` haben:

```yaml
type: map
auto_fit: true
entities:
  - entity: sensor.aral_riehler_strasse_super_e10
    label_mode: state
  - entity: sensor.total_holzmarkt_super_e10
    label_mode: state
  - zone.home
```

Weitere Tipps in
[docs/card.de.md](docs/card.de.md#preise-auf-der-home-assistant-karte).

## Beispiele

### Benachrichtigung, wenn Diesel günstig ist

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

## Häufige Fragen

**Funktioniert die Integration im Ausland?**
Ja, in Frankreich, Österreich, Italien, Portugal, Spanien, Kroatien und
Dänemark, siehe [Länder und Datenquellen](#länder-und-datenquellen). TankPuls
und InfraNode decken nur Deutschland ab.

**Gibt es HVO-Diesel?**
Nur in Italien. Die italienische Datei führt HVO, deshalb wird es dort als
Kraftstoffart angeboten. Keine andere Länderquelle führt es.

**Funktionieren Ladestationen im Ausland?**
OpenStreetMap und Open Charge Map decken auch andere Länder ab. Das Register
der Bundesnetzagentur gilt nur für Deutschland, ein länderspezifisches
Register ist nicht ergänzt. Im Ausland ist das noch nicht getestet.

**Wie finde ich Tankstellen, während ich unterwegs bin?**
Wähle in den Optionen dein Auto oder Handy als Tracker, siehe
[Umkreissuche rund um einen Tracker](#umkreissuche-rund-um-einen-tracker). Die
Tankstellen rund um die aktuelle Position werden dynamisch gesucht.

**Kann ich Ladestationen für Elektroautos und deren Preise sehen?**
Ladestationen ja, Preise nein. Siehe [Ladestationen](#ladestationen-optional).
Die Preise hängen vom Anbieter und vom Tarif ab, und es gibt dafür keine freie,
einheitliche Quelle.

**Kann ich sehen, ob ein Ladepunkt frei ist?**
Nein. Die Datenquellen kennen nur Standort, Leistung und Anschlüsse. Den
Live-Status gibt es nur pro Betreiber und mit Registrierung, deshalb ist er
nicht enthalten. Falls es eine einfachere Methode gibt, kann er später
ergänzt werden.

**Brauche ich für die Ladestationen ein Konto?**
Nein. OpenStreetMap und die Bundesnetzagentur brauchen weder Konto noch Key.
Ein kostenloser Open-Charge-Map-API-Key ist optional und liefert weitere
Standorte, siehe
[so bekommst du den Key](#so-bekommst-du-den-optionalen-api-key).

**Warum sehe ich eine Ladestation nicht?**
Prüfe, ob **Ladestationen anzeigen** an ist, ein Tracker gewählt ist und der
Sensor in der Liste `chargers` der Karte steht. Senke `charger_min_power` oder
erhöhe `charger_count` und den Umkreis. Nicht erreichbare Quellen stehen als
Warnung im Log, siehe [Fehlerbehebung](#fehlerbehebung).

**Kann ich Super Plus, Premium-Diesel, Autogas oder Erdgas sehen?**
In Deutschland nein. Die Tankstellen melden gesetzlich nur Super E5, Super E10
und Diesel an die MTS-K, deshalb enthalten TankPuls und InfraNode nur diese
drei Sorten. Die Quellen der anderen Länder ergänzen Super 98, Premium-Diesel,
Autogas, E85 und (in Italien) HVO, soweit sie diese führen. Erdgas gibt es
nirgends, weil es pro Kilogramm bepreist wird.

**Warum weicht der Preis von der Anzeige an der Tankstelle ab?**
Die MTS-K erhält die Preise von den Betreibern. Zwischen Preisänderung und
Anzeige in Home Assistant können einige Minuten liegen.

**Warum ist der Durchschnitt bei InfraNode kein Stadtdurchschnitt?**
InfraNode betrachtet nur den Umkreis von etwa 5 km um die Stadtmitte.
Günstigster und Durchschnitt gelten daher nur für diesen Umkreis.

**Kann ich Preisverläufe sehen?**
Home Assistant speichert die Sensorwerte im Verlauf und in den
Langzeitstatistiken, sodass die Standardkarten für Verlauf und Statistik
funktionieren.

**Entstehen Kosten?**
Nein. Beide Dienste sind in der hier genutzten Form kostenlos und ohne
Registrierung.

## Fehlerbehebung

| Meldung oder Symptom | Ursache und Lösung |
| --- | --- |
| "Verbindung zum Dienst fehlgeschlagen" | Internetverbindung von Home Assistant prüfen. Der Dienst kann kurz gestört sein, später erneut versuchen. |
| "Anfragelimit erreicht" | Zu viele Abfragen von deiner IP-Adresse. Intervall erhöhen, mehrere Einträge mit gleicher Quelle sparsam einsetzen. |
| "Unbekannte Stadt" | Die Stadt ist bei InfraNode nicht vorhanden. Aus der Liste wählen oder TankPuls nutzen. |
| Sensor "Günstigster" ist unbekannt | Im Gebiet gibt es keine geöffnete Tankstelle mit Preis für die Sorte. Radius vergrößern. |
| "Im gewählten Land wurden um diesen Standort keine Tankstellen gefunden." | Im gewählten Land gibt es um den Standort keine Tankstelle mit Preis. Prüfe, ob der Standort in diesem Land liegt, oder vergrößere den Radius. |
| Beobachtete Tankstelle nicht verfügbar | Die Tankstelle meldet für die Sorte keinen Preis, oder sie liegt bei InfraNode nicht in der Stadtliste. |
| Die Auswahl der Tankstellen ist leer | Der Eintrag ist noch nicht geladen. Einige Sekunden warten und die Optionen erneut öffnen. |
| "NOBIL hat den API-Key abgelehnt" | Prüfe, ob du den ganzen Key kopiert hast, den du nach der Registrierung auf [info.nobil.no/api](https://info.nobil.no/api) von NOBIL bekommen hast. |
| "Open Charge Map hat den API-Key abgelehnt" | Prüfe, ob du den ganzen Key von [openchargemap.org/profile/applications](https://openchargemap.org/profile/applications) kopiert hast. Registriere dort bei Bedarf eine neue Anwendung. |
| "Für Ladestationen einen Tracker wählen" | Ladestationen brauchen einen Tracker. Wähle in den Optionen einen aus. |
| Die Karte wird nicht gefunden | Home Assistant neu starten und die Seite mit `Strg+F5` neu laden, siehe [docs/card.de.md](docs/card.de.md#installation). |

Fehlermeldungen findest du unter **Einstellungen**, **System**, **Protokolle**.
Für mehr Details kann das Debug-Protokoll aktiviert werden:

```yaml
logger:
  logs:
    custom_components.tankebilliger: debug
```

## Daten, Lizenz und Nutzungsbedingungen

- **Quelle der Preise:** Markttransparenzstelle für Kraftstoffe (MTS-K) beim
  Bundeskartellamt, bezogen über [Tankerkönig](https://www.tankerkoenig.de)
  unter der Lizenz CC BY 4.0. Die Quelle wird in den Attributen der Sensoren
  genannt und muss bei Veröffentlichungen angegeben werden.
- **Zweckbindung:** Die Daten dienen der Verbraucherinformation. Die Nutzung
  durch die Mineralölwirtschaft ist ausgeschlossen (§ 6 MTSKraftV). Die
  Integration ist für den privaten Gebrauch gedacht.
- **TankPuls:** Anonyme Nutzung mit Limits laut
  [TankPuls-Dokumentation](https://api.tankpuls.de/docs).
- **InfraNode:** Laut
  [InfraNode](https://infranode.dev/daten/spritpreise-api/) gelten zusätzlich
  die Bedingungen der Datenquelle, unter anderem "Abruf nur bei tatsächlicher
  Nutzeraktion, kein automatisierter Dauerabruf im Hintergrund und keine
  dauerhafte Speicherung der Preise". Eine regelmäßige Aktualisierung in
  Home Assistant lässt sich damit streng genommen nicht vereinbaren. Nutze
  InfraNode daher mit einem langen Intervall oder bevorzuge TankPuls.
- **Andere Länder:** Die Preise stammen von den Diensten in
  [Länder und Datenquellen](#länder-und-datenquellen). Frankreich nutzt die
  Licence Ouverte 2.0, Italien die IODL 2.0. Die Quelle wird in den Attributen
  der Sensoren und auf der Karte genannt. Für die übrigen Länder gelten die
  Bedingungen des jeweiligen Dienstes. Die Integration ruft die Daten nur im
  eingestellten Intervall ab. In Dänemark sind es die Preise, die die Ketten
  gesetzlich veröffentlichen müssen. Ist der spanische Ministeriumsdienst nicht
  erreichbar, nutzt Spanien Gasolina hoy (preciosgasolina.es, CC BY 4.0, mit den
  Daten des Ministeriums), das dann in der Quellenangabe genannt wird.
- **Ladestationen (optional):** Nur genutzt, wenn du sie einschaltest.
  OpenStreetMap-Daten stehen unter der ODbL, das Register der
  Bundesnetzagentur unter CC BY 4.0 (geliefert von InfraNode). Open Charge Map
  ist optional und hat je nach Datenanbieter gemischte Lizenzen, zum Beispiel
  CC BY-SA 4.0. Für dessen API-Key gelten die
  [Nutzungsbedingungen von Open Charge Map](https://openchargemap.org/site/about/terms)
  und die Fair-Use-Regel. NOBIL (Enova), ebenfalls optional, steht unter
  CC BY 4.0.
- **Dieses Projekt:** MIT-Lizenz, siehe [LICENSE](LICENSE).

Die Integration ist ein inoffizielles Projekt und steht in keiner Verbindung
zu den genannten Diensten.

## Entwicklung

Die Schicht für die Datenquellen (`api.py`) hängt nicht von Home Assistant
ab und kann eigenständig getestet werden.

```powershell
python -m venv $env:TEMP\tankebilliger-venv
& $env:TEMP\tankebilliger-venv\Scripts\python.exe -m pip install aiohttp pytest
& $env:TEMP\tankebilliger-venv\Scripts\python.exe -m pytest tests
& $env:TEMP\tankebilliger-venv\Scripts\python.exe tests/smoke_live.py
& $env:TEMP\tankebilliger-venv\Scripts\python.exe tests/smoke_countries.py FR AT
```

`smoke_live.py` ruft die echten Dienste auf und gibt Beispieldaten aus.
`smoke_countries.py` tut das für die Länderquellen, auf Wunsch für einzelne
Ländercodes. Die
Karte lässt sich offline mit `tests/card-preview.html` ansehen (Ordner mit
`python -m http.server` bereitstellen und die Seite öffnen, `?lang=de` wechselt
die Sprache).

Screenshots gehören in den Ordner [images/](images/README.md).

## See Also

- [Kartendokumentation](docs/card.de.md)
- [Changelog](CHANGELOG.md)
- [TankPuls API](https://api.tankpuls.de/docs)
- [InfraNode Spritpreise-API](https://infranode.dev/daten/spritpreise-api/)
- [Tankerkönig](https://www.tankerkoenig.de)
- [Open Charge Map API](https://openchargemap.io/develop/api)
