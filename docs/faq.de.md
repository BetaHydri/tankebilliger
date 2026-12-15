# Häufige Fragen und Fehlerbehebung

[English](faq.md) | Deutsch

Zurück zur [Dokumentationsübersicht](README.de.md).

## Inhaltsverzeichnis

- [Häufige Fragen](#häufige-fragen)
- [Fehlerbehebung](#fehlerbehebung)

## Häufige Fragen

**Funktioniert die Integration im Ausland?**
Ja, in Frankreich, Österreich, Italien, Portugal, Spanien, Kroatien und
Dänemark, siehe [Länder und Datenquellen](countries.de.md). TankPuls
und InfraNode decken nur Deutschland ab.

**Gibt es HVO-Diesel?**
Ja, in Deutschland (HVO100 von Mehr-Tanken, siehe unten) und in Italien (die
italienische Datei führt es). Keine andere Länderquelle führt es.

**Funktionieren Ladestationen im Ausland?**
OpenStreetMap und Open Charge Map decken auch andere Länder ab. Das Register
der Bundesnetzagentur gilt nur für Deutschland. Für Norwegen, Schweden und
Finnland ergänzt der optionale NOBIL-Key das amtliche Register. Im Ausland ist
das noch nicht getestet.

**Wie finde ich Tankstellen, während ich unterwegs bin?**
Wähle in den Optionen dein Auto oder Handy als Tracker, siehe
[Umkreissuche rund um einen Tracker](nearby-search.de.md). Die
Tankstellen rund um die aktuelle Position werden dynamisch gesucht.

**Kann ich Ladestationen für Elektroautos und deren Preise sehen?**
Ladestationen ja, Preise nein. Siehe [Ladestationen](charging-stations.de.md).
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
[so bekommst du den Key](charging-stations.de.md#so-bekommst-du-den-optionalen-api-key).

**Warum sehe ich eine Ladestation nicht?**
Prüfe, ob **Ladestationen anzeigen** an ist, ein Tracker gewählt ist und der
Sensor in der Liste `chargers` der Karte steht. Senke `charger_min_power`,
leere oder erweitere `charger_types` (die Option blendet Standorte ohne einen
Anschluss dieser Typen aus) oder erhöhe `charger_count` und den Umkreis. Nicht
erreichbare Quellen stehen als Warnung im Log, siehe
[Fehlerbehebung](#fehlerbehebung).

**Kann ich Super Plus, Premium-Diesel, Autogas oder Erdgas sehen?**
In Deutschland ja, außer Erdgas. Die Tankstellen melden gesetzlich nur Super
E5, Super E10 und Diesel an die MTS-K, deshalb enthalten TankPuls und InfraNode
nur diese drei Sorten. Wählst du bei einem deutschen Eintrag **Super 98**,
**Super 100**, **Premium-Diesel**, **HVO** oder **Autogas**, ergänzt die
Integration sie von [Mehr-Tanken](https://www.mehr-tanken.de) (ohne Key).
Diese Preise melden die Tankstellen, das Mehr-Tanken-Team oder Nutzer, sie sind
**keine MTS-K-Daten**: Sie sind lückenhafter und können älter sein. Preise, die
älter als 7 Tage sind, werden nicht angezeigt, und `price_since` nennt den
Meldezeitpunkt. Premium-Diesel ist das günstigste der Markenprodukte (V-Power
Diesel, Ultimate Diesel, Excellium und weitere), Super 100 das günstigste aus
Ultimate 102, V-Power Racing und Super 100. Die Quellen der anderen Länder ergänzen Super 98, Premium-Diesel,
Autogas, E85 und (in Italien) HVO, soweit sie diese führen. Erdgas gibt es
nirgends, weil es pro Kilogramm bepreist wird.

**Warum nennt die Quellenangabe Mehr-Tanken für die Hauptsorten?**
TankPuls hat den anonymen Zugriff gesperrt (HTTP 403, im Log steht
"TankPuls is not available"). Solange TankPuls nicht antwortet, holen
TankPuls-Einträge, die Umkreissuche und das Roaming in Deutschland E5, E10 und
Diesel von Mehr-Tanken. Es sind dieselben MTS-K-Preise (nur Tankstellen und
Preise aus der MTS-K, mit ihrem Meldezeitpunkt), aber ohne Öffnungszeiten und
mit dem Markennamen als Stationsname. Alle 15 Minuten wird TankPuls erneut
gefragt. Beobachtete Tankstellen außerhalb des Suchradius sind in dieser
Zeit nicht verfügbar. Ein kostenloser Tankerkönig-Key vermeidet das: Mit ihm
springt Tankerkönig vor Mehr-Tanken ein, mit beobachteten Tankstellen und den
Öffnungszeiten, die es hat (etwa die Hälfte der Tankstellen), siehe
[API-Keys](api-keys.de.md). Einen Key von TankPuls
(admin@tankpuls.de) trägst du in den Optionen bei **TankPuls-API-Key** ein. Die
Integration prüft ihn dabei direkt bei TankPuls.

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
| Die Karte wird nicht gefunden | Home Assistant neu starten und die Seite mit `Strg+F5` neu laden, siehe [card.de.md](card.de.md#installation). |

Fehlermeldungen findest du unter **Einstellungen**, **System**, **Protokolle**.
Für mehr Details kann das Debug-Protokoll aktiviert werden:

```yaml
logger:
  logs:
    custom_components.tankebilliger: debug
```
