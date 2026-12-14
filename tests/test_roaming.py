"""Offline tests of the roaming nearby search: country detection, fuel mapping, fallback."""

from __future__ import annotations

import asyncio
import importlib
from pathlib import Path
import sys
import types

import pytest

_PACKAGE = Path(__file__).parent.parent / "custom_components" / "tankebilliger"
if "tankebilliger" not in sys.modules:
    _pkg = types.ModuleType("tankebilliger")
    _pkg.__path__ = [str(_PACKAGE)]
    sys.modules["tankebilliger"] = _pkg
countries = importlib.import_module("tankebilliger.countries")
roaming = importlib.import_module("tankebilliger.roaming")
api = importlib.import_module("tankebilliger.api")

COPENHAGEN = (55.676, 12.568)
BERLIN = (52.52, 13.405)
MUNICH = (48.137, 11.575)
STOCKHOLM = (59.33, 18.07)


def _station(sid: str, prices: dict[str, float]) -> api.Station:
    return api.Station(
        id=sid,
        name=sid,
        brand=None,
        street=None,
        postcode=None,
        city=None,
        lat=55.0,
        lon=12.0,
        is_open=True,
        prices=dict(prices),
        price_since={f: "2026-12-03T10:00:00+01:00" for f in prices},
    )


class FakeClient:
    def __init__(self, fuels, stations=None, error=None, unit="€/L", country=None):
        self.country = country
        if country is None and fuels is not None:
            self.country = types.SimpleNamespace(code="XX", fuels=fuels)
        self.price_unit = unit
        self.price_decimals = 2 if unit != "€/L" else 3
        self.stations = stations or {}
        self.error = error
        self.requested: list[list[str]] = []

    async def async_fetch_nearby(self, fuels, lat, lon, radius, area):
        self.requested.append(list(fuels))
        if self.error:
            raise self.error
        return self.stations


def _roamer(home, clients=None):
    roamer = roaming.Roamer(None, home, (52.5, 13.4), 5.0)
    roamer._clients.update(clients or {})
    return roamer


def _run(coro):
    return asyncio.run(coro)


def test_candidate_countries():
    assert countries.candidate_countries(*COPENHAGEN) == ["DK"]
    assert countries.candidate_countries(*BERLIN) == ["DE"]
    assert countries.candidate_countries(*STOCKHOLM) == []
    # Salzburg lies in the boxes of Germany and Austria.
    assert set(countries.candidate_countries(47.8, 13.04)) == {"DE", "AT"}


def test_plan_fuels_maps_super95_kinds():
    request, alias = roaming.plan_fuels(["e5", "e10", "diesel"], ("petrol95", "diesel"))
    assert request == ["petrol95", "diesel"]
    assert alias == {"e5": ("petrol95",), "e10": ("petrol95",)}

    request, alias = roaming.plan_fuels(["petrol95"], ("e5", "e10", "diesel"))
    assert request == ["e5", "e10"]
    assert alias == {"petrol95": ("e5", "e10")}


def test_plan_fuels_skips_fuels_the_country_lacks():
    request, alias = roaming.plan_fuels(["diesel", "hvo", "diesel_premium"], ("petrol95", "diesel"))
    assert request == ["diesel"]
    assert alias == {}

    request, _ = roaming.plan_fuels(["diesel", "hvo"], ("diesel", "hvo"))
    assert request == ["diesel", "hvo"]


def test_apply_aliases_takes_cheapest_equivalent_and_keeps_originals():
    original = _station("a", {"e5": 1.9, "e10": 1.8, "diesel": 1.7})
    result = roaming.apply_aliases({"a": original}, {"petrol95": ("e5", "e10")})
    assert result["a"].prices["petrol95"] == 1.8
    assert result["a"].price_since["petrol95"] == original.price_since["e10"]
    # The source station (and so a cache of it) is not modified.
    assert "petrol95" not in original.prices


def test_roaming_into_foreign_country_uses_its_source_and_unit():
    home = FakeClient(api.DE_FUELS, country=None)
    home.country = None  # a German source has no country object
    danish = FakeClient(
        ("petrol95", "diesel", "diesel_premium"),
        {"s": _station("s", {"petrol95": 13.5, "diesel": 15.0, "diesel_premium": 16.2})},
        unit="DKK/L",
    )
    roamer = _roamer(home, {"DK": danish})
    result = _run(
        roamer.async_fetch_nearby(
            ["e10", "diesel", "diesel_premium", "hvo"],
            *COPENHAGEN,
            5.0,
            api.TankData(stations={}),
        )
    )
    assert result.country == "DK"
    assert result.unit == "DKK/L"
    assert danish.requested == [["petrol95", "diesel", "diesel_premium"]]
    prices = result.stations["s"].prices
    assert prices["e10"] == 13.5
    assert prices["diesel_premium"] == 16.2
    assert home.requested == []


def test_home_country_is_asked_first_and_borders_fall_through():
    home = FakeClient(api.DE_FUELS)
    home.country = None
    austrian = FakeClient(
        ("petrol95", "diesel"),
        {"s": _station("s", {"petrol95": 1.6, "diesel": 1.5})},
    )
    roamer = _roamer(home, {"AT": austrian})
    result = _run(
        roamer.async_fetch_nearby(
            ["e10", "diesel"], 47.8, 13.04, 5.0, api.TankData(stations={})
        )
    )
    assert home.requested == [["e10", "diesel"]]
    assert result.country == "AT"
    assert result.stations["s"].prices["e10"] == 1.6


def test_empty_result_names_the_country_and_unknown_country_is_empty():
    home = FakeClient(api.DE_FUELS)
    home.country = None
    roamer = _roamer(home)
    area = api.TankData(stations={})
    result = _run(roamer.async_fetch_nearby(["e10"], *BERLIN, 5.0, area))
    assert (result.country, result.stations) == ("DE", {})
    result = _run(roamer.async_fetch_nearby(["e10"], *STOCKHOLM, 5.0, area))
    assert (result.country, result.stations) == (None, {})


def test_all_sources_failing_raises_so_the_last_result_stays():
    home = FakeClient(api.DE_FUELS, error=api.TankConnectionError("down"))
    home.country = None
    roamer = _roamer(home)
    with pytest.raises(api.TankConnectionError):
        _run(roamer.async_fetch_nearby(["e10"], *BERLIN, 5.0, api.TankData(stations={})))


def test_roamer_hands_radius_and_tankpuls_key_to_the_german_client():
    home = FakeClient(api.DE_FUELS)
    home.country = None
    home.provider = "infranode"  # InfraNode has no radius search, so the Roamer asks TankPuls
    roamer = roaming.Roamer(None, home, (52.5, 13.4), 7.5, None, "secret")
    client = roamer._client("DE")
    assert isinstance(client, api.TankPulsClient)
    assert client._radius == 7.5 and client._api_key == "secret"
    assert (client._lat, client._lon) == (52.5, 13.4)
