# Data, license and terms of use

English | [Deutsch](data-license.de.md)

Where the data comes from and under which terms you may use it. Back to the
[documentation overview](README.md).

- **Source of the prices:** Markttransparenzstelle für Kraftstoffe (MTS-K) of
  the Federal Cartel Office, obtained via
  [Tankerkönig](https://www.tankerkoenig.de) under the license CC BY 4.0. The
  source is named in the sensor attributes and the card and must be credited
  when you publish the data.
- **Purpose:** The data is meant for consumer information. Use by the mineral
  oil industry is excluded (section 6 MTSKraftV). The integration is meant for
  private use.
- **TankPuls:** Anonymous use with limits according to the
  [TankPuls documentation](https://api.tankpuls.de/docs). Since 14 December
  2026 TankPuls answers anonymous requests with HTTP 403 and the
  documentation is no longer public. An API key from TankPuls
  (admin@tankpuls.de) can be entered in the options; the integration sends
  it as given and does not work around the block.
- **Tankerkönig (optional, with a key):** The free API under CC BY 4.0. You
  need a personal key (see [API keys](api-keys.md)). The terms of the MTS-K
  apply: no use by the mineral oil industry or its IT service providers.
  Tankerkönig limits the search to 25 km and to about one request per minute
  and runs the free API on a best-effort basis. The key is sent to Tankerkönig
  only.
- **Mehr-Tanken (stand-in for TankPuls, and extra fuels in Germany):** Used
  while TankPuls does not answer, taking only MTS-K stations and MTS-K prices
  of E5, E10 and diesel, and when you select Super 98, Super 100, premium
  diesel, HVO or LPG. It is the unofficial web API of mehr-tanken.de without a
  key, so it may change or stop without notice. The extra fuel prices are not
  MTS-K data and are cached for 10 minutes; the stand-in prices are asked
  fresh at each update. Use it with the update interval you set, not more
  often.
- **InfraNode:** According to
  [InfraNode](https://infranode.dev/daten/spritpreise-api/) the terms of the
  data source apply as well, among them "retrieval only on actual user action,
  no automated permanent retrieval in the background and no permanent storage
  of the prices". Regular updates in Home Assistant strictly speaking do not
  fit this. Use InfraNode with a long interval or prefer TankPuls.
- **Other countries:** The prices come from the services named in
  [Countries and data sources](countries.md). France uses the
  Licence Ouverte 2.0 and Italy the IODL 2.0. The source is named in the
  sensor attributes and the card. For the other countries the terms of the
  respective service apply. The integration only requests the data in the
  update interval you set. In Denmark the prices are those the chains must
  publish by law. If the Spanish ministry service is not available, Spain
  uses Gasolina hoy (preciosgasolina.es, CC BY 4.0, with the data of the
  ministry), which is then named in the attribution.
- **Charging stations (optional):** Only used when you switch them on.
  OpenStreetMap data is licensed under the ODbL, the register of the
  Bundesnetzagentur under CC BY 4.0 (delivered by InfraNode). Open Charge Map
  is optional and has mixed licenses depending on the data provider, for
  example CC BY-SA 4.0. For its API key the
  [terms of Open Charge Map](https://openchargemap.org/site/about/terms) and
  its fair use policy apply. NOBIL (Enova), also optional, is licensed under
  CC BY 4.0.
- **This project:** MIT license, see [LICENSE](../LICENSE).

The integration is an unofficial project and is not affiliated with the named
services.
