# Preise auf der Karte

[English](map.md) | Deutsch

Die Preismarker auf der Karten-Karte von Home Assistant und im Kartendialog
der Dashboard-Karte anzeigen. Zurück zur
[Dokumentationsübersicht](README.de.md).

Die Integration erzeugt Kartenmarker (siehe [Entitäten](entities.de.md)), die
den Preis als Button zeigen. Füge sie mit der Quelle `tankebilliger` zu einer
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

![Kartendialog mit Preismarkern](../images/map-markers-de.png)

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

Weitere Tipps in [card.de.md](card.de.md#preise-auf-der-home-assistant-karte).
