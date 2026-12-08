# Umkreissuche rund um einen Tracker

[English](nearby-search.md) | Deutsch

Das Suchgebiet fährt mit deinem Auto oder Handy mit, auch in andere Länder.
Zurück zur [Dokumentationsübersicht](README.de.md).

## Inhaltsverzeichnis

- [Einrichten](#einrichten)
- [Was du bekommst](#was-du-bekommst)
- [So verhält es sich](#so-verhält-es-sich)
- [Auf Reisen im Ausland (Beispiel: Wohnmobil)](#auf-reisen-im-ausland-beispiel-wohnmobil)

Bisher war das Suchgebiet fest. Bei der Umkreissuche ist der Mittelpunkt ein
**Device-Tracker oder eine Person**, zum Beispiel dein Auto oder dein Handy.
Die Integration sucht die günstigsten Tankstellen in einem Umkreis um die
aktuelle Position des Trackers, und das Ergebnis wandert mit dir mit. Fährst
du in eine andere Stadt, erscheinen dort die günstigsten Tankstellen mit
aktuellen Preisen.

![Karte mit der Umkreissuche](../images/card-nearby-de.png)

## Einrichten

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

## Was du bekommst

- Den Sensor **Günstigster *Sorte* in der Nähe**. Sein Wert ist der niedrigste
  Preis rund um den Tracker. Die Attribute `nearby_stations` (die fünf
  günstigsten Tankstellen), `nearby_stations_by_distance` (die fünf nächsten
  Tankstellen), `tracker`, `tracker_name`, `radius_km`, `average`
  und `stations` kannst du in Automatisierungen nutzen, zum Beispiel für eine
  Benachrichtigung über eine günstige Tankstelle auf deinem Weg.
- Kartenmarker für die günstigsten Tankstellen rund um den Tracker, in
  derselben Quelle `tankebilliger` wie die anderen Marker. Der Kartendialog
  der Karte zeigt auch den Tracker selbst.
- In der Karte erscheint der Bereich als **In der Nähe von *Name des
  Trackers*** mit dem Umkreis.

## So verhält es sich

- **Dynamisch:** Hat sich der Tracker mindestens 1 km bewegt, werden die
  Tankstellen rund um die neue Position gesucht, höchstens alle 2 Minuten.
  Ein fahrendes Auto überflutet den Dienst also nicht. Zusätzlich gilt das
  normale Aktualisierungsintervall. Die Zusatzsorten in Deutschland (Super 98,
  Super 100, Premium-Diesel, HVO, Autogas) werden während der Fahrt höchstens
  alle 5 Minuten abgefragt; Tankstellen ohne bekannten Preis dafür warten auf
  die nächste Abfrage. Etwa 3 Minuten nach dem Halt des Trackers folgt eine
  weitere Abfrage mit frischen Preisen.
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

## Auf Reisen im Ausland (Beispiel: Wohnmobil)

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
