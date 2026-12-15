# Frequently asked questions and troubleshooting

English | [Deutsch](faq.de.md)

Back to the [documentation overview](README.md).

## Contents

- [Frequently asked questions](#frequently-asked-questions)
- [Troubleshooting](#troubleshooting)

## Frequently asked questions

**Does the integration work abroad?**
Yes, in France, Austria, Italy, Portugal, Spain, Croatia and Denmark, see
[Countries and data sources](countries.md). TankPuls and
InfraNode only cover Germany.

**Is there HVO diesel?**
Yes, in Germany (HVO100 from Mehr-Tanken, see below) and in Italy (the Italian
file lists it). No other country source lists it.

**Do charging stations work abroad?**
OpenStreetMap and Open Charge Map cover other countries as well. The register
of the Bundesnetzagentur only covers Germany. For Norway, Sweden and Finland
the optional NOBIL key adds the official register. Abroad this has not been
tested yet.

**How do I find stations while I am travelling?**
Select your car or phone as tracker in the options, see
[Nearby search around a tracker](nearby-search.md). The
stations around the current position are searched dynamically.

**Can I see charging stations for electric cars and their prices?**
Charging stations yes, prices no. See
[Charging stations](charging-stations.md). Prices differ by provider and
tariff, and there is no free, uniform source.

**Can I see whether a charging point is free?**
No. The data sources only know location, power and connectors. Live status
exists only per operator and needs a registration, so it is not included. It
may be added if an easier method becomes available.

**Do I need an account for the charging stations?**
No. OpenStreetMap and the Bundesnetzagentur need neither an account nor a key.
A free Open Charge Map API key is optional and adds more sites, see
[how to get the key](charging-stations.md#how-to-get-the-optional-api-key).

**Why do I not see a charging station?**
Check that **Show charging stations** is on, a tracker is selected and the
sensor is in the `chargers` list of the card. Lower `charger_min_power`, empty
or widen `charger_types` (it hides sites without a connector of these types),
or increase `charger_count` and the radius. Unreachable sources are named in
the log as a warning, see [Troubleshooting](#troubleshooting).

**Can I see Super Plus, premium diesel, LPG or CNG?**
In Germany yes, except CNG. By law, stations only report Super E5, Super E10
and Diesel to the MTS-K, so TankPuls and InfraNode contain only these three
types. When you select **Super 98**, **Super 100**, **Premium diesel**, **HVO**
or **LPG** for a German entry, the integration adds them from
[Mehr-Tanken](https://www.mehr-tanken.de) (no key needed). These prices are
reported by the stations, by the Mehr-Tanken team or by users and are **not
MTS-K data**: they are less complete and may be older. Prices older than 7
days are not shown, and `price_since` tells you when a price was reported.
Premium diesel is the cheapest of the brand products (V-Power Diesel, Ultimate
Diesel, Excellium and others), Super 100 the cheapest of Ultimate 102,
V-Power Racing and Super 100. The sources of the other countries add Super 98,
premium diesel, LPG, E85 and (in Italy) HVO where they list them. CNG is not offered anywhere, because it is
priced per kilogram.

**Why does the attribution say Mehr-Tanken for the main fuels?**
TankPuls has blocked anonymous access (HTTP 403, the log says "TankPuls is
not available"). While TankPuls does not answer, TankPuls entries, the nearby
search and roaming in Germany take E5, E10 and diesel from Mehr-Tanken. These
are the same MTS-K prices (only MTS-K stations and prices, with their report
time), but without opening hours and with the brand as the station name.
TankPuls is asked again every 15 minutes. Tracked stations outside the search
radius are not available meanwhile. A free Tankerkönig key avoids this: with it
Tankerkönig stands in before Mehr-Tanken, with tracked stations and the
opening hours it has (about half of the stations), see [API keys](api-keys.md).
A key from TankPuls (admin@tankpuls.de)
goes into the option **TankPuls API key**. The integration checks it directly
with TankPuls.

**Why does the price differ from the sign at the station?**
The MTS-K receives prices from the operators. A few minutes can pass between a
price change and its display in Home Assistant.

**Why is the InfraNode average not a city average?**
InfraNode only looks at a radius of about 5 km around the city centre.
Cheapest and average therefore only apply to this area.

**Can I see price history?**
Home Assistant stores sensor values in its history and long-term statistics,
so the standard history and statistics cards work.

**Does it cost anything?**
No. Both services are free and need no registration in the way they are used
here.

## Troubleshooting

| Message or symptom | Cause and solution |
| --- | --- |
| "Failed to connect to the service" | Check the internet connection of Home Assistant. The service may be down briefly, try again later. |
| "Rate limit reached" | Too many requests from your IP address. Increase the interval. |
| "Unknown city" | The city is not available at InfraNode. Pick one from the list or use TankPuls. |
| Sensor "Cheapest" is unknown | No open station in the area reports a price for the type. Increase the radius. |
| "No stations found around this location in the chosen country." | The chosen country has no station with a price around the location. Check that the location is in that country or increase the radius. |
| Tracked station unavailable | The station reports no price for the type, or with InfraNode it is not in the city list. |
| The list of stations is empty | The entry is not loaded yet. Wait a few seconds and open the options again. |
| "NOBIL rejected the API key" | Check that you copied the whole key you got from NOBIL after the registration at [info.nobil.no/api](https://info.nobil.no/api). |
| "Open Charge Map rejected the API key" | Check that you copied the whole key from [openchargemap.org/profile/applications](https://openchargemap.org/profile/applications). Register a new application there if needed. |
| "Select a tracker for the nearby search" | Charging stations need a tracker. Select one in the options. |
| The card is not found | Restart Home Assistant and reload the page with `Ctrl+F5`, see [card.md](card.md#installation). |

Error messages are under **Settings**, **System**, **Logs**. For more detail
enable debug logging:

```yaml
logger:
  logs:
    custom_components.tankebilliger: debug
```
