# TankeBilliger

[English](README.md) | Deutsch

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=BetaHydri&repository=tankebilliger&category=integration)
[![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=tankebilliger)

Aktuelle Spritpreise für Deutschland und sieben weitere europäische Länder
direkt in Home Assistant. Die Integration zeigt dir die günstigste Tankstelle
in deiner Umgebung, den Durchschnittspreis und die Preise ausgewählter
Tankstellen. Eine fertige Dashboard-Karte ist enthalten, und die Preise lassen
sich auch auf der eingebauten Karte anzeigen. Optional: Ladestationen für
Elektroautos.

![TankeBilliger-Karte](images/card-pylon-de.png)

## Highlights

- **Umkreissuche rund um einen Tracker:** Wähle dein Auto oder Handy und einen
  Umkreis. Die günstigsten Tankstellen rund um die aktuelle Position werden
  live gesucht, **auch im Ausland**. Ideal für eine Wohnmobilreise.
  [Mehr](docs/nearby-search.de.md)
- **Acht Länder:** Deutschland sowie Frankreich, Österreich, Italien,
  Portugal, Spanien, Kroatien und Dänemark aus ihren amtlichen
  Preisregistern, ohne Key. [Mehr](docs/countries.de.md)
- **Ladestationen (optional):** Leistung in kW und Steckertypen rund um den
  Tracker, filterbar nach Leistung und Steckertyp, von OpenStreetMap und der
  Bundesnetzagentur ohne Key, dazu optional Open Charge Map und NOBIL
  (nordische Länder) mit Key.
  [Mehr](docs/charging-stations.de.md)
- **Pro Kraftstoff:** günstigster Preis mit Name, Adresse und Entfernung
  sowie der Durchschnittspreis. Beliebige Kombination aus Super E5, E10 und
  Diesel, dazu in Deutschland Super 98, Super 100, Premium-Diesel, HVO und
  Autogas (von Mehr-Tanken, keine MTS-K-Daten) und im Ausland weitere Sorten.
- **Lieblingstankstellen** als eigenes Gerät mit Preisen und Öffnungsstatus,
  und mehrere Einträge, zum Beispiel "Zuhause" und "Arbeit".
- **Dashboard-Karte** als dunkle Preistafel oder im schlichten Stil, und
  Preismarker auf der eingebauten **Karten-Karte**. [Mehr](docs/card.de.md)
- Deutsche und englische Oberfläche und Dokumentation.

## Schnellstart

1. **HACS:** Klicke auf den ersten Knopf oben, oder trage
   `https://github.com/BetaHydri/tankebilliger` als benutzerdefiniertes
   Repository der Kategorie **Integration** ein, lade **TankeBilliger**
   herunter und starte Home Assistant neu. Voraussetzung ist Home Assistant
   2025.1 oder neuer.
2. **Hinzufügen:** Klicke auf den zweiten Knopf oben, oder gehe zu
   **Einstellungen**, **Geräte & Dienste**, **Integration hinzufügen**,
   **TankeBilliger**.
3. **Quelle wählen:** **TankPuls** (Standort und Radius), **InfraNode**
   (Stadt) oder **Tankerkönig** (braucht einen kostenlosen Key) für
   Deutschland, **Andere europäische Länder** für den Rest. Alles außer
   Tankerkönig funktioniert ohne Registrierung und ohne API-Key; was ein Key
   ergänzt, steht unter [API-Keys](docs/api-keys.de.md).
4. **Karte hinzufügen:** **Dashboard bearbeiten**, **Karte hinzufügen**,
   **TankeBilliger**.

Einzelheiten: [Installation und Einrichtung](docs/setup.de.md).

## Länder

| | |
| --- | --- |
| Deutschland | TankPuls oder InfraNode ohne Key, Tankerkönig mit kostenlosem Key (alles MTS-K) |
| Frankreich, Österreich, Italien, Portugal, Spanien, Kroatien, Dänemark | Amtliche Preisregister, ohne Key |
| Schweden, Norwegen, Finnland | Keine Spritpreise (keine offene Quelle), Ladestationen über NOBIL |

Kraftstoffarten, Aktualität und Grenzen je Land:
[Länder und Datenquellen](docs/countries.de.md).

## Neuigkeiten

- **0.9.5:** optionaler NOBIL-Key für Ladestationen in Norwegen, Schweden und
  Finnland.
- **0.9.4:** Spanien funktioniert wieder (Ausweichdienst Gasolina hoy), die
  Go'on-Option entfällt.
- **0.9.0:** Die Umkreissuche fährt mit ins Ausland und nutzt die Preisquelle
  des Landes, in dem der Tracker ist.

Mehr unter [Neuigkeiten](docs/news.de.md) und im [Changelog](CHANGELOG.md).

## Dokumentation

| Thema | Inhalt |
| --- | --- |
| [Installation und Einrichtung](docs/setup.de.md) | HACS, Integration hinzufügen, Felder, Optionen, Lieblingstankstellen |
| [Länder und Datenquellen](docs/countries.de.md) | Quellen, Kraftstoffarten, Aktualität, Grenzen |
| [API-Keys: ohne und mit](docs/api-keys.de.md) | Was ohne Key geht, was ein Key ergänzt, Tankerkönig-Key beantragen |
| [Umkreissuche rund um einen Tracker](docs/nearby-search.de.md) | Ein Fahrzeug verfolgen, auch im Ausland, Wohnmobil-Beispiel |
| [Ladestationen](docs/charging-stations.de.md) | Quellen, optionale Keys (Open Charge Map, NOBIL), Kartenbereich |
| [Entitäten](docs/entities.de.md) | Sensoren, Attribute und Kartenmarker |
| [Dashboard-Karte](docs/card.de.md) | Alle Kartenoptionen, Beispiele, Screenshots |
| [Preise auf der Karte](docs/map.de.md) | Karten-Karte und Kartendialog der Karte |
| [Automatisierungsbeispiele](docs/examples.de.md) | Preisalarm, Morgenmeldung, Ausland, Tank oder Akku fast leer |
| [Häufige Fragen und Fehlerbehebung](docs/faq.de.md) | Fragen, Fehlermeldungen |
| [Daten, Lizenz und Nutzungsbedingungen](docs/data-license.de.md) | Quellen, Lizenzen, Bedingungen |
| [Entwicklung](docs/development.de.md) | Tests, Smoke-Tests, Kartenvorschau |

## Daten und Lizenz

Die Preise stammen von der Markttransparenzstelle für Kraftstoffe (MTS-K) über
[Tankerkönig](https://www.tankerkoenig.de) (CC BY 4.0) und aus den amtlichen
Registern der anderen Länder. Die Daten dienen der privaten
Verbraucherinformation. Einzelheiten und die Bedingungen jeder Quelle:
[Daten, Lizenz und Nutzungsbedingungen](docs/data-license.de.md). Dieses
Projekt steht unter der MIT-Lizenz, siehe [LICENSE](LICENSE). Es ist ein
inoffizielles Projekt und steht in keiner Verbindung zu den genannten
Diensten.
