# News

English | [Deutsch](news.de.md)

The latest changes in short. All changes are listed in the
[changelog](../CHANGELOG.md). Back to the
[documentation overview](README.md).

- **New in 0.13.0: filter charging stations by connector type.** The new card
  option `charger_types` (for example `CCS` and `Type 2`) only lists sites with
  at least one connector of these types, ignoring case. `Type 2` does not match
  CCS connectors. Suggested in issue #1. See
  [Connector types](card.md#connector-types).

- **New in 0.12.0: Tankerkönig as a source, and a page on API keys.**
  Tankerkönig delivers the MTS-K prices for Germany through a free personal
  key. It is a new entry type, and with a key in the options it also stands in
  for TankPuls before Mehr-Tanken. That brings back tracked stations outside
  the radius and the opening hours Tankerkönig has (about half of the
  stations; 24/7 stations are marked via Mehr-Tanken). The new page
  [API keys](api-keys.md) shows what works without a key, what a key adds,
  and how to request the Tankerkönig key.

- **New in 0.11.0: Mehr-Tanken stands in when TankPuls is blocked.** TankPuls
  blocked anonymous access on 14 December 2026 (HTTP 403 for every request).
  TankPuls entries, the nearby search and roaming in Germany now take the
  MTS-K prices (E5, E10, diesel) from Mehr-Tanken while TankPuls does not
  answer, and ask TankPuls again every 15 minutes. The attribution then names
  Mehr-Tanken. With the new option **TankPuls API key** (a key from TankPuls)
  the integration uses TankPuls again. Tracked stations outside the search
  radius are not available while the stand-in is active. See the
  [FAQ](faq.md#why-does-the-attribution-say-mehr-tanken-for-the-main-fuels).

- **New in 0.10.0: more fuel types in Germany.** Super 98 (Super Plus),
  Super 100, premium diesel, HVO and LPG are available for German entries, the
  nearby search and favourite stations. They come from the key-free Mehr-Tanken
  web API, because the MTS-K only reports E5, E10 and diesel. These prices are
  less complete than MTS-K prices, and prices older than 7 days are hidden. See
  the [FAQ](faq.md#can-i-see-super-plus-premium-diesel-lpg-or-cng).

- **New in 0.9.5: NOBIL for the Nordic countries (optional).** With a free
  NOBIL API key the charging stations in Norway, Sweden and Finland come from
  the official Nordic register. See
  [Charging stations](charging-stations.md#how-to-get-the-optional-nobil-key-nordic-countries).
- **New in 0.9.4: Spain works again, and the Go'on option is gone.** The
  Spanish ministry service answered with HTTP 503 for days. Spain now falls
  back to the free Gasolina hoy API (preciosgasolina.es, the same ministry
  data) while the ministry service is not available. The Go'on API key option
  for Denmark is hidden, because Go'on's server rejects the keys it sends out.
- **New in 0.9.0: the nearby search follows you abroad.** With a tracker
  selected, the nearby search now uses the price source of the country the
  tracker is in, so a German entry shows Danish prices in Denmark and
  Austrian prices in Austria, without extra entries. Prices and unit follow
  the country (for example DKK/L). The new option **Additional fuel types
  abroad** also searches fuels such as HVO or premium diesel wherever the
  country lists them.
- **New in 0.8.1: plausibility check for country prices.** Obvious entry
  errors in the national price files no longer show up as the cheapest
  price, for example premium diesel listed at 1.000 per litre in Italy. A
  price below half or above twice the national median of its fuel is ignored.
  All country sources were tested along a route with the nearby search.
  Spain could not be checked against live data yet, because the ministry
  service was down.
- **New in 0.8.0: seven more countries.** France, Austria, Italy, Portugal,
  Spain, Croatia and Denmark from their official price registers, with new
  fuel types such as Super 95, Super 98, premium diesel, HVO, LPG and E85.
  Denmark has prices in DKK per litre.
  If a source fails, the last data stays available for up to 6 hours. See
  [Countries and data sources](countries.md).
- **New in 0.5 to 0.7: charging stations.** Power in kW with AC and DC, the
  connector types and AC, DC and AC + DC filter buttons on the map of the
  card. See [Charging stations](charging-stations.md).
