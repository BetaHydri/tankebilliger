"""Offline tests of the country clients: parsers and behaviour when sources fail."""

from __future__ import annotations

import asyncio
import importlib
import json
from pathlib import Path
import sys
import threading
import types

import pytest

_PACKAGE = Path(__file__).parent.parent / "custom_components" / "tankebilliger"
if "tankebilliger" not in sys.modules:
    _pkg = types.ModuleType("tankebilliger")
    _pkg.__path__ = [str(_PACKAGE)]
    sys.modules["tankebilliger"] = _pkg
countries = importlib.import_module("tankebilliger.countries")
api = importlib.import_module("tankebilliger.api")

COPENHAGEN = (55.6761, 12.5683)

OK_BODY = {
    "items": [
        {
            "facility_number": 969,
            "street": "Englandsvej",
            "house_number": "230",
            "postal_code": "2300",
            "city": "Koebenhavn S",
            "coordinates": {"latitude": 55.638155, "longitude": 12.599495},
            "last_updated_time": "2026-12-03T20:30:53.694859123+01:00",
            "prices": [
                {"product_name": "Blyfri 95", "price": 13.59},
                {"product_name": "Svovlfri Diesel", "price": 15.19},
                {"product_name": "Oktan 100", "price": 17.0},
            ],
        },
        {"facility_number": 1, "coordinates": {}, "prices": []},
    ]
}
SHELL_BODY = [
    {
        "stationId": 7,
        "street": "Vasbygade",
        "houseNumber": "13",
        "postalCode": "2450",
        "city": "Koebenhavn SV",
        "brand": "Shell",
        "coordinates": {"latitude": 55.65, "longitude": 12.54},
        "prices": [
            {
                "productName": "V-Power Diesel",
                "price": 16.19,
                "lastUpdated": "2026-12-03T10:55:03.123",
            },
            {"productName": "V-Power", "price": 18.0},
        ],
    }
]
OIL_BODY = {
    "95E10": [
        {
            "station_id": 5,
            "station_name": "OIL! Test",
            "address": "Testvej 1, 2100 Koebenhavn",
            "gps": "55.70 N, 12.60 E",
            "95E10": 13.5,
            "updated": "2026-12-03 10:00:00",
        }
    ],
    "DieselB7": [],
}


def _run(coro):
    return asyncio.run(coro)


def _denmark(api_key=None):
    return countries.DenmarkClient(None, *COPENHAGEN, 10, api_key)


def _patch_dk(monkeypatch, *, ok=OK_BODY, shell=SHELL_BODY, oil=OIL_BODY):
    async def fake_get_json(session, url, params=None, **kwargs):
        if url == countries.DK_OK_URL:
            body = ok
        elif url == countries.DK_SHELL_URL:
            body = shell
        else:
            body = oil[params["fuelType"]]
        if isinstance(body, Exception):
            raise body
        return body

    monkeypatch.setattr(countries, "_get_json", fake_get_json)


def test_num_and_located():
    assert countries._num("1,459") == pytest.approx(1.459)
    assert countries._num("1,699 EUR") == pytest.approx(1.699)
    assert countries._num(True) is None
    assert countries._num(None) is None
    box = countries._DK_BOX
    assert countries._located(55.6, 12.5, box) == (55.6, 12.5)
    assert countries._located(48.0, 2.0, box) is None
    assert countries._located("x", 12.5, box) is None


def test_denmark_parsers():
    ok = countries.DenmarkClient.parse_ok(OK_BODY)
    assert [s.id for s in ok] == ["ok-969"]
    assert ok[0].prices == {"petrol95": 13.59, "diesel": 15.19}
    shell = countries.DenmarkClient.parse_shell(SHELL_BODY)
    assert shell[0].prices == {"diesel_premium": 16.19}
    oil = countries.DenmarkClient.parse_oil(OIL_BODY)
    assert oil[0].prices == {"petrol95": 13.5}
    assert (oil[0].lat, oil[0].lon) == (55.70, 12.60)


def test_time_zone_parsers_run_off_the_event_loop(monkeypatch):
    threads = []
    zone = countries._zone

    def spy(name):
        threads.append(threading.current_thread())
        return zone(name)

    async def portugal(*args, **kwargs):
        row = {
            "Id": 1,
            "Combustivel": next(iter(countries._PT_NAMES)),
            "Preco": "1,599 EUR",
            "Latitude": 38.7,
            "Longitude": -9.1,
            "DataAtualizacao": "2026-12-03 10:00",
        }
        return json.dumps({"resultado": [row]})

    async def goon(*args, **kwargs):
        item = {
            "productName": next(iter(countries._DK_GOON)),
            "price": 13.5,
            "lastUpdated": "2026-12-03T10:00:00",
        }
        coordinates = {"latitude": 55.65, "longitude": 12.54}
        return {"stations": [{"stationId": 1, "coordinates": coordinates, "prices": [item]}]}

    monkeypatch.setattr(countries, "_zone", spy)
    _patch_dk(monkeypatch)
    _run(_denmark().async_fetch(("petrol95", "diesel", "diesel_premium"), []))
    assert len(threads) >= 2  # Shell and OIL!

    monkeypatch.setattr(countries, "_get_text", portugal)
    client = countries.PortugalClient(None, 38.7, -9.1, 10)
    assert _run(client.async_fetch(countries.PortugalClient.country.fuels, [])).stations

    monkeypatch.setattr(countries, "_get_json", goon)
    assert _run(countries.async_fetch_goon(None, "off-loop-test"))

    assert len(threads) >= 4
    assert threading.main_thread() not in threads


def test_denmark_all_chains(monkeypatch):
    _patch_dk(monkeypatch)
    data = _run(_denmark().async_fetch(("petrol95", "diesel", "diesel_premium"), []))
    assert set(data.stations) == {"ok-969", "shell-7", "oil-5"}


def test_denmark_one_chain_down_keeps_others(monkeypatch):
    _patch_dk(monkeypatch, shell=api.TankConnectionError("down"))
    data = _run(_denmark().async_fetch(("petrol95", "diesel"), []))
    assert set(data.stations) == {"ok-969", "oil-5"}


def test_denmark_unreadable_chain_keeps_others(monkeypatch):
    _patch_dk(monkeypatch, ok={"unexpected": True})
    data = _run(_denmark().async_fetch(("petrol95", "diesel"), []))
    assert set(data.stations) == {"oil-5"}


def test_denmark_chain_reuses_last_data(monkeypatch):
    client = _denmark()
    fuels = ("petrol95", "diesel")
    _patch_dk(monkeypatch)
    _run(client.async_fetch(fuels, []))
    client._cache = None  # force a reload
    _patch_dk(monkeypatch, oil=api.TankConnectionError("down"))
    data = _run(client.async_fetch(fuels, []))
    assert "oil-5" in data.stations


def test_denmark_all_down_raises(monkeypatch):
    down = api.TankConnectionError("down")
    _patch_dk(monkeypatch, ok=down, shell=down, oil=down)
    with pytest.raises(api.TankeBilligerError):
        _run(_denmark().async_fetch(("petrol95",), []))


class _Flaky(countries.CountryClient):
    country = countries.Country("XX", ("diesel",), "test", "test")

    def __init__(self):
        super().__init__(None, 50.0, 10.0, 5)
        self.error: Exception | None = None

    async def _around(self, fuels, lat, lon, radius_km):
        if self.error:
            raise self.error
        station = api.Station(
            id="1", name="s", brand=None, street=None, postcode=None, city=None,
            lat=50.0, lon=10.0, is_open=True,
        )
        station.prices["diesel"] = 1.5
        return {"1": station}


def test_last_data_is_kept_while_source_fails():
    client = _Flaky()
    assert "1" in _run(client.async_fetch(("diesel",), [])).stations
    client.error = api.TankConnectionError("down")
    assert "1" in _run(client.async_fetch(("diesel",), [])).stations


def test_failure_without_earlier_data_raises():
    client = _Flaky()
    client.error = api.TankConnectionError("down")
    with pytest.raises(api.TankConnectionError):
        _run(client.async_fetch(("diesel",), []))


def test_old_data_is_dropped(monkeypatch):
    client = _Flaky()
    _run(client.async_fetch(("diesel",), []))
    client._last = (client._last[0] - countries.STALE_MAX - 1, client._last[1])
    client.error = api.TankConnectionError("down")
    with pytest.raises(api.TankConnectionError):
        _run(client.async_fetch(("diesel",), []))


def test_parser_bug_becomes_data_error():
    client = _Flaky()
    client.error = KeyError("price")
    with pytest.raises(api.TankDataError):
        _run(client.async_fetch(("diesel",), []))


ES_BODY = {
    "Fecha": "03/12/2026 20:00:00",
    "ListaEESSPrecio": [
        {
            "IDEESS": "4500",
            "Rótulo": "REPSOL",
            "Dirección": "CALLE MAYOR 1",
            "C.P.": "28013",
            "Municipio": "Madrid",
            "Horario": "L-D: 24H",
            "Latitud": "40,416775",
            "Longitud (WGS84)": "-3,703790",
            "Precio Gasolina 95 E5": "1,589",
            "Precio Gasolina 95 E10": "",
            "Precio Gasoleo A": "1,529",
            "Tipo Venta": "P",
        },
        {
            "IDEESS": "4501",
            "Rótulo": "COOPERATIVA",
            "Latitud": "40,5",
            "Longitud (WGS84)": "-3,7",
            "Precio Gasoleo A": "1,400",
            "Tipo Venta": "R",
        },
        {
            "IDEESS": "4502",
            "Rótulo": "BROKEN",
            "Latitud": "0",
            "Longitud (WGS84)": "0",
            "Precio Gasoleo A": "1,500",
            "Tipo Venta": "P",
        },
    ],
}


def test_spain_parser():
    stations = countries.SpainClient.parse(ES_BODY)
    assert [s.id for s in stations] == ["4500"]
    station = stations[0]
    assert station.prices == {"e5": 1.589, "diesel": 1.529}
    assert station.open_24h is True
    assert (station.lat, station.lon) == (40.416775, -3.70379)


def test_spain_unexpected_body():
    with pytest.raises(api.TankDataError):
        countries.SpainClient.parse({"foo": []})


NEARBY_BODY = {
    "data": {
        "fuel": "gasoline_95",
        "stations": [
            {
                "id": 12145,
                "name": "Alcampo Jose Paulete",
                "brand": {"slug": "alcampo", "name": "Alcampo"},
                "address": "Calle Jose Paulete,",
                "postal_code": "28000",
                "municipality": {"id": 4354, "name": "Madrid"},
                "lat": 40.393806,
                "lng": -3.654528,
                "is_24h": True,
                "price": 1.299,
                "price_updated_at": "2026-12-01T19:10:00.25554+00:00",
                "distance_km": 4.92,
            },
            {"id": 1, "lat": 0.0, "lng": 0.0, "price": 1.0},
        ],
    },
    "meta": {"last_updated": "2026-12-04T07:10:00.239Z"},
}


def test_spain_fallback_parser():
    stations = countries.SpainClient.parse_nearby({"e5": NEARBY_BODY, "diesel": NEARBY_BODY})
    assert list(stations) == ["12145"]
    station = stations["12145"]
    assert station.prices == {"e5": 1.299, "diesel": 1.299}
    assert station.price_since["e5"] == "2026-12-01T19:10:00.25554+00:00"
    assert (station.name, station.city, station.street) == (
        "Alcampo Jose Paulete",
        "Madrid",
        "Calle Jose Paulete",
    )
    assert station.open_24h is True
    with pytest.raises(api.TankDataError):
        countries.SpainClient.parse_nearby({"e5": {"data": {}}})


def test_spain_uses_fallback_while_ministry_is_down(monkeypatch):
    async def down(*args, **kwargs):
        raise api.TankConnectionError("503")

    async def nearby(session, url, params=None, **kwargs):
        assert url == countries.ES_NEARBY_URL
        return NEARBY_BODY

    monkeypatch.setattr(countries, "_get_text", down)
    monkeypatch.setattr(countries, "_get_json", nearby)
    client = countries.SpainClient(None, 40.4168, -3.7038, 10)
    data = _run(client.async_fetch(("e5", "e10"), []))
    assert list(data.stations["12145"].prices) == ["e5"]
    assert "Gasolina hoy" in client.attribution
    assert client.source_date == "2026-12-04T07:10:00.239Z"


def test_spain_prefers_the_ministry(monkeypatch):
    import json

    async def feed(*args, **kwargs):
        return json.dumps(ES_BODY)

    monkeypatch.setattr(countries, "_get_text", feed)
    client = countries.SpainClient(None, 40.4168, -3.7038, 10)
    data = _run(client.async_fetch(("e5", "diesel"), []))
    assert list(data.stations) == ["4500"]
    assert "Gasolina hoy" not in client.attribution
    assert client.source_date is None


def _station(sid, **prices):
    station = api.Station(
        id=sid, name=sid, brand=None, street=None, postcode=None, city=None,
        lat=45.0, lon=9.0, is_open=True,
    )
    station.prices.update(prices)
    station.price_since.update({fuel: "x" for fuel in prices})
    return station


def test_implausible_prices_are_dropped():
    stations = [_station(f"s{i}", diesel=2.0 + i / 1000) for i in range(30)]
    stations.append(_station("placeholder", diesel=1.0))
    stations.append(_station("typo", diesel=21.0, petrol95=1.9))
    kept = {s.id: s for s in countries.drop_implausible(stations)}
    assert "placeholder" not in kept
    assert "diesel" not in kept["typo"].prices
    assert kept["typo"].prices == {"petrol95": 1.9}
    assert "diesel" not in kept["typo"].price_since


def test_few_samples_are_kept():
    stations = [_station(f"s{i}", diesel=2.0) for i in range(5)] + [_station("odd", diesel=1.0)]
    assert len(countries.drop_implausible(stations)) == 6


def test_italian_extraction_date():
    extraction = countries.ItalyClient.extraction_date
    assert extraction("Estrazione del 2026-12-02\nidImpianto|descCarburante") == "2026-12-02"
    assert extraction("\ufeffEstrazione del 2026-12-02\n") == "2026-12-02"
    assert extraction("something else") is None


def test_croatian_last_modified():
    modified = countries.CroatiaClient.last_modified
    assert modified("Thu, 22 Oct 2026 09:08:33 GMT") == "2026-10-22T09:08:33+00:00"
    assert modified(None) is None
    assert modified("not a date") is None
