# Neuigkeiten

[English](news.md) | Deutsch

Die letzten Änderungen in Kürze. Alle Änderungen stehen im
[Changelog](../CHANGELOG.md). Zurück zur
[Dokumentationsübersicht](README.de.md).

- **Neu in 0.13.0: Ladestationen nach Steckertyp filtern.** Die neue
  Kartenoption `charger_types` (zum Beispiel `CCS` und `Type 2`) listet nur
  Standorte mit mindestens einem Anschluss dieser Typen, ohne Beachtung der
  Groß-/Kleinschreibung. `Type 2` trifft keine CCS-Anschlüsse. Angeregt in
  Issue #1. Siehe [Steckertypen](card.de.md#steckertypen).

- **Neu in 0.12.0: Tankerkönig als Quelle und eine Seite zu API-Keys.**
  Tankerkönig liefert die MTS-K-Preise für Deutschland mit einem kostenlosen
  persönlichen Key. Es ist ein neuer Eintragstyp, und mit einem Key in den
  Optionen springt es auch vor Mehr-Tanken für TankPuls ein. Das bringt
  beobachtete Tankstellen außerhalb des Radius zurück und die Öffnungszeiten,
  die Tankerkönig hat (etwa die Hälfte der Tankstellen; 24/7-Tankstellen
  werden über Mehr-Tanken markiert). Die neue Seite [API-Keys](api-keys.de.md)
  zeigt, was ohne Key geht, was ein Key ergänzt und wie du den Tankerkönig-Key
  beantragst.

- **Neu in 0.11.0: Mehr-Tanken springt ein, wenn TankPuls gesperrt ist.**
  TankPuls hat den anonymen Zugriff am 14. Dezember 2026 gesperrt (HTTP 403
  bei jeder Anfrage). TankPuls-Einträge, die Umkreissuche und das Roaming in
  Deutschland holen die MTS-K-Preise (E5, E10, Diesel) jetzt von Mehr-Tanken,
  solange TankPuls nicht antwortet, und fragen TankPuls alle 15 Minuten
  erneut. Die Quellenangabe nennt dann Mehr-Tanken. Mit der neuen Option
  **TankPuls-API-Key** (ein Key von TankPuls) nutzt die Integration wieder
  TankPuls. Beobachtete Tankstellen außerhalb des Suchradius stehen nicht zur
  Verfügung, solange der Ersatz aktiv ist. Siehe die
  [FAQ](faq.de.md#warum-nennt-die-quellenangabe-mehr-tanken-für-die-hauptsorten).

- **Neu in 0.10.0: mehr Kraftstoffarten in Deutschland.** Super 98 (Super
  Plus), Super 100, Premium-Diesel, HVO und Autogas gibt es für deutsche
  Einträge, die Umkreissuche und Lieblingstankstellen. Sie kommen von der
  Web-API von Mehr-Tanken (ohne Key), weil die MTS-K nur E5, E10 und Diesel
  meldet. Diese Preise sind lückenhafter als die der MTS-K, und Preise, die
  älter als 7 Tage sind, werden ausgeblendet. Siehe die
  [FAQ](faq.de.md#kann-ich-super-plus-premium-diesel-autogas-oder-erdgas-sehen).

- **Neu in 0.9.5: NOBIL für die nordischen Länder (optional).** Mit einem
  kostenlosen NOBIL-API-Key kommen die Ladestationen in Norwegen, Schweden und
  Finnland aus dem amtlichen nordischen Register. Siehe
  [Ladestationen](charging-stations.de.md#so-bekommst-du-den-optionalen-nobil-key-nordische-länder).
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
  Premium-Diesel, HVO, Autogas und E85. Dänemark hat Preise in DKK pro Liter.
  Fällt eine Quelle aus, bleiben die letzten Daten bis zu 6 Stunden
  verfügbar. Siehe [Länder und Datenquellen](countries.de.md).
- **Neu in 0.5 bis 0.7: Ladestationen.** Leistung in kW mit AC und DC, die
  Steckertypen und die Filter AC, DC und AC + DC auf der Karte der
  Dashboard-Karte. Siehe [Ladestationen](charging-stations.de.md).
