"""Live test of the country feeds along a motorhome route (not part of pytest).

Per country one client is created at the first stop, as Home Assistant does,
and the nearby search is called for every stop like a moving tracker would.

Usage: python tests/smoke_route.py [FR AT IT PT ES HR DK]
"""

from __future__ import annotations

import asyncio
import importlib
from pathlib import Path
import ssl
import sys
import time
import types

import aiohttp

_PACKAGE = Path(__file__).parent.parent / "custom_components" / "tankebilliger"
_pkg = types.ModuleType("tankebilliger")
_pkg.__path__ = [str(_PACKAGE)]
sys.modules["tankebilliger"] = _pkg
countries = importlib.import_module("tankebilliger.countries")

NEARBY_KM = 15

# (name, lat, lon): cities, coast, mountains and thinly settled areas
ROUTE = {
    "FR": [
        ("Paris", 48.857, 2.352), ("Lyon", 45.764, 4.835),
        ("Marseille", 43.296, 5.370), ("Nice", 43.700, 7.260),
        ("Strasbourg", 48.573, 7.752), ("Bordeaux", 44.840, -0.580),
        ("Quimper", 47.996, -4.102), ("Cantal (rural)", 45.100, 2.800),
    ],
    "AT": [
        ("Wien", 48.208, 16.374), ("Salzburg", 47.800, 13.040),
        ("Innsbruck", 47.270, 11.390), ("Graz", 47.070, 15.440),
        ("Villach", 46.610, 13.850), ("Lienz (rural)", 46.830, 12.770),
        ("Bregenz", 47.500, 9.750),
    ],
    "IT": [
        ("Milano", 45.464, 9.190), ("Roma", 41.900, 12.500),
        ("Napoli", 40.850, 14.270), ("Rimini", 44.060, 12.570),
        ("Bolzano", 46.500, 11.350), ("Siena (rural)", 43.320, 11.330),
        ("Olbia (Sardinia)", 40.920, 9.500), ("Palermo (Sicily)", 38.120, 13.360),
    ],
    "PT": [
        ("Lisboa", 38.722, -9.139), ("Porto", 41.150, -8.610),
        ("Faro", 37.020, -7.930), ("Evora", 38.570, -7.910),
        ("Braganca (rural)", 41.810, -6.760),
    ],
    "ES": [
        ("Madrid", 40.417, -3.704), ("Barcelona", 41.390, 2.170),
        ("Valencia", 39.470, -0.380), ("Malaga", 36.720, -4.420),
        ("Santiago", 42.880, -8.540), ("Soria (rural)", 41.760, -2.470),
        ("Palma (Mallorca)", 39.570, 2.650),
    ],
    "HR": [
        ("Zagreb", 45.815, 15.982), ("Split", 43.510, 16.440),
        ("Dubrovnik", 42.650, 18.090), ("Rijeka", 45.330, 14.440),
        ("Zadar", 44.120, 15.230), ("Pula", 44.870, 13.850),
        ("Gospic (rural)", 44.550, 15.370),
    ],
    "DK": [
        ("Kobenhavn", 55.676, 12.568), ("Aarhus", 56.160, 10.200),
        ("Odense", 55.400, 10.390), ("Aalborg", 57.050, 9.920),
        ("Esbjerg", 55.470, 8.450), ("Skagen", 57.720, 10.590),
        ("Ringkobing (rural)", 56.090, 8.240),
    ],
}


def _ssl_context() -> ssl.SSLContext | bool:
    try:
        import certifi
    except ImportError:
        return True
    return ssl.create_default_context(cafile=certifi.where())


def _cheapest(stations: dict, fuel: str) -> str:
    prices = [s.prices[fuel] for s in stations.values() if fuel in s.prices]
    return f"{min(prices):.3f}" if prices else "-"


async def run_country(session: aiohttp.ClientSession, code: str) -> list[str]:
    problems: list[str] = []
    stops = ROUTE[code]
    first = stops[0]
    client = countries.create_country_client(session, code, first[1], first[2], 10)
    fuels = client.country.fuels
    started = time.monotonic()
    try:
        data = await client.async_fetch(fuels, [])
    except Exception as err:  # noqa: BLE001
        print(f"{code}: area fetch FAILED {type(err).__name__}: {err}")
        return [f"{code} area fetch: {err!r}"]
    print(
        f"{code} ({client.provider_name}): area {first[0]} -> "
        f"{len(data.stations)} stations in {time.monotonic() - started:.1f}s"
    )
    for name, lat, lon in stops:
        started = time.monotonic()
        try:
            nearby = await client.async_fetch_nearby(fuels, lat, lon, NEARBY_KM, data)
        except Exception as err:  # noqa: BLE001
            print(f"   {name:20} FAILED {type(err).__name__}: {err}")
            problems.append(f"{code} {name}: {err!r}")
            continue
        cols = " ".join(f"{f}={_cheapest(nearby, f)}" for f in fuels[:4])
        print(
            f"   {name:20} {len(nearby):3} stations in {time.monotonic() - started:4.1f}s  {cols}"
        )
        if not nearby:
            problems.append(f"{code} {name}: no stations within {NEARBY_KM} km")
    return problems


async def main(codes: list[str]) -> None:
    connector = aiohttp.TCPConnector(ssl=_ssl_context())
    problems: list[str] = []
    async with aiohttp.ClientSession(connector=connector) as session:
        for code in codes:
            problems += await run_country(session, code)
    print()
    print("PROBLEMS:" if problems else "ALL OK")
    for line in problems:
        print("  -", line)


asyncio.run(main(sys.argv[1:] or list(ROUTE)))
