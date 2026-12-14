# Länder und Datenquellen

[English](countries.md) | Deutsch

Welche Länder TankeBilliger abdeckt und woher die Preise kommen. Zurück zur
[Dokumentationsübersicht](README.de.md).

## Inhaltsverzeichnis

- [Abgedeckte Länder](#abgedeckte-länder)
- [Datenquellen im Vergleich](#datenquellen-im-vergleich)

## Abgedeckte Länder

**Deutschland** nutzt die Datenquellen TankPuls, InfraNode und Tankerkönig.
Alle beziehen ihre Preise von der **Markttransparenzstelle für Kraftstoffe
(MTS-K)** des Bundeskartellamts, geliefert über Tankerkönig. Die MTS-K erfasst
ausschließlich Tankstellen in Deutschland. Super 98, Super 100, Premium-Diesel,
HVO und Autogas kommen von Mehr-Tanken, siehe die [FAQ](faq.de.md). TankPuls
und InfraNode brauchen keinen Key, Tankerkönig braucht einen kostenlosen
persönlichen Key und springt auch für TankPuls ein. Was ohne Key geht und was
erst mit, steht auf der Seite [API-Keys](api-keys.de.md).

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
  Standort, siehe [Felder bei anderen Ländern](setup.de.md#felder-bei-anderen-ländern).
- **Währung:** Die Preise erscheinen in der Einheit des Landes, so wie die
  Quelle sie liefert. Dänemark nutzt DKK pro Liter, die anderen € pro Liter.
- **Auf Reisen:** Die [Umkreissuche](nearby-search.de.md)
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
Ladestationen sind anders, siehe [Ladestationen](charging-stations.de.md).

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
Lies vorher die [Nutzungsbedingungen](data-license.de.md).
