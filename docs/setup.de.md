# Installation und Einrichtung

[English](setup.md) | Deutsch

Wie du TankeBilliger installierst, in Home Assistant hinzufügst und die
Optionen änderst. Zurück zur [Dokumentationsübersicht](README.de.md).

## Inhaltsverzeichnis

- [Installation](#installation)
- [Einrichtung](#einrichtung)
- [Optionen nachträglich ändern](#optionen-nachträglich-ändern)
- [Einzelne Tankstellen beobachten](#einzelne-tankstellen-beobachten)

## Installation

### Über HACS (benutzerdefiniertes Repository)

Am schnellsten geht es mit dem ersten Knopf oben auf der
[Hauptseite](../README.de.md). Er öffnet das Repository im HACS deines Home
Assistant. Oder manuell:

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

Mit dem zweiten Knopf oben auf der [Hauptseite](../README.de.md) startest du
die Einrichtung direkt. Oder manuell in der Oberfläche:

1. **Einstellungen**, **Geräte & Dienste**, **Integration hinzufügen**.
2. Nach **TankeBilliger** suchen.
3. Datenquelle wählen: **TankPuls**, **Tankerkönig** (braucht einen
   kostenlosen Key), **InfraNode** oder **Andere europäische Länder**. Welche
   Quelle einen Key braucht und was ein Key ergänzt, steht auf der Seite
   [API-Keys](api-keys.de.md).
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
| Kraftstoffarten | Eine oder mehrere Sorten. Für jede Sorte entstehen eigene Sensoren. Mindestens eine Sorte ist Pflicht. Super 98, Super 100, Premium-Diesel, HVO und Autogas kommen von Mehr-Tanken, siehe die [FAQ](faq.de.md#kann-ich-super-plus-premium-diesel-autogas-oder-erdgas-sehen). |
| Aktualisierungsintervall | Abstand der Abfragen in Minuten (5 bis 120, Standard 10). |

<!-- screenshot: images/config-flow-tankpuls.png (Formular TankPuls) -->

### Felder bei Tankerkönig

Dieselben Felder wie bei TankPuls (der Suchradius beträgt höchstens 25 km),
dazu:

| Feld | Bedeutung |
| --- | --- |
| Tankerkönig-API-Key | Pflicht. Der kostenlose persönliche Key von Tankerkönig. Siehe [so bekommst du den Key](api-keys.de.md#so-bekommst-du-den-tankerkönig-key). Der Key wird beim Absenden geprüft. |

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

   ![Datenquelle wählen](../images/integration-add.png)

2. Wähle das Land.

   ![Land wählen](../images/integration-region-add.png)

3. Vergib einen Namen, suche eine Stadt oder verschiebe die Markierung auf
   der Karte in den Mittelpunkt des Suchbereichs und stelle Radius und
   Kraftstoffarten ein. Der Standort muss im gewählten Land liegen.

   ![Name, Standort und Radius](../images/integration-region-config.png)

4. Die Tankstellen dieses Bereichs erscheinen mit ihren Preisen auf der
   Karten-Karte, hier rund um Lissabon.

   ![Preismarker in Portugal](../images/integration-euregion-map.png)

5. Ein neuer Eintrag hat nur seine Kraftstoffarten und den Radius. Alles
   andere, etwa der Tracker, ist noch leer und optional, siehe
   [Optionen nachträglich ändern](#optionen-nachträglich-ändern).

Dieser Eintrag ist ein **fester** Suchbereich, wie dein Zuhause. Du brauchst
nur einen pro Ort, den du dauerhaft beobachten willst. Willst du stattdessen
ein Fahrzeug oder eine Person verfolgen, wähle in den Optionen einen Tracker,
siehe [Umkreissuche rund um einen Tracker](nearby-search.de.md).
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

![Optionen eines neuen Eintrags](../images/integration-configuration.png)

Änderbar sind:

| Option | Bedeutung |
| --- | --- |
| Kraftstoffarten | Sorten hinzufügen oder entfernen. |
| Suchradius | Bei TankPuls und anderen Ländern. |
| Aktualisierungsintervall | Abstand der Abfragen in Minuten. |
| Tankstellen auf der Karte | Anzahl der günstigsten Tankstellen als Marker (0 = aus, Standard 10). |
| Tracker für die Umkreissuche | Optional. Ein Device-Tracker oder eine Person. Schaltet die [Umkreissuche](nearby-search.de.md) ein. |
| Umkreis der Suche | Umkreis um den Tracker in km (1 bis 25, Standard 5). |
| Zusätzliche Kraftstoffe im Ausland | Optional. Sorten, die rund um den Tracker zusätzlich gesucht werden, wo die Quelle seines Landes sie führt, zum Beispiel HVO oder Premium-Diesel. Siehe [Kraftstoffe im Ausland](nearby-search.de.md#so-verhält-es-sich). |
| Ladestationen anzeigen | Optional, standardmäßig aus. Zeigt [Ladestationen](charging-stations.de.md) rund um den Tracker. Braucht den Tracker, keinen Key. |
| Tankerkönig-API-Key | Pflicht bei Einträgen vom Typ Tankerkönig, bei den anderen optional. Mit Key springt Tankerkönig ein, wenn TankPuls nicht antwortet. Siehe [so bekommst du den Key](api-keys.de.md#so-bekommst-du-den-tankerkönig-key). Der Key wird beim Speichern geprüft. |
| TankPuls-API-Key | Optional. TankPuls hat den anonymen Zugriff gesperrt, deshalb springt Mehr-Tanken ein, siehe die [FAQ](faq.de.md#warum-nennt-die-quellenangabe-mehr-tanken-für-die-hauptsorten). Mit einem Key von TankPuls nutzt die Integration wieder TankPuls. Der Key wird beim Speichern geprüft. |
| Open-Charge-Map-API-Key | Optional, liefert weitere Standorte. Siehe [so bekommst du den Key](charging-stations.de.md#so-bekommst-du-den-optionalen-api-key). |
| NOBIL-API-Key | Optional, liefert das amtliche nordische Register. Siehe [so bekommst du den NOBIL-Key](charging-stations.de.md#so-bekommst-du-den-optionalen-nobil-key-nordische-länder). |
| Beobachtete Tankstellen | Auswahl einzelner Tankstellen aus dem Gebiet. |

Nach dem Speichern lädt sich der Eintrag automatisch neu.

<!-- screenshot: images/options.png (Optionen-Dialog) -->

## Einzelne Tankstellen beobachten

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
