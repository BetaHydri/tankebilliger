# Entwicklung

[English](development.md) | Deutsch

Zurück zur [Dokumentationsübersicht](README.de.md).

Die Schicht für die Datenquellen (`api.py`) hängt nicht von Home Assistant
ab und kann eigenständig getestet werden.

```powershell
python -m venv $env:TEMP\tankebilliger-venv
& $env:TEMP\tankebilliger-venv\Scripts\python.exe -m pip install aiohttp pytest
& $env:TEMP\tankebilliger-venv\Scripts\python.exe -m pytest tests
& $env:TEMP\tankebilliger-venv\Scripts\python.exe tests/smoke_live.py
& $env:TEMP\tankebilliger-venv\Scripts\python.exe tests/smoke_countries.py FR AT
```

`smoke_live.py` ruft die echten Dienste auf und gibt Beispieldaten aus.
`smoke_countries.py` tut das für die Länderquellen, auf Wunsch für einzelne
Ländercodes. `tests/test_card_filter.py` führt den Steckertyp-Filter der Karte
mit Node auf der echten Kartendatei aus und wird übersprungen, wenn Node nicht
installiert ist. Die
Karte lässt sich offline mit `tests/card-preview.html` ansehen (Ordner mit
`python -m http.server` bereitstellen und die Seite öffnen, `?lang=de` wechselt
die Sprache).

Screenshots gehören in den Ordner [images/](../images/README.md).

## Siehe auch

- [Kartendokumentation](card.de.md)
- [Changelog](../CHANGELOG.md)
- [TankPuls API](https://api.tankpuls.de/docs)
- [InfraNode Spritpreise-API](https://infranode.dev/daten/spritpreise-api/)
- [Tankerkönig](https://www.tankerkoenig.de)
- [Open Charge Map API](https://openchargemap.io/develop/api)
- [NOBIL API](https://info.nobil.no/api)
