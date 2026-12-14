# API keys: what works without one and what needs one

English | [Deutsch](api-keys.de.md)

TankeBilliger works **without any API key**. A key only adds things. This page
shows what you get without a key, what a key adds, and how to get it. Back to
the [documentation overview](README.md).

## Contents

- [The short answer](#the-short-answer)
- [Which keys exist](#which-keys-exist)
- [Overview by country](#overview-by-country)
- [With or without a Tankerkönig key](#with-or-without-a-tankerkönig-key)
- [How to get the Tankerkönig key](#how-to-get-the-tankerkönig-key)
- [Where to enter a key](#where-to-enter-a-key)
- [Good to know](#good-to-know)

## The short answer

| Function | Without a key | With a key |
| --- | --- | --- |
| Fuel prices in Germany | Yes. TankPuls or InfraNode. While TankPuls does not answer, Mehr-Tanken stands in automatically | Yes, and Tankerkönig as a stable source (Tankerkönig key) |
| Fuel prices in France, Austria, Italy, Portugal, Spain, Croatia, Denmark | Yes, from the official sources of these countries | No key exists, nothing to add |
| Extra fuels in Germany (Super 98, Super 100, premium diesel, HVO, LPG) | Yes, from Mehr-Tanken (unofficial, no key) | The same, a key does not change it |
| Nearby search around a tracker, also abroad | Yes | Yes |
| Map, card, sensors, automations | Yes | Yes |
| Opening hours of German stations | Only while TankPuls answers. Not with InfraNode, and not while Mehr-Tanken stands in (it only knows 24/7 stations) | Only for the stations Tankerkönig has hours for, about half of them. 24/7 stations without hours are marked "24/7" with the help of Mehr-Tanken |
| Tracked stations outside the search radius in Germany | Only while TankPuls answers | Yes, always (Tankerkönig key) |
| Charging stations | Yes, OpenStreetMap and (Germany) Bundesnetzagentur | More sites (Open Charge Map key), official Nordic register (NOBIL key) |

## Which keys exist

| Key | Cost | What it adds | Where to get it |
| --- | --- | --- | --- |
| Tankerkönig | Free, personal, checked by hand | Germany: a stable, official-license MTS-K source. Own entry type, and it stands in for TankPuls before Mehr-Tanken | [onboarding.tankerkoenig.de](https://onboarding.tankerkoenig.de), see [below](#how-to-get-the-tankerkönig-key) |
| TankPuls | Only from TankPuls | Uses TankPuls again. TankPuls has not published how the key is sent, so this is untested | E-mail to admin@tankpuls.de |
| Open Charge Map | Free | More charging sites | [How to get the key](charging-stations.md#how-to-get-the-optional-api-key) |
| NOBIL | Free, by form | Norway, Sweden, Finland: the official register with power per connector | [How to get the NOBIL key](charging-stations.md#how-to-get-the-optional-nobil-key-nordic-countries) |

The Go'on key for Denmark is no longer offered, see
[Countries and data sources](countries.md).

## Overview by country

| Country | Fuel prices without a key | A key that adds something | Charging stations without a key |
| --- | --- | --- | --- |
| Germany | TankPuls or InfraNode, Mehr-Tanken as stand-in and for extra fuels | **Tankerkönig** (recommended), TankPuls | OpenStreetMap, Bundesnetzagentur. Open Charge Map key adds more |
| France | data.economie.gouv.fr | none | OpenStreetMap. Open Charge Map key adds more |
| Austria | E-Control Spritpreisrechner | none | OpenStreetMap. Open Charge Map key adds more |
| Italy | MIMIT Osservaprezzi | none | OpenStreetMap. Open Charge Map key adds more |
| Portugal | DGEG | none | OpenStreetMap. Open Charge Map key adds more |
| Spain | Ministry, fallback Gasolina hoy | none | OpenStreetMap. Open Charge Map key adds more |
| Croatia | Ministry of Economy | none | OpenStreetMap. Open Charge Map key adds more |
| Denmark | OK, Shell, OIL! | none | OpenStreetMap. Open Charge Map key adds more |
| Norway, Sweden, Finland | No fuel prices, there is no official open source | none | OpenStreetMap. **NOBIL key** adds the official register |

Details per country: [Countries and data sources](countries.md).

## With or without a Tankerkönig key

Only Germany has a choice, so this is where a key matters.

**Without a key**

- Nothing to register, it works right away.
- TankPuls blocked anonymous access on 14 December 2026. Mehr-Tanken then
  delivers the same MTS-K prices, but it is an unofficial web API that may
  change or stop without notice.
- While Mehr-Tanken stands in there are no opening hours (only open or
  closed, and the "24/7" mark), the station name is the brand, and tracked
  stations outside the search radius are not available.

**With a Tankerkönig key**

- Tankerkönig is a licensed distributor of the MTS-K data. It offers the free
  API under CC BY 4.0 for exactly this kind of use.
- One request returns the stations with all fuels and the open status. Opening
  hours are only there for about half of the stations, because Tankerkönig
  does not have them for the others. For 24/7 stations without hours the
  integration reads the "24/7" mark from Mehr-Tanken (one extra request per
  update). Other stations without hours show no opening times.
- Tracked stations outside the search radius work as well.
- With a key in the options of a TankPuls entry, Tankerkönig stands in for
  TankPuls before Mehr-Tanken does. In the nearby search the key is used
  whenever the tracker is in Germany, also for InfraNode and other-country
  entries.

**What the key costs you**

- You have to request it and wait for Tankerkönig to check it by hand.
- Tankerkönig stores your name and e-mail, and the key is personal.
- The free API searches up to 25 km and allows about one request per minute.
  The default update interval of 10 minutes is far below that. If several
  entries share one key or you set very short intervals, Tankerkönig can
  answer "rate limit", then Mehr-Tanken stands in for two minutes.
- Germany only, and only Super E5, Super E10 and diesel. The extra fuels
  still come from Mehr-Tanken.
- You must not work in the mineral oil industry (the terms of the MTS-K).

## How to get the Tankerkönig key

1. Open [onboarding.tankerkoenig.de](https://onboarding.tankerkoenig.de).
2. Fill in the form: first and last name (real names, no abbreviations), your
   e-mail, optionally a company, the category that fits your use, and a short
   description, for example "private use in Home Assistant".
3. Accept the terms and confirm that you do not work in the mineral oil
   industry or for a service provider of it, and accept the privacy policy.
4. Send the form. Tankerkönig checks the data by hand and then sends your
   personal key by e-mail. It looks like
   `xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx`.

## Where to enter a key

- **New entry:** *Settings*, *Devices & services*, *Add integration*,
  **TankeBilliger**, then **Tankerkönig (location and radius, free API
  key)**. Fill in the form and paste the key.
- **Existing entry:** open the entry, **Configure**, and enter the key in
  **Tankerkönig API key**. Home Assistant checks the key when you save.
  Entries of TankPuls, InfraNode and other countries can use it as well.
- The **TankPuls API key** and the charging keys are in the same options.

## Good to know

- The keys are stored in the options of the entry in Home Assistant. They are
  only sent to the provider they belong to, and the integration hides them in
  its error messages.
- Keep a key private. Do not post screenshots of the options.
- Every key is optional except for entries of the type Tankerkönig. Such an
  entry cannot work without a key.
