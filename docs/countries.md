# Countries and data sources

English | [Deutsch](countries.de.md)

Which countries TankeBilliger covers and where the prices come from. Back to
the [documentation overview](README.md).

## Contents

- [Covered countries](#covered-countries)
- [Data sources compared](#data-sources-compared)

## Covered countries

**Germany** uses the TankPuls, InfraNode or Tankerkönig data sources. All of
them get their prices from the **Markttransparenzstelle für Kraftstoffe
(MTS-K)** of the German Federal Cartel Office, delivered by Tankerkönig. The
MTS-K only covers stations in Germany. Super 98, Super 100, premium diesel,
HVO and LPG are added from Mehr-Tanken, see the [FAQ](faq.md). TankPuls and
InfraNode need no key. Tankerkönig needs a free personal key and also stands
in for TankPuls. What works without a key and what only with one is on the
[API keys](api-keys.md) page.

- A location abroad (for example Vienna, Zurich, Paris) returns **no
  stations** with TankPuls or InfraNode. Use **Other European countries**
  instead.
- Locations near the border work, but only stations on the German side are
  listed.
- InfraNode only knows German cities (84 large cities). A city like Vienna is
  rejected.

**Other countries** come from their own official sources. None needs a
registration or an API key:

| Country | Source | Fuel types | Notes |
| --- | --- | --- | --- |
| France | data.economie.gouv.fr (DGCCRF) | E10, E5 (SP95), Super 98, Diesel, LPG, E85 | Time of the last price change per fuel |
| Austria | E-Control Spritpreisrechner | Super 95, Diesel | Live service, but no price times. At most the 10 nearest stations per fuel, the service chooses the area |
| Italy | MIMIT Osservaprezzi | Super 95, Diesel, Premium diesel, HVO, LPG | Daily file of the previous day, so prices are not live (`source_date`). The self-service price is used |
| Portugal | DGEG Preços de Combustíveis | Super 95, Super 98, Diesel, Premium diesel, LPG | Time of the last price change per fuel |
| Spain | Ministerio para la Transición Ecológica | E5, E10, Super 98, Diesel, Premium diesel, LPG, E85 | The ministry file has no price times. Falls back to Gasolina hoy (same data, updated twice a day) while the ministry service is down. That source has no E10 and no E85 |
| Croatia | Ministry of Economy (mzoe-gor.hr) | Super 95, Diesel, LPG | Regulated prices without a date, `source_date` shows the change time of the file. The lowest price counts when a station lists several variants |
| Denmark | OK, Shell, OIL! | Super 95, Diesel, Premium diesel | Time of the last price change per fuel. Prices in DKK. Some chains are missing, see below |

- **Set up:** choose **Other European countries**, the country and the
  location, see [Fields for other countries](setup.md#fields-for-other-countries).
- **Currency:** prices are shown in the unit of the country, as the source
  gives them. Denmark uses DKK per litre, the others € per litre.
- **Travelling:** the [nearby search](nearby-search.md) uses
  these sources for any country the tracker is in, not only the country of
  the entry. The country is detected from the position, with Germany
  (TankPuls) included.
- **Open status:** these sources do not say whether a station is open. A
  station with a price counts as open, so the **Open** sensor is on whenever
  the station has a price.
- **Freshness:** The `price_since` attributes show since when a price is
  valid. France, Portugal and Denmark deliver it per price, Italy delivers a
  daily file of the previous day (attribute `source_date` with the date of the
  file). Austria is a live service without timestamps. Croatia delivers
  regulated prices without a date, there `source_date` shows the change time
  of the file on the server. Spain delivers no timestamps from the ministry
  file. While the ministry service is down, the fallback Gasolina hoy
  delivers them (updated twice a day, around 8:00 and 20:00), and
  `source_date` shows its last update.
- **No CNG:** it is priced per kilogram, not per litre, so it is left out.
- **Entry errors:** in the national files (all countries except France and
  Austria) a price below half or above twice the national median of its fuel
  is ignored, for example a diesel price of exactly 1.000 in the Italian
  file. Everything else is shown as the source gives it.
- **Denmark:** only OK, Shell and OIL! publish their prices with coordinates.
  Q8, F24, Circle K and INGO do not, so their stations are missing. The
  Go'on stations (about 200) are not included either: the API keys that Go'on
  sends out are currently rejected by Go'on's own server, so the option to
  enter a key is not offered.
- **If a source fails:** the last data stays available for up to 6 hours, so
  a short outage does not make the sensors unavailable. A Danish chain that
  fails is skipped while the others keep working.

**Not available:** Sweden, Norway and Finland have no official open price
source, only prices reported by users without a clear license. Slovenia
needs credentials from the ministry, and the United Kingdom needs an OAuth
registration. They are not included. Charging stations are different, see
[Charging stations](charging-stations.md).

## Data sources compared

| | TankPuls | InfraNode |
| --- | --- | --- |
| Define the area | Location on a map and radius (1 to 25 km) | City from a list (84 large cities) |
| Search radius | free | fixed, about 5 km around the city centre |
| Tracked station outside the area | fetched individually | not possible |
| Requests per update | one per fuel type | one |
| Anonymous limit | 60 requests per minute and IP | 300 per minute, 6000 per hour |

**Recommendation:** Use TankPuls if you want to cover your home, a commute or
a larger radius. Use InfraNode if prices "in the city" are enough and you do
not want to pick coordinates. Please read the
[terms of use](data-license.md) first.
