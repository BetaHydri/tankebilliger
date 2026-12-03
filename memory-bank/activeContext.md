# Active Context

Stand: 2026-12-03

## Aktuell

Integration, Karte und zweisprachige Doku sind fertig und getestet (API-
Schicht, Karte im Browser). Repository `BetaHydri/tankebilliger` wird
angelegt und gepusht. HA-Schicht (Flow, Entitäten) ist noch nicht in einer
echt laufenden HA-Instanz getestet.

## Nächste Schritte

1. Auf ha_home über HACS (benutzerdefiniertes Repo) installieren, beide
   Quellen einrichten, Optionen und Karte prüfen.
2. Gefundene Fehler beheben, Ergebnis in `progress.md` festhalten.
3. Release v0.1.0 erstellen, dann PR an hacs/default.

## Entscheidungen des Nutzers

- Name der Integration: **tankebilliger**.
- Mehrere Kraftstoffarten pro Eintrag, Auswahl in Einrichtung und Optionen.
- Dokumentation für spätere Nutzer hat hohe Priorität.
- Fortschritt immer in `memory-bank/` pflegen.
