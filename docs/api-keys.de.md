# API-Keys: was ohne geht und was einen braucht

[English](api-keys.md) | Deutsch

TankeBilliger funktioniert **ohne jeden API-Key**. Ein Key ergänzt nur etwas.
Diese Seite zeigt, was du ohne Key bekommst, was ein Key ergänzt und wie du ihn
bekommst. Zurück zur [Dokumentationsübersicht](README.de.md).

## Inhalt

- [Die kurze Antwort](#die-kurze-antwort)
- [Welche Keys es gibt](#welche-keys-es-gibt)
- [Übersicht nach Ländern](#übersicht-nach-ländern)
- [Mit oder ohne Tankerkönig-Key](#mit-oder-ohne-tankerkönig-key)
- [So bekommst du den Tankerkönig-Key](#so-bekommst-du-den-tankerkönig-key)
- [Wo du einen Key einträgst](#wo-du-einen-key-einträgst)
- [Gut zu wissen](#gut-zu-wissen)

## Die kurze Antwort

| Funktion | Ohne Key | Mit Key |
| --- | --- | --- |
| Spritpreise in Deutschland | Ja. TankPuls oder InfraNode. Solange TankPuls nicht antwortet, springt Mehr-Tanken automatisch ein | Ja, und Tankerkönig als stabile Quelle (Tankerkönig-Key) |
| Spritpreise in Frankreich, Österreich, Italien, Portugal, Spanien, Kroatien, Dänemark | Ja, aus den amtlichen Quellen dieser Länder | Es gibt keinen Key, nichts zu ergänzen |
| Zusatzsorten in Deutschland (Super 98, Super 100, Premium-Diesel, HVO, Autogas) | Ja, von Mehr-Tanken (inoffiziell, ohne Key) | Dasselbe, ein Key ändert daran nichts |
| Umkreissuche um einen Tracker, auch im Ausland | Ja | Ja |
| Karte, Dashboard-Karte, Sensoren, Automatisierungen | Ja | Ja |
| Öffnungszeiten deutscher Tankstellen | Nur solange TankPuls antwortet. Nicht bei InfraNode und nicht, solange Mehr-Tanken einspringt (es kennt nur 24/7-Tankstellen) | Nur für die Tankstellen, für die Tankerkönig Zeiten hat, etwa die Hälfte. 24/7-Tankstellen ohne Zeiten werden mit Hilfe von Mehr-Tanken als "24/7" markiert |
| Beobachtete Tankstellen außerhalb des Suchradius in Deutschland | Nur solange TankPuls antwortet | Ja, immer (Tankerkönig-Key) |
| Ladestationen | Ja, OpenStreetMap und (Deutschland) Bundesnetzagentur | Mehr Standorte (Open-Charge-Map-Key), amtliches nordisches Register (NOBIL-Key) |

## Welche Keys es gibt

| Key | Kosten | Was er ergänzt | Wo du ihn bekommst |
| --- | --- | --- | --- |
| Tankerkönig | Kostenlos, persönlich, von Hand geprüft | Deutschland: eine stabile MTS-K-Quelle mit offener Lizenz. Eigener Eintragstyp, und sie springt vor Mehr-Tanken für TankPuls ein | [onboarding.tankerkoenig.de](https://onboarding.tankerkoenig.de), siehe [unten](#so-bekommst-du-den-tankerkönig-key) |
| TankPuls | Nur von TankPuls | Nutzt wieder TankPuls. TankPuls hat nicht veröffentlicht, wie der Key gesendet wird, deshalb ungetestet | E-Mail an admin@tankpuls.de |
| Open Charge Map | Kostenlos | Mehr Ladestandorte | [So bekommst du den Key](charging-stations.de.md#so-bekommst-du-den-optionalen-api-key) |
| NOBIL | Kostenlos, per Formular | Norwegen, Schweden, Finnland: das amtliche Register mit Leistung pro Anschluss | [So bekommst du den NOBIL-Key](charging-stations.de.md#so-bekommst-du-den-optionalen-nobil-key-nordische-länder) |

Der Go'on-Key für Dänemark wird nicht mehr angeboten, siehe
[Länder und Datenquellen](countries.de.md).

## Übersicht nach Ländern

| Land | Spritpreise ohne Key | Ein Key, der etwas ergänzt | Ladestationen ohne Key |
| --- | --- | --- | --- |
| Deutschland | TankPuls oder InfraNode, Mehr-Tanken als Ersatz und für Zusatzsorten | **Tankerkönig** (empfohlen), TankPuls | OpenStreetMap, Bundesnetzagentur. Der Open-Charge-Map-Key ergänzt mehr |
| Frankreich | data.economie.gouv.fr | keiner | OpenStreetMap. Der Open-Charge-Map-Key ergänzt mehr |
| Österreich | E-Control Spritpreisrechner | keiner | OpenStreetMap. Der Open-Charge-Map-Key ergänzt mehr |
| Italien | MIMIT Osservaprezzi | keiner | OpenStreetMap. Der Open-Charge-Map-Key ergänzt mehr |
| Portugal | DGEG | keiner | OpenStreetMap. Der Open-Charge-Map-Key ergänzt mehr |
| Spanien | Ministerium, Ausweichdienst Gasolina hoy | keiner | OpenStreetMap. Der Open-Charge-Map-Key ergänzt mehr |
| Kroatien | Wirtschaftsministerium | keiner | OpenStreetMap. Der Open-Charge-Map-Key ergänzt mehr |
| Dänemark | OK, Shell, OIL! | keiner | OpenStreetMap. Der Open-Charge-Map-Key ergänzt mehr |
| Norwegen, Schweden, Finnland | Keine Spritpreise, es gibt keine amtliche offene Quelle | keiner | OpenStreetMap. Der **NOBIL-Key** ergänzt das amtliche Register |

Einzelheiten je Land: [Länder und Datenquellen](countries.de.md).

## Mit oder ohne Tankerkönig-Key

Nur Deutschland hat eine Wahl, hier lohnt sich ein Key.

**Ohne Key**

- Nichts zu registrieren, es funktioniert sofort.
- TankPuls hat den anonymen Zugriff am 14. Dezember 2026 gesperrt. Mehr-Tanken
  liefert dann dieselben MTS-K-Preise, ist aber eine inoffizielle Web-API, die
  sich ohne Ankündigung ändern oder wegfallen kann.
- Solange Mehr-Tanken einspringt, gibt es keine Öffnungszeiten (nur offen oder
  geschlossen und die Markierung "24/7"), der Stationsname ist die Marke, und
  beobachtete Tankstellen außerhalb des Suchradius sind nicht verfügbar.

**Mit Tankerkönig-Key**

- Tankerkönig ist ein lizenzierter Verteiler der MTS-K-Daten. Die kostenlose
  API unter CC BY 4.0 ist genau für diese Art der Nutzung gedacht.
- Eine Anfrage liefert die Tankstellen mit allen Kraftstoffen und dem
  Öffnungsstatus. Öffnungszeiten gibt es nur für etwa die Hälfte der
  Tankstellen, weil Tankerkönig sie für die anderen nicht hat. Bei
  24/7-Tankstellen ohne Zeiten liest die Integration die Markierung "24/7"
  von Mehr-Tanken (eine zusätzliche Anfrage pro Aktualisierung). Andere
  Tankstellen ohne Zeiten zeigen keine Öffnungszeiten.
- Beobachtete Tankstellen außerhalb des Suchradius funktionieren ebenfalls.
- Mit einem Key in den Optionen eines TankPuls-Eintrags springt Tankerkönig vor
  Mehr-Tanken für TankPuls ein. In der Umkreissuche wird der Key immer genutzt,
  wenn der Tracker in Deutschland ist, auch bei InfraNode-Einträgen und
  Einträgen anderer Länder.

**Was der Key dich kostet**

- Du musst ihn beantragen und warten, bis Tankerkönig ihn von Hand geprüft hat.
- Tankerkönig speichert deinen Namen und deine E-Mail-Adresse, und der Key ist
  persönlich.
- Die kostenlose API sucht bis 25 km und erlaubt etwa eine Anfrage pro Minute.
  Das Standardintervall von 10 Minuten liegt weit darunter. Teilen sich
  mehrere Einträge einen Key oder stellst du sehr kurze Intervalle ein, kann
  Tankerkönig "Limit erreicht" antworten, dann springt Mehr-Tanken zwei
  Minuten lang ein.
- Nur Deutschland, und nur Super E5, Super E10 und Diesel. Die Zusatzsorten
  kommen weiter von Mehr-Tanken.
- Du darfst nicht in der Mineralölbranche arbeiten (Bedingungen der MTS-K).

## So bekommst du den Tankerkönig-Key

1. Öffne [onboarding.tankerkoenig.de](https://onboarding.tankerkoenig.de).
2. Fülle das Formular aus: Vor- und Nachname (echte Namen, keine
   Abkürzungen), deine E-Mail-Adresse, optional eine Firma, die Kategorie, die
   zu deiner Nutzung passt, und eine kurze Beschreibung, zum Beispiel
   "private Nutzung in Home Assistant".
3. Akzeptiere die Geschäftsbedingungen und bestätige, dass du nicht in der
   Mineralölbranche oder als Dienstleister dafür arbeitest, und akzeptiere die
   Datenschutzbestimmungen.
4. Sende das Formular ab. Tankerkönig prüft die Angaben von Hand und schickt
   dir dann deinen persönlichen Key per E-Mail. Er sieht so aus:
   `xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx`.

## Wo du einen Key einträgst

- **Neuer Eintrag:** *Einstellungen*, *Geräte & Dienste*, *Integration
  hinzufügen*, **TankeBilliger**, dann **Tankerkönig (Standort und Radius,
  kostenloser API-Key)**. Formular ausfüllen und den Key einfügen.
- **Bestehender Eintrag:** den Eintrag öffnen, **Konfigurieren**, und den Key
  bei **Tankerkönig-API-Key** eintragen. Home Assistant prüft den Key beim
  Speichern. Auch Einträge von TankPuls, InfraNode und anderen Ländern können
  ihn nutzen.
- Der **TankPuls-API-Key** und die Keys für die Ladestationen stehen in
  denselben Optionen.

## Gut zu wissen

- Die Keys liegen in den Optionen des Eintrags in Home Assistant. Sie werden
  nur an den Anbieter gesendet, zu dem sie gehören, und die Integration
  blendet sie in ihren Fehlermeldungen aus.
- Halte einen Key privat. Poste keine Screenshots der Optionen.
- Jeder Key ist optional, außer bei Einträgen vom Typ Tankerkönig. Ein solcher
  Eintrag funktioniert ohne Key nicht.
