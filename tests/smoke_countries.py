"""Live smoke test of the country feeds (not part of the pytest run).

Usage: python tests/smoke_countries.py [FR AT IT PT ES HR]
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

# (lat, lon) of a city centre in each country
CENTERS = {
    "FR": (48.8566, 2.3522),
    "AT": (48.2082, 16.3738),
    "IT": (45.4642, 9.19),
    "PT": (38.7223, -9.1393),
    "ES": (40.4168, -3.7038),
    "HR": (45.815, 15.9819),
    "DK": (55.6761, 12.5683),
}


def _ssl_context() -> ssl.SSLContext | bool:
    try:
        import certifi
    except ImportError:
        return True
    return ssl.create_default_context(cafile=certifi.where())


async def main(codes: list[str]) -> None:
    connector = aiohttp.TCPConnector(ssl=_ssl_context())
    async with aiohttp.ClientSession(connector=connector) as session:
        for code in codes:
            lat, lon = CENTERS[code]
            client = countries.create_country_client(session, code, lat, lon, 5)
            fuels = client.country.fuels
            started = time.monotonic()
            try:
                data = await client.async_fetch(fuels, [])
            except Exception as err:  # noqa: BLE001
                print(f"{code}: FAILED {type(err).__name__}: {err}")
                continue
            print(
                f"{code}: {len(data.stations)} stations in {time.monotonic() - started:.1f}s"
                f" ({client.provider_name})"
            )
            for fuel in fuels:
                s = data.summary(fuel)
                if s:
                    print(
                        f"   {fuel:15} min {s.minimum:.3f} avg {s.average:.3f} n={s.count}"
                        f" cheapest: {s.cheapest.name} / {s.cheapest.address}"
                        f" since {s.cheapest.price_since.get(fuel)}"
                    )
            sample = next(iter(data.stations.values()), None)
            if sample:
                print("   sample:", sample)
            nearby = await client.async_fetch_nearby(fuels, lat, lon, 2, data)
            print(f"   nearby(2 km): {len(nearby)}")
            if data.stations:
                sid = next(iter(data.stations))
                far = countries.create_country_client(session, code, lat + 5, lon, 1)
                far_data = await far.async_fetch(fuels, [sid])
                got = far_data.stations.get(sid)
                print(
                    "   tracked lookup outside radius:",
                    (got.name, got.in_area, got.distance_km) if got else "not found",
                )


asyncio.run(main(sys.argv[1:] or list(CENTERS)))
