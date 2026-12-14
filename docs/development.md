# Development

English | [Deutsch](development.de.md)

Back to the [documentation overview](README.md).

The data source layer (`api.py`) does not depend on Home Assistant and can be
tested on its own.

```powershell
python -m venv $env:TEMP\tankebilliger-venv
& $env:TEMP\tankebilliger-venv\Scripts\python.exe -m pip install aiohttp pytest
& $env:TEMP\tankebilliger-venv\Scripts\python.exe -m pytest tests
& $env:TEMP\tankebilliger-venv\Scripts\python.exe tests/smoke_live.py
& $env:TEMP\tankebilliger-venv\Scripts\python.exe tests/smoke_countries.py FR AT
```

`smoke_live.py` calls the real services and prints sample data.
`smoke_countries.py` does the same for the country sources, optionally for
selected country codes. `tests/test_card_filter.py` runs the card's connector
type filter with Node on the real card file and is skipped when Node is not
installed. The card can be
previewed offline with `tests/card-preview.html` (serve the folder with
`python -m http.server` and open the page, `?lang=de` switches the language).

Screenshots go into [images/](../images/README.md).

## See also

- [Card documentation](card.md)
- [Changelog](../CHANGELOG.md)
- [TankPuls API](https://api.tankpuls.de/docs)
- [InfraNode fuel price API](https://infranode.dev/daten/spritpreise-api/)
- [Tankerkönig](https://www.tankerkoenig.de)
- [Open Charge Map API](https://openchargemap.io/develop/api)
- [NOBIL API](https://info.nobil.no/api)
