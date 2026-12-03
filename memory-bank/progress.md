# Progress

## Erledigt

- [x] APIs recherchiert und live verifiziert (TankPuls, InfraNode).
- [x] `api.py` mit beiden Clients, Parser, Statistik. 6 Offline-Tests
  bestehen, Live-Smoke-Test erfolgreich (beide Quellen liefern konsistente
  Kölner Daten).
- [x] Integration umgesetzt: Coordinator, Config-Flow mit Quellenwahl,
  Options-Flow (Kraftstoffe, Radius, Intervall, Tankstellen), Sensoren,
  Binärsensor, Übersetzungen DE/EN.
- [x] Umbenennung auf **TankeBilliger** (Domain `tankebilliger`, Klassen
  `TankeBilliger*`).
- [x] README (DE) mit Einrichtung, Optionen, Entitäten, Beispielen, FAQ,
  Fehlerbehebung, Lizenzhinweisen.
- [x] Geprüft: Nur Deutschland (MTS-K).
- [x] Lovelace-Karte `tankebilliger-card` (Vanilla JS, Editor, Stile pylon und
  plain, DE/EN), wird von der Integration ausgeliefert und per
  `add_extra_js_url` geladen. Sensoren liefern dafür zusätzliche Attribute.
- [x] Karten-Karte (Map) möglich: Preissensoren haben `latitude`/`longitude`,
  `label_mode: state` zeigt den Preis (laut HA-Doku verifiziert).
- [x] Doku zweisprachig: README.md (EN), README.de.md (DE), docs/card.md,
  docs/card.de.md, images/README.md. Install-Badges (My Home Assistant).
- [x] Screenshots der Karte aus `tests/card-preview.html` in `images/`.
- [x] Brand-Icons `custom_components/tankebilliger/brand/`.
- [x] LICENSE (MIT), hacs.json, manifest vollständig, GitHub-Workflow
  (hassfest, HACS, pytest, node --check).
- [x] Tests: 9 pytest bestanden, Live-Smoke-Test, `node --check` der Karte.
- [x] Auf `ha_home` installiert (HACS): Sensoren liefern Werte, keine Fehler
  im Log (2026-12-03).
- [x] Kartenmarker: `geo_location`-Plattform (günstigste N Tankstellen +
  beobachtete, Option `map_stations`), Marker-Bild als SVG-Preis-Button über
  `/api/tankebilliger/marker/{fuel}/{thousandths}.svg`. Karte öffnet beim
  Klick auf den Stationsnamen einen Dialog mit der HA-Karten-Karte.
- [x] Kartenmarker je Kraftstoffart (`geo_location` je Station und Sorte,
  Attribut `fuel`), Kartendialog mit Sorten-Buttons, Doku mit Screenshot
  (`images/map-markers-*.png`, Köln-Beispiel), Version 0.1.2.

## Offen

- [ ] Test in einer echten Home-Assistant-Instanz. ha_home (HA 2026.11.3,
  HAOS, kein HACS) ist per MCP erreichbar, aber die MCP-Tools schreiben nur
  YAML und sperren `custom_components`. Installation daher über HACS
  (nach dem Push) oder manuelles Kopieren durch den Nutzer.
- [ ] Kartenmarker und Kartendialog in ha_home prüfen (Bild des Markers,
  `geo_location_sources`), Screenshot für `images/`.
- [ ] Release `v0.1.0` auf GitHub (HACS verlangt Releases für die
  Default-Liste).
- [ ] HACS-Default-PR (hacs/default): Workflows müssen grün sein, Topics und
  Beschreibung am Repo, Brand-Prüfung.
- [ ] Optional: Preisverlauf-Sensor (TankPuls `/api/history`), Diagnose-
  Download, Reconfigure-Flow, Aufräumen entfernter Kraftstoff-Entitäten,
  Sparkline in der Karte.
- [ ] Echte Screenshots aus HA ergänzen (siehe `images/README.md`).
- [ ] Entscheidung zu InfraNode-Nutzungsbedingungen (Dauerabruf) bei
  Veröffentlichung neu bewerten.

## Hinweise

- Ordnername `TankPlus` ist historisch, venv liegt unter
  `$env:TEMP\tankplus-venv`.
