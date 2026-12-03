"""Live smoke test against both real APIs (not part of the pytest run)."""

from __future__ import annotations

import asyncio
import importlib.util
from pathlib import Path
import sys

import aiohttp

_API = Path(__file__).parent.parent / "custom_components" / "tankebilliger" / "api.py"
_spec = importlib.util.spec_from_file_location("tankebilliger_api", _API)
api = importlib.util.module_from_spec(_spec)
sys.modules["tankebilliger_api"] = api
_spec.loader.exec_module(api)


async def main() -> None:
    async with aiohttp.ClientSession() as session:
        tp = api.TankPulsClient(session, 50.9375, 6.9603, 5)
        data = await tp.async_fetch(["e10", "diesel"], [])
        print("TankPuls stations:", len(data.stations), "open:", data.open_count)
        for fuel in ("e10", "diesel"):
            s = data.summary(fuel)
            print(" ", fuel, s and (s.minimum, s.average, s.median, s.cheapest.name))

        first = next(iter(data.stations))
        far = await api.TankPulsClient(session, 48.1374, 11.5755, 1)._fetch_station(first)
        print("Detail fallback:", far.name, far.prices, far.distance_km)

        cities = await api.async_get_infranode_cities(session)
        print("InfraNode cities:", len(cities))
        inf = await api.InfraNodeClient(session, "koeln").async_fetch(api.FUELS, [])
        print("InfraNode stations:", len(inf.stations), "open:", inf.open_count)
        for fuel in api.FUELS:
            s = inf.summary(fuel)
            print(" ", fuel, s and (s.minimum, s.average, s.median, s.cheapest.name))


asyncio.run(main())
