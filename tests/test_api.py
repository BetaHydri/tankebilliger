"""Offline tests for the HA independent API layer."""

from __future__ import annotations

import importlib.util
from pathlib import Path
import sys
import types

import pytest

_API = Path(__file__).parent.parent / "custom_components" / "tankebilliger" / "api.py"
_spec = importlib.util.spec_from_file_location("tankebilliger_api", _API)
api = importlib.util.module_from_spec(_spec)
sys.modules["tankebilliger_api"] = api
_spec.loader.exec_module(api)


def _station(sid, e10=None, is_open=True, in_area=True, distance=1.0):
    st = api.Station(
        id=sid,
        name=sid,
        brand=None,
        street=None,
        postcode=None,
        city=None,
        lat=None,
        lon=None,
        is_open=is_open,
        distance_km=distance,
        in_area=in_area,
    )
    if e10 is not None:
        st.prices["e10"] = e10
    return st


def test_summary_ignores_closed_and_out_of_area():
    data = api.TankData(
        stations={
            "a": _station("a", 1.80),
            "b": _station("b", 1.70, is_open=False),
            "c": _station("c", 1.60, in_area=False),
            "d": _station("d", 1.90),
            "e": _station("e"),
        }
    )
    summary = data.summary("e10")
    assert summary.cheapest.id == "a"
    assert summary.minimum == 1.80
    assert summary.average == 1.85
    assert summary.count == 2
    assert data.summary("diesel") is None
    assert data.open_count == 3
    assert data.total_count == 4


def test_summary_tie_breaks_by_distance():
    data = api.TankData(
        stations={
            "far": _station("far", 1.75, distance=3.0),
            "near": _station("near", 1.75, distance=0.5),
        }
    )
    assert data.summary("e10").cheapest.id == "near"


def test_tankpuls_parsing():
    raw = {
        "id": "x",
        "name": "Aral",
        "brandName": "ARAL",
        "street": "Hauptstr. 1",
        "postcode": "50667",
        "city": "Köln",
        "lat": 50.9,
        "lng": 6.9,
        "status": "open",
        "priceCents": 1799,
        "priceTs": "2026-12-03T07:00:00.000Z",
        "distanceM": 1234,
    }
    st = api._parse_tankpuls_station(raw)
    api._add_tankpuls_price(st, "e10", raw)
    assert st.is_open
    assert st.prices == {"e10": 1.799}
    assert st.distance_km == 1.23
    assert st.address == "Hauptstr. 1, 50667 Köln"


def test_tankpuls_opening_hours():
    raw = {
        "id": "x",
        "status": "open",
        "isOpen24h": False,
        "openingHours": [
            {
                "days": ["mon", "tue"],
                "times": [{"open": "06:00", "close": "22:00"}],
            },
            {"days": ["sun"], "times": [{"open": "08:00", "close": "20:00"}]},
            {"days": ["sat"], "times": [{"open": "08:00"}]},
        ],
    }
    st = api._parse_tankpuls_station(raw)
    assert not st.open_24h
    assert st.opening_hours == [
        {"days": ["mon", "tue"], "open": "06:00", "close": "22:00"},
        {"days": ["sun"], "open": "08:00", "close": "20:00"},
    ]
    assert api._parse_tankpuls_station({"id": "y", "isOpen24h": True}).open_24h


def test_infranode_parsing():
    body = {
        "data": {
            "retrieved_at": "2026-12-03T07:35:33Z",
            "observed_at": None,
            "payload": {
                "stations": [
                    {
                        "station_id": "s1",
                        "name": "Shell",
                        "brand": "Shell",
                        "e5": 1.839,
                        "e10": None,
                        "diesel": 2.059,
                        "is_open": False,
                        "distance_km": 1.8,
                        "lat": 50.9,
                        "lon": 6.98,
                        "street": "Messekreisel",
                        "house_number": "1",
                        "post_code": "50679",
                        "place": "Koeln",
                    }
                ]
            },
        },
        "meta": {"source_status": "ok"},
    }
    data = api.parse_infranode(body)
    st = data.stations["s1"]
    assert st.prices == {"e5": 1.839, "diesel": 2.059}
    assert st.street == "Messekreisel 1"
    assert not st.is_open
    assert data.retrieved_at == "2026-12-03T07:35:33Z"


def test_infranode_no_data_gives_empty():
    data = api.parse_infranode(
        {"data": {"payload": None}, "meta": {"source_status": "no_data"}}
    )
    assert data.stations == {}


def _located(sid, e10, **kwargs):
    st = _station(sid, e10, **kwargs)
    st.lat, st.lon = 48.1, 11.5
    return st


def test_map_stations_cheapest_plus_tracked():
    data = api.TankData(
        stations={
            "a": _located("a", 1.80),
            "b": _located("b", 1.70),
            "c": _located("c", 1.90),
            "closed": _located("closed", 1.50, is_open=False),
            "far": _located("far", 1.40, in_area=False),
            "nopos": _station("nopos", 1.10),
        }
    )
    assert [s.id for s in data.map_stations("e10", 2)] == ["b", "a"]
    ids = [s.id for s in data.map_stations("e10", 1, tracked=["c", "far", "nopos"])]
    assert ids == ["b", "c", "far"]
    assert data.map_stations("e10", 0) == []
    assert data.map_stations("diesel", 5, tracked=["a"]) == []


def _load_marker():
    # marker.py uses a relative import of api.py, so load both as one package.
    pkg = types.ModuleType("tbpkg")
    pkg.__path__ = [str(_API.parent)]
    sys.modules["tbpkg"] = pkg
    sys.modules["tbpkg.api"] = api
    spec = importlib.util.spec_from_file_location(
        "tbpkg.marker", _API.with_name("marker.py")
    )
    marker = importlib.util.module_from_spec(spec)
    sys.modules["tbpkg.marker"] = marker
    spec.loader.exec_module(marker)
    return marker


def test_marker_svg():
    marker = _load_marker()
    svg = marker.render_marker("e10", 1728)
    assert svg.startswith("<svg") and svg.endswith("</svg>")
    assert "1,72" in svg and ">8<" in svg and "E10" in svg
    assert marker.FUEL_COLORS["e10"][0] in svg
    with pytest.raises(ValueError):
        marker.render_marker("kerosene", 1000)


def test_haversine():
    assert abs(api.haversine_km(50.9375, 6.9603, 50.9375, 6.9603)) < 1e-6
    assert 5 < api.haversine_km(50.9375, 6.9603, 50.9375, 7.0403) < 6


def test_normalize_ts():
    assert api.normalize_ts("2026-09-30 08:15:02.321+00") == "2026-09-30T08:15:02.321+00:00"
    assert api.normalize_ts("2026-09-30 08:15:02+02") == "2026-09-30T08:15:02+02:00"
    assert api.normalize_ts("2026-09-30T08:15:02.000Z") == "2026-09-30T08:15:02.000Z"
    assert api.normalize_ts(None) is None


def test_nearby_top_and_summary():
    data = api.TankData(
        stations={},
        nearby={
            "a": _located("a", 1.80),
            "b": _located("b", 1.70),
            "closed": _located("closed", 1.50, is_open=False),
            "c": _located("c", 1.90),
        },
    )
    assert [s.id for s in data.nearby_top("e10", 2)] == ["b", "a"]
    assert data.nearby_top("e10", 0) == []
    assert data.nearby_top("diesel", 3) == []
    summary = data.nearby_summary("e10")
    assert summary.cheapest.id == "b" and summary.count == 3
    assert data.find_station("c").id == "c"
    assert data.find_station("missing") is None


def test_nearby_nearest_sorted_by_distance():
    data = api.TankData(
        stations={},
        nearby={
            "far": _located("far", 1.60, distance=4.0),
            "near": _located("near", 1.90, distance=1.5),
            "closed": _located("closed", 1.50, is_open=False, distance=0.5),
            "mid": _located("mid", 1.70, distance=2.5),
        },
    )
    assert [s.id for s in data.nearby_nearest("e10", 2)] == ["near", "mid"]
    assert data.nearby_nearest("e10", 0) == []
    assert data.nearby_nearest("diesel", 3) == []


def test_map_stations_include_nearby():
    data = api.TankData(
        stations={"a": _located("a", 1.80)},
        nearby={"n1": _located("n1", 1.60), "n2": _located("n2", 1.99)},
    )
    assert {s.id for s in data.map_stations("e10", 1)} == {"a", "n1"}


def test_infranode_nearby_filters_by_radius():
    import asyncio

    near, far = _station("near", 1.70), _station("far", 1.60)
    near.lat, near.lon = 50.9380, 6.9610
    far.lat, far.lon = 51.2, 7.5
    area = api.TankData(stations={"near": near, "far": far})
    client = api.InfraNodeClient(None, "koeln")
    found = asyncio.run(
        client.async_fetch_nearby(["e10"], 50.9375, 6.9603, 3.0, area)
    )
    assert list(found) == ["near"]
    assert found["near"].distance_km < 0.2
    assert area.stations["near"].distance_km == 1.0


_POI = {
    "ID": 148527,
    "AddressInfo": {
        "Title": "Ladepark",
        "AddressLine1": "Frankfurter Ring 200",
        "Town": "München",
        "Postcode": "80807",
        "Latitude": 48.19,
        "Longitude": 11.6,
    },
    "OperatorInfo": {"Title": "EnBW"},
    "UsageType": {"Title": "Public"},
    "UsageCost": "0.59 EUR/kWh",
    "StatusType": {"IsOperational": True},
    "NumberOfPoints": 8,
    "Connections": [
        {
            "ConnectionType": {"Title": "CCS (Type 2)"},
            "PowerKW": 150,
            "CurrentType": {"Title": "DC"},
            "Quantity": 4,
        },
        {"ConnectionType": {"Title": "Type 2"}, "PowerKW": 22.0},
    ],
}


def test_parse_ocm_poi():
    charger = api.parse_ocm_poi(_POI)
    assert charger.id == "148527" and charger.name == "Ladepark"
    assert charger.operator == "EnBW" and charger.points == 8
    assert charger.max_power_kw == 150.0
    assert charger.address == "Frankfurter Ring 200, 80807 München"
    assert charger.cost == "0.59 EUR/kWh"
    assert [c["type"] for c in charger.connectors] == ["CCS (Type 2)", "Type 2"]
    assert charger.connectors[1]["quantity"] == 1


def test_parse_ocm_poi_keeps_only_numbers_as_counts():
    hostile = "<img src=x onerror=alert(1)>"
    raw = {**_POI, "NumberOfPoints": hostile, "Connections": [{"Quantity": hostile}]}
    charger = api.parse_ocm_poi(raw)
    assert charger.points is None
    assert charger.connectors[0]["quantity"] == 1
    assert api.parse_ocm_poi({**_POI, "NumberOfPoints": "4"}).points == 4


def test_parse_ocm_poi_skips_unusable():
    broken = {**_POI, "StatusType": {"IsOperational": False}}
    assert api.parse_ocm_poi(broken) is None
    assert api.parse_ocm_poi({**_POI, "AddressInfo": {"Title": "x"}}) is None
    unknown = {**_POI, "StatusType": None, "Connections": None}
    assert api.parse_ocm_poi(unknown).max_power_kw is None


def test_nearest_chargers_sorted_by_distance():
    def make(cid, km, kw):
        return api.Charger(
            id=cid, name=cid, operator=None, street=None, postcode=None,
            city=None, lat=48.0, lon=11.0, distance_km=km, max_power_kw=kw,
        )

    data = api.TankData(
        stations={},
        chargers={"a": make("a", 2.0, 50), "b": make("b", 1.0, 22), "c": make("c", 1.0, 150)},
    )
    assert [c.id for c in data.nearest_chargers(2)] == ["c", "b"]
    assert data.nearest_chargers(0) == []


class _Resp:
    def __init__(self, status, body):
        self.status, self._body = status, body

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        return False

    def raise_for_status(self):
        pass

    async def json(self, content_type=None):
        return self._body


class _Session:
    def __init__(self, status, body):
        self._resp, self.calls = _Resp(status, body), []

    def get(self, url, params=None, headers=None, timeout=None):
        self.calls.append((url, params, headers))
        return self._resp


def test_open_charge_map_client_sends_key_as_header():
    import asyncio

    session = _Session(200, [_POI, {**_POI, "ID": 2, "StatusType": {"IsOperational": False}}])
    client = api.OpenChargeMapClient(session, "secret")
    found = asyncio.run(client.async_fetch(48.19, 11.6, 5.0))
    url, params, headers = session.calls[0]
    assert headers["X-API-Key"] == "secret"
    assert "secret" not in str(params) and "secret" not in url
    assert params["distanceunit"] == "km" and params["distance"] == "5.0"
    assert params["client"] == "tankebilliger"
    assert list(found) == ["148527"]
    assert found["148527"].distance_km == 0.0


def test_open_charge_map_client_rejects_bad_key():
    import asyncio

    for status in (401, 403):
        client = api.OpenChargeMapClient(_Session(status, None), "bad")
        with pytest.raises(api.TankAuthError):
            asyncio.run(client.async_validate())


def test_tankpuls_search_stays_within_the_api_limit():
    import asyncio

    session = _Session(200, {"items": []})
    client = api.TankPulsClient(session, 48.18, 11.63, 10.0)
    asyncio.run(client._search("diesel"))
    assert int(session.calls[0][1]["limit"]) == api.TANKPULS_MAX_LIMIT == 100


class _Source:
    def __init__(self, result=None, error=None):
        self.result, self.error = result, error

    async def async_fetch(self, lat, lon, radius_km):
        if self.error:
            raise self.error
        return self.result


_NOBIL_CCS = {
    "4": {"attrtypeid": "4", "attrvalid": "39", "trans": "CCS/Combo", "attrval": "39"},
    "5": {"attrtypeid": "5", "attrvalid": "24", "trans": "150 kW DC", "attrval": "24"},
    "20": {"attrtypeid": "20", "attrvalid": "4", "trans": "Mode 4", "attrval": "4"},
}
_NOBIL = {
    "csmd": {
        "id": 12345, "name": "Fjordgata", "Street": "Fjordgata", "House_number": "5",
        "Zipcode": "0150", "City": "Oslo", "Owned_by": "Eier", "Operator": "Mer",
        "Number_charging_points": "3", "Position": "(59.9100,10.7500)",
        "Updated": "2026-11-20 10:00:00",
    },
    "attr": {
        "st": {"2": {"attrtypeid": "2", "attrvalid": "1", "trans": "Public", "attrval": "1"}},
        "conn": {
            "1": _NOBIL_CCS,
            "2": _NOBIL_CCS,
            "3": {
                "4": {"attrvalid": "32", "trans": "Type 2", "attrval": "32"},
                "5": {"attrvalid": "11", "trans": "22 kW - 400V 3-phase max 32A"},
            },
            "4": {
                "4": {"attrvalid": "32", "trans": "Type 2", "attrval": "32"},
                "9": {"attrvalid": "1", "trans": "Out of service"},
            },
        },
    },
}


def test_parse_nobil_station():
    charger = api.parse_nobil_station(_NOBIL)
    assert charger.id == "nobil-12345" and charger.name == "Fjordgata"
    assert charger.operator == "Mer" and charger.points == 3
    assert charger.address == "Fjordgata 5, 0150 Oslo"
    assert (charger.lat, charger.lon) == (59.91, 10.75)
    assert charger.max_power_kw == 150.0 and charger.usage == "Public"
    assert charger.source == "nobil"
    assert charger.connectors == [
        {"type": "CCS/Combo", "power_kw": 150.0, "current": "DC", "quantity": 2},
        {"type": "Type 2", "power_kw": 22.0, "current": "AC", "quantity": 1},
    ]


def test_parse_nobil_station_skips_unusable():
    residents = {**_NOBIL, "attr": {"st": {"2": {"attrvalid": "5"}}, "conn": {}}}
    assert api.parse_nobil_station(residents) is None
    assert api.parse_nobil_station({**_NOBIL, "csmd": {"id": 1, "Position": "()"}}) is None
    assert api.parse_nobil_station({"attr": {}}) is None
    bare = api.parse_nobil_station({"csmd": _NOBIL["csmd"], "attr": []})
    assert bare.max_power_kw is None and bare.points == 3


def test_nobil_client_fetches_near_a_point():
    import asyncio

    session = _Session(200, {"chargerstations": [_NOBIL]})
    found = asyncio.run(api.NobilClient(session, "secret").async_fetch(59.91, 10.75, 5.0))
    url, params, _ = session.calls[0]
    assert url == api.NOBIL_URL and params["apikey"] == "secret"
    assert params["type"] == "near" and params["distance"] == "5000"
    assert list(found) == ["nobil-12345"] and found["nobil-12345"].distance_km == 0.0

    # Outside the Nordic countries nothing is asked.
    session = _Session(200, {"chargerstations": [_NOBIL]})
    assert asyncio.run(api.NobilClient(session, "secret").async_fetch(48.19, 11.6, 5.0)) == {}
    assert session.calls == []


def test_nobil_client_errors():
    import asyncio

    import aiohttp

    class Boom:
        def get(self, url, params=None, headers=None, timeout=None):
            raise aiohttp.ClientError(f"500, url='{url}?apikey={params['apikey']}'")

    with pytest.raises(api.TankConnectionError) as err:
        asyncio.run(api.NobilClient(Boom(), "secret").async_validate())
    assert "secret" not in str(err.value)

    for status in (401, 403):
        with pytest.raises(api.TankAuthError):
            asyncio.run(api.NobilClient(_Session(status, None), "bad").async_validate())
    with pytest.raises(api.TankAuthError):
        asyncio.run(api.NobilClient(_Session(200, {"error": "Invalid API key"}), "bad").async_validate())
    with pytest.raises(api.TankDataError):
        asyncio.run(api.NobilClient(_Session(200, {"foo": 1}), "k").async_validate())


def test_charger_client_uses_nobil_first_with_a_key():
    client = api.ChargerClient(_Session(200, {}), "ocm", "nobil")
    assert [name for name, _ in client._sources][:2] == ["NOBIL", "Open Charge Map"]
    assert "NOBIL" in client.attribution
    assert "NOBIL" not in api.ChargerClient(_Session(200, {}), "ocm").attribution


def _charger(cid, lat, power=None, source="osm"):
    return api.Charger(
        id=cid, name=cid, operator=None, street=None, postcode=None, city=None,
        lat=lat, lon=11.6, max_power_kw=power, source=source,
    )


def test_merge_chargers_does_not_overwrite_listed_power():
    osm = _charger("osm", 48.19, power=22)
    osm.connectors = [{"type": "Type 2", "power_kw": 22, "current": "AC", "quantity": 2}]
    bnetza = _charger("bn", 48.19, power=150, source="bnetza")
    bnetza.connectors = [{"type": "CCS", "power_kw": 150, "current": "DC", "quantity": 1}]
    merged = api.merge_chargers({"osm": osm}, {"bn": bnetza})
    assert list(merged) == ["osm"]
    assert merged["osm"].max_power_kw == 22
    assert merged["osm"].connectors[0]["current"] == "AC"


def test_merge_chargers_fills_missing_power():
    osm = _charger("osm", 48.19)
    osm.connectors = [{"type": "Type 2", "power_kw": None, "current": "", "quantity": 1}]
    bnetza = _charger("bn", 48.19, power=150, source="bnetza")
    bnetza.connectors = [{"type": "CCS", "power_kw": 150, "current": "DC", "quantity": 1}]
    merged = api.merge_chargers({"osm": osm}, {"bn": bnetza})
    assert merged["osm"].max_power_kw == 150
    assert merged["osm"].connectors[0]["current"] == "DC"


def test_merge_chargers_fills_missing_text_fields():
    bnetza = _charger("bn", 48.19, power=150, source="bnetza")
    bnetza.operator = "EnBW"
    bnetza.name = "EnBW"
    osm = _charger("osm", 48.19)
    osm.name = "Schnellladepark Nord"
    osm.street = "Hauptstr. 1"
    merged = api.merge_chargers({"bn": bnetza}, {"osm": osm})
    site = merged["bn"]
    assert site.max_power_kw == 150
    assert site.name == "Schnellladepark Nord"
    assert site.street == "Hauptstr. 1"
    assert site.operator == "EnBW"


def test_charger_client_survives_failing_sources(caplog):
    import asyncio

    client = api.ChargerClient(_Session(200, {}))
    good = _Source({"ok": _charger("ok", 48.19)})
    client._sources = [
        ("A", _Source(error=RuntimeError("boom"))),
        ("B", good),
        ("C", _Source(error=TimeoutError())),
    ]
    with caplog.at_level("WARNING"):
        found = asyncio.run(client.async_fetch(48.19, 11.6, 5.0))
        asyncio.run(client.async_fetch(48.19, 11.6, 5.0))
    assert list(found) == ["ok"]
    assert sum("not available" in r.getMessage() for r in caplog.records) == 2

    # A source that was good once keeps its last data while it is down.
    good.error = RuntimeError("down")
    assert list(asyncio.run(client.async_fetch(48.19, 11.6, 5.0))) == ["ok"]

    # Far from the old position the old sites would be wrong, so nothing is kept.
    assert asyncio.run(client.async_fetch(55.67, 12.57, 5.0)) == {}


def test_charger_client_never_raises_when_all_sources_fail():
    import asyncio

    client = api.ChargerClient(_Session(200, {}))
    client._sources = [("A", _Source(error=api.TankConnectionError("x")))]
    assert asyncio.run(client.async_fetch(48.19, 11.6, 5.0)) == {}


def test_parse_bnetza_stations_groups_and_filters():
    ccs = {"type": "DC Fahrzeugkupplung Typ Combo 2 (CCS)", "power_kw": 150}
    typ2 = {"type": "AC Typ 2 Steckdose", "power_kw": 22}
    base = {"operator": "X", "lat": 48.19, "lon": 11.64, "status": "In Betrieb", "points": 2}
    sites = api.parse_bnetza_stations(
        [
            {**base, "station_id": "1", "power_kw": 150, "connectors": [ccs, ccs]},
            {**base, "station_id": "2", "power_kw": 22, "connectors": [typ2]},
            {**base, "station_id": "3", "status": "Außer Betrieb"},
            {"operator": "Y", "status": "In Betrieb"},
        ]
    )
    assert len(sites) == 1
    site = sites[0]
    assert site.max_power_kw == 150 and site.points == 4 and site.source == "bnetza"
    dc = [c for c in site.connectors if c["current"] == "DC"]
    assert dc == [{"type": "CCS (Type 2)", "power_kw": 150, "current": "DC", "quantity": 2}]


def test_bnetza_device_power_is_not_point_power():
    # The register's device power (44 kW) is the total of four 11 kW points.
    typ2 = {"type": "AC Typ 2 Steckdose", "power_kw": 11.0}
    sites = api.parse_bnetza_stations(
        [
            {
                "operator": "X", "lat": 48.18, "lon": 11.63, "status": "In Betrieb",
                "station_id": "1", "power_kw": 44.0, "points": 4, "connectors": [typ2] * 4,
            }
        ]
    )
    assert sites[0].max_power_kw == 11.0 and sites[0].points == 4


def test_bnetza_current_comes_from_the_listed_type():
    ac = {"type": "AC Typ 2 Steckdose", "power_kw": 22}
    dc = {"type": "DC CHAdeMO", "power_kw": 50}
    unknown = {"type": "Typ 2", "power_kw": 11}
    site = api.parse_bnetza_stations(
        [
            {
                "operator": "X", "lat": 48.18, "lon": 11.63, "status": "In Betrieb",
                "station_id": "1", "points": 3, "connectors": [ac, dc, unknown],
            }
        ]
    )[0]
    assert sorted(c["current"] for c in site.connectors) == ["", "AC", "DC"]


def test_bnetza_client_picks_nearest_city():
    import asyncio

    class Routed:
        def __init__(self):
            self.calls = []

        def get(self, url, params=None, headers=None, timeout=None):
            self.calls.append(url)
            if url.endswith("/cities"):
                body = {"data": [
                    {"slug": "berlin", "geo": {"lat": 52.52, "lon": 13.4}},
                    {"slug": "muenchen", "geo": {"lat": 48.137, "lon": 11.575}},
                ]}
            else:
                body = {"data": {"payload": {"stations": [
                    {"operator": "X", "lat": 48.191, "lon": 11.639, "status": "In Betrieb",
                     "power_kw": 150, "points": 2, "station_id": "1"},
                    {"operator": "Far", "lat": 48.9, "lon": 11.6, "status": "In Betrieb",
                     "power_kw": 22, "station_id": "2"},
                ]}}}
            return _Resp(200, body)

    session = Routed()
    client = api.BnetzaChargerClient(session)
    found = asyncio.run(client.async_fetch(48.19, 11.64, 5.0))
    assert list(found) == ["bnetza-1"]
    assert session.calls[1].endswith("/cities/muenchen/charging")
    assert asyncio.run(client.async_fetch(0.0, 0.0, 5.0)) == {}


def test_charger_marker_svg():
    marker = _load_marker()
    svg = marker.render_charger_marker(150)
    assert svg.startswith("<svg") and "150 kW" in svg
    assert "kW" not in marker.render_charger_marker(0)


def _mt_entry(mt_id, lat, lon, zip_code, prices, mts_id=None):
    return {"id": mt_id, "mtsId": mts_id, "lat": lat, "lon": lon, "zipCode": zip_code, "prices": prices}


def _mt_price(fuel_id, price, date="2026-12-08T07:00:00+01:00"):
    return {"fuelId": fuel_id, "price": price, "date": date}


_NOW = api.datetime(2026, 12, 8, 8, 0, tzinfo=api.UTC)


def test_match_mehrtanken_by_id_then_by_position():
    by_id = _station("uuid-1")
    near = _station("tp-2")
    far = _station("tp-3")
    near.lat, near.lon, near.postcode = 50.9500, 6.9600, "50667"
    far.lat, far.lon, far.postcode = 50.9500, 6.9700, "50667"
    entries = [
        _mt_entry("m1", 0, 0, "1", [], mts_id="uuid-1"),
        _mt_entry("m2", 50.9505, 6.9601, "50667", []),
        _mt_entry("m3", 50.9500, 6.9600, "99999", []),
    ]
    pairs = api.match_mehrtanken([by_id, near, far], entries)
    assert pairs["uuid-1"]["id"] == "m1"
    assert pairs["tp-2"]["id"] == "m2"  # m3 is as near but has another postcode
    assert "tp-3" not in pairs


def test_match_mehrtanken_pairs_each_entry_once():
    a, b = _station("a"), _station("b")
    a.lat, a.lon = 50.9500, 6.9600
    b.lat, b.lon = 50.9501, 6.9600
    pairs = api.match_mehrtanken([a, b], [_mt_entry("m1", 50.9500, 6.9600, None, [])])
    assert list(pairs) == ["a"]


def test_apply_mehrtanken_prices_takes_cheapest_variant_and_skips_stale():
    station = _station("a")
    items = [
        _mt_price(7, "2.099"),
        _mt_price(9, "2.049"),
        _mt_price(35, "-.---"),
        _mt_price(12, "1.099", date="2026-11-17T11:45:33+01:00"),
        _mt_price(3, "1.919", date="2026-12-07T19:00:00+01:00"),
    ]
    api.apply_mehrtanken_prices(station, items, ["diesel_premium", "hvo", "lpg", "petrol98"], _NOW)
    assert station.prices == {"diesel_premium": 2.049, "petrol98": 1.919}
    assert station.price_since["diesel_premium"] == "2026-12-08T07:00:00+01:00"


class _PostSession:
    def __init__(self, listing, detail=None):
        self.listing, self.detail, self.calls = listing, detail, []

    def post(self, url, json=None, headers=None, timeout=None):
        self.calls.append((url, json))
        if url.endswith("/poi-detail/"):
            return _Resp(200, self.detail)
        wanted = int(json["fuelType"])
        return _Resp(200, [
            {**e, "prices": [p for p in e["prices"] if p["fuelId"] == wanted]}
            for e in self.listing
        ])


def _fresh(fuel_id, price):
    return _mt_price(fuel_id, price, date=api.datetime.now(api.UTC).isoformat())


def test_mehrtanken_enrich_adds_extra_fuels_by_station_id():
    import asyncio

    station = _station("uuid-1")
    station.lat, station.lon = 50.95, 6.96
    session = _PostSession([
        _mt_entry("m1", 50.95, 6.96, None, [_fresh(12, "1.099"), _fresh(3, "1.949")], mts_id="uuid-1")
    ])
    client = api.MehrTankenClient(session)
    asyncio.run(client.async_enrich([station], ["e10", "lpg", "petrol98"]))
    assert station.prices == {"lpg": 1.099, "petrol98": 1.949}
    assert client.used
    assert len(session.calls) == 4  # three Super Plus variants and Autogas


def test_mehrtanken_enrich_ignores_plain_fuels():
    import asyncio

    session = _PostSession([])
    station = _station("a")
    station.lat, station.lon = 50.95, 6.96
    client = api.MehrTankenClient(session)
    asyncio.run(client.async_enrich([station], ["e5", "e10", "diesel"]))
    assert session.calls == [] and not client.used


def test_mehrtanken_enrich_station_outside_the_area_uses_poi_detail():
    import asyncio

    station = _station("tp-9", in_area=False)
    station.lat, station.lon = 50.95, 6.96
    detail = {"station": {"prices": [_fresh(35, "2.009"), _fresh(4, "1.919")]}}
    session = _PostSession([_mt_entry("m9", 50.9501, 6.9601, None, [_fresh(4, "1.919")])], detail)
    asyncio.run(api.MehrTankenClient(session).async_enrich([station], ["hvo"]))
    assert station.prices == {"hvo": 2.009}
    assert session.calls[-1][1]["serviceStationId"] == "m9"


def test_mehrtanken_failure_keeps_the_stations():
    import asyncio

    class _Down:
        def post(self, *args, **kwargs):
            raise api.aiohttp.ClientError("down")

    station = _station("a")
    station.lat, station.lon = 50.95, 6.96
    station.prices["e10"] = 1.7
    asyncio.run(api.MehrTankenClient(_Down()).async_enrich([station], ["lpg"]))
    assert station.prices == {"e10": 1.7}


def test_tankpuls_searches_e10_when_only_extra_fuels_are_wanted():
    import asyncio

    class _TankPuls(api.TankPulsClient):
        async def _search(self, fuel, limit=api.TANKPULS_MAX_LIMIT, center=None):
            self.searched = getattr(self, "searched", []) + [fuel]
            return [{"id": "tp-1", "name": "A", "status": "open", "lat": 50.95, "lng": 6.96, "priceCents": 1749}]

    client = _TankPuls(_PostSession([
        _mt_entry("m1", 50.95, 6.96, None, [_fresh(35, "2.009")])
    ]), 50.95, 6.96, 5)
    stations = asyncio.run(client.async_fetch_nearby(["hvo"], 50.95, 6.96, 5, None))
    assert client.searched == ["e10"]
    assert stations["tp-1"].prices == {"hvo": 2.009}
    assert "Mehr-Tanken" in client.attribution


def test_mehrtanken_nearby_reuses_known_prices_within_the_interval():
    import asyncio

    runs = []

    class _Counting(api.MehrTankenClient):
        async def _enrich_area(self, stations, wanted, area=None):
            runs.append(len(stations))
            for station in stations:
                station.prices["lpg"] = 1.099
                station.price_since["lpg"] = api.datetime.now(api.UTC).isoformat()
            return []

    def make(*ids):
        stations = [_station(i) for i in ids]
        for s in stations:
            s.lat, s.lon = 50.95, 6.96
        return stations

    client = _Counting(None)
    first = make("a", "b")
    asyncio.run(client.async_enrich(first, ["lpg"], 300.0))
    again = make("a", "c")
    asyncio.run(client.async_enrich(again, ["lpg"], 300.0))
    assert runs == [2]  # the second lookup asked nothing
    assert again[0].prices == {"lpg": 1.099}  # known station keeps its price
    assert again[1].prices == {}  # a new station waits for the next lookup
    # A stopped tracker asks again at once.
    asyncio.run(client.async_enrich(make("a", "c"), ["lpg"], 0.0))
    assert runs == [2, 2]


def test_mehrtanken_area_lookup_is_not_throttled():
    import asyncio

    runs = []

    class _Counting(api.MehrTankenClient):
        async def _enrich_area(self, stations, wanted, area=None):
            runs.append(1)
            return []

    station = _station("a")
    station.lat, station.lon = 50.95, 6.96
    client = _Counting(None)
    for _ in range(2):
        asyncio.run(client.async_enrich([station], ["lpg"]))
    assert runs == [1, 1]


def test_station_texts_are_unescaped():
    station = _station("a")
    station = api.replace(station, name="OIL! tank &amp; go", street="Boschstr. 12", brand=None)
    assert station.name == "OIL! tank & go"
    assert station.brand is None and station.street == "Boschstr. 12"


def test_tankpuls_station_is_closed_only_when_reported_closed():
    base = {"id": "a", "name": "A", "lat": 50.0, "lng": 7.0}
    assert api._parse_tankpuls_station({**base, "status": "open"}).is_open
    assert api._parse_tankpuls_station({**base, "status": "no_prices"}).is_open
    assert api._parse_tankpuls_station(base).is_open
    assert not api._parse_tankpuls_station({**base, "status": "closed"}).is_open


def test_mehrtanken_adds_stations_missing_in_the_mtsk_search():
    import asyncio

    known = _station("tp-1")
    known.lat, known.lon = 50.95, 6.96
    session = _PostSession([
        _mt_entry("m1", 50.9501, 6.9601, None, [_fresh(12, "1.099")]),  # same place as tp-1
        {**_mt_entry("m2", 50.96, 6.97, "50667", [_fresh(12, "1.059")]),
         "name": "Autogas Tank", "address": "Hauptstr. 1", "city": "Koeln", "open": True},
        {**_mt_entry("m3", 51.5, 7.5, None, [_fresh(12, "1.0")]), "name": "Far away"},
    ])
    client = api.MehrTankenClient(session)
    extra = asyncio.run(client.async_enrich([known], ["lpg"], None, (50.95, 6.96, 3.0)))
    assert known.prices == {"lpg": 1.099}
    assert [s.name for s in extra] == ["Autogas Tank"]
    assert extra[0].prices == {"lpg": 1.059} and extra[0].is_open
    assert extra[0].street == "Hauptstr. 1" and 0 < extra[0].distance_km < 3


def test_mehrtanken_only_stations_survive_a_throttled_lookup():
    import asyncio

    session = _PostSession([
        {**_mt_entry("m2", 50.96, 6.97, None, [_fresh(12, "1.059")]), "name": "Autogas Tank"},
    ])
    client = api.MehrTankenClient(session)
    first = asyncio.run(client.async_enrich([], ["lpg"], 300.0, (50.95, 6.96, 3.0)))
    again = asyncio.run(client.async_enrich([], ["lpg"], 300.0, (50.951, 6.961, 3.0)))
    assert [s.name for s in first] == [s.name for s in again] == ["Autogas Tank"]
    assert len(session.calls) == len(api.MEHRTANKEN_IDS["lpg"])


def _mtsk(fuel_id, price):
    return {**_fresh(fuel_id, price), "source": "mts"}


class _ForbiddenSession(_PostSession):
    """TankPuls answers 403 to every request, Mehr-Tanken works."""

    def __init__(self, listing, status=403):
        super().__init__(listing)
        self.status, self.gets = status, []

    def get(self, url, params=None, headers=None, timeout=None):
        self.gets.append((url, params, headers))
        return _Resp(self.status, None)


def _mt_station(mt_id, mts_id, lat, lon, prices, **extra):
    return {
        **_mt_entry(mt_id, lat, lon, "50667", prices, mts_id=mts_id),
        "name": "JET", "address": "Hauptstr. 1", "city": "Koeln", "open": True, **extra,
    }


def test_tankpuls_sends_the_api_key_as_header():
    import asyncio

    session = _Session(200, {"items": []})
    client = api.TankPulsClient(session, 48.18, 11.63, 10.0, " secret ")
    asyncio.run(client._search("diesel"))
    url, params, headers = session.calls[0]
    assert headers["Authorization"] == "Bearer secret" and headers["X-API-Key"] == "secret"
    assert "secret" not in url and "secret" not in str(params)
    plain = _Session(200, {"items": []})
    asyncio.run(api.TankPulsClient(plain, 48.18, 11.63, 10.0)._search("diesel"))
    assert "Authorization" not in plain.calls[0][2] and "X-API-Key" not in plain.calls[0][2]


def test_tankpuls_falls_back_to_mehrtanken_when_it_answers_403():
    import asyncio

    session = _ForbiddenSession([
        _mt_station("m1", "uuid-1", 50.951, 6.961, [_mtsk(1, "1.749"), _mtsk(2, "1.809"), _mtsk(4, "1.699")]),
        _mt_station("m2", "uuid-2", 50.96, 6.97, [_mtsk(4, "1.659")], open=False),
    ])
    client = api.TankPulsClient(session, 50.95, 6.96, 5.0)
    data = asyncio.run(client.async_fetch(["e5", "e10", "diesel"], []))
    assert client.fallback
    first, second = data.stations["uuid-1"], data.stations["uuid-2"]
    assert first.prices == {"e10": 1.749, "e5": 1.809, "diesel": 1.699}
    assert first.price_since["e10"] and first.in_area and first.is_open
    assert second.prices == {"diesel": 1.659} and not second.is_open
    assert 0 < first.distance_km < second.distance_km < 5
    assert "Mehr-Tanken" in client.attribution and "TankPuls" in client.attribution
    # Mehr-Tanken is asked fresh each time, never from the cache.
    asyncio.run(client.async_fetch(["diesel"], []))
    assert len(session.calls) == 4


def test_mehrtanken_fallback_keeps_only_mtsk_prices_inside_the_radius():
    import asyncio

    session = _ForbiddenSession([
        _mt_station("m1", "uuid-1", 50.951, 6.961, [_mtsk(4, "1.699")]),
        _mt_station("m2", None, 50.951, 6.962, [_mtsk(4, "1.599")]),  # no MTS-K id
        _mt_station("m3", "uuid-3", 50.952, 6.962, [_mtsk(4, "1.599")], mts=False),
        _mt_station("m4", "uuid-4", 50.953, 6.963, [{**_mtsk(4, "1.599"), "source": "user"}]),
        _mt_station("m5", "uuid-5", 50.954, 6.964, [_mtsk(4, "-.---")]),
        _mt_station("m6", "uuid-6", 51.5, 7.5, [_mtsk(4, "1.599")]),  # far away
        _mt_station("m7", "uuid-7", 50.955, 6.965, [_mt_price(4, "1.599", "2020-01-01T10:00:00+01:00") | {"source": "mts"}]),
    ])
    client = api.TankPulsClient(session, 50.95, 6.96, 5.0)
    data = asyncio.run(client.async_fetch(["diesel"], []))
    # An old MTS-K price still counts: it is the price the station last reported.
    assert sorted(data.stations) == ["uuid-1", "uuid-7"]


def test_tankpuls_is_retried_after_the_pause():
    import asyncio

    session = _ForbiddenSession([_mt_station("m1", "uuid-1", 50.951, 6.961, [_mtsk(4, "1.699")])])
    client = api.TankPulsClient(session, 50.95, 6.96, 5.0)
    asyncio.run(client.async_fetch(["diesel"], []))
    assert len(session.gets) == 1 and client.fallback
    asyncio.run(client.async_fetch(["diesel"], []))
    assert len(session.gets) == 1  # within the pause TankPuls is not asked again
    client._down_until = 0.0
    asyncio.run(client.async_fetch(["diesel"], []))
    assert len(session.gets) == 2 and client.fallback
    working = _Session(200, {"items": [{"id": "tp-1", "name": "A", "lat": 50.95, "lng": 6.96, "priceCents": 1699}]})
    client._session = working
    client._down_until = 0.0
    data = asyncio.run(client.async_fetch(["diesel"], []))
    assert not client.fallback and list(data.stations) == ["tp-1"]


def test_tankpuls_fallback_also_covers_outages_and_rate_limits():
    import asyncio

    for status in (429, 401):
        session = _ForbiddenSession([_mt_station("m1", "uuid-1", 50.951, 6.961, [_mtsk(4, "1.699")])], status)
        client = api.TankPulsClient(session, 50.95, 6.96, 5.0)
        assert list(asyncio.run(client.async_fetch(["diesel"], [])).stations) == ["uuid-1"]
    assert not issubclass(api.TankNotFoundError, api._TANKPULS_DOWN)


def test_tankpuls_nearby_and_validation_use_the_fallback():
    import asyncio

    session = _ForbiddenSession([_mt_station("m1", "uuid-1", 50.951, 6.961, [_mtsk(1, "1.749")])])
    client = api.TankPulsClient(session, 10.0, 10.0, 5.0)
    nearby = asyncio.run(client.async_fetch_nearby(["e10"], 50.95, 6.96, 5.0, None))
    assert nearby["uuid-1"].prices == {"e10": 1.749}
    asyncio.run(api.TankPulsClient(session, 50.95, 6.96, 5.0).async_validate())


def test_tankpuls_key_check_does_not_use_the_fallback():
    import asyncio

    session = _ForbiddenSession([_mt_station("m1", "uuid-1", 50.951, 6.961, [_mtsk(1, "1.749")])])
    client = api.TankPulsClient(session, 50.95, 6.96, 5.0, "wrong")
    with pytest.raises(api.TankAuthError):
        asyncio.run(client.async_check_key())
    assert session.calls == []


def test_tankpuls_fallback_fails_when_mehrtanken_fails_too():
    import asyncio

    class _Down(_ForbiddenSession):
        def post(self, *args, **kwargs):
            raise api.aiohttp.ClientError("down")

    client = api.TankPulsClient(_Down([]), 50.95, 6.96, 5.0)
    with pytest.raises(api.TankConnectionError):
        asyncio.run(client.async_fetch(["diesel"], []))


_TK_KEY = "00000000-0000-0000-0000-000000000002"


def _tk_station(sid, lat, lon, e5=None, e10=None, diesel=None, **extra):
    stamp = {"amount": -0.03, "timestamp": "2026-12-14T13:35:29+01"}
    fuels = [
        {"category": category, "name": name, "price": price, "lastChange": stamp}
        for category, name, price in (
            ("gasoline", "Super E5", e5),
            ("gasoline", "Super E10", e10),
            ("diesel", "Diesel", diesel),
        )
        if price is not None
    ]
    return {
        "country": "de", "id": sid, "name": "Aral &amp; Co", "brand": "ARAL", "street": "Hauptstr. 1",
        "postalCode": "70190", "place": "Stuttgart", "coords": {"lat": lat, "lng": lon},
        "isOpen": True, "openingTimes": [], "dist": 1.25, "fuels": fuels, **extra,
    }


class _TkSession(_PostSession):
    """Answers the Tankerkoenig GET requests by path; TankPuls is blocked, Mehr-Tanken works."""

    def __init__(self, listing=(), stations=(), tankerkoenig=200, tankpuls=403, only_by_id=()):
        super().__init__(list(listing))
        self.stations, self.codes = list(stations), {"tk": tankerkoenig, "tp": tankpuls}
        self.only_by_id = list(only_by_id)
        self.gets = []

    def get(self, url, params=None, headers=None, timeout=None):
        self.gets.append((url, dict(params or {})))
        if "tankerkoenig" in url:
            status = self.codes["tk"]
            body = {"stations": self.stations, "apiVersion": "4.0.7"} if status == 200 else None
            if status == 200 and url.endswith("/stations/ids"):
                wanted = params["ids"].split(",")
                body = {"stations": [s for s in self.stations + self.only_by_id if s["id"] in wanted]}
            return _Resp(status, body)
        return _Resp(self.codes["tp"], None)


def test_normalize_ts_accepts_t_separator_and_short_offset():
    assert api.normalize_ts("2026-12-14T13:35:29+01") == "2026-12-14T13:35:29+01:00"
    assert api.normalize_ts("2026-12-14 13:35:29+00") == "2026-12-14T13:35:29+00:00"
    assert api.normalize_ts("2026-12-14T13:35:29+01:00") == "2026-12-14T13:35:29+01:00"


def test_parse_tankerkoenig_keeps_the_data_as_delivered():
    hours = [{"days": ["mon", "hol"], "times": [{"open": "05:00", "close": "00:00"}]}]
    items = [
        _tk_station("a", 48.78, 9.19, e5=1.829, e10=1.769, diesel=2.049, openingTimes=hours),
        _tk_station("b", 48.79, 9.2, e10=1.7, isOpen=False),
        _tk_station("c", 48.8, 9.2),  # no prices at all
        {**_tk_station("d", 48.8, 9.2, e10=1.7), "fuels": [{"category": "cng", "name": "Erdgas", "price": 1.1}]},
        {**_tk_station("e", 48.8, 9.2, e10=1.7), "fuels": [{"name": "Super E10", "price": 0}]},
    ]
    found = api._parse_tankerkoenig(items, ["e5", "e10", "diesel"])
    assert sorted(found) == ["a", "b"]
    a = found["a"]
    assert a.prices == {"e5": 1.829, "e10": 1.769, "diesel": 2.049}
    assert a.price_since["e10"] == "2026-12-14T13:35:29+01:00"
    assert a.name == "Aral & Co" and a.brand == "ARAL" and a.postcode == "70190" and a.city == "Stuttgart"
    assert (a.lat, a.lon, a.distance_km, a.in_area) == (48.78, 9.19, 1.25, True)
    assert a.opening_hours == [{"days": ["mon", "hol"], "open": "05:00", "close": "00:00"}]
    assert a.is_open and not found["b"].is_open
    # Only the wanted fuels are taken.
    assert api._parse_tankerkoenig(items[:1], ["diesel"])["a"].prices == {"diesel": 2.049}
    assert not api._parse_tankerkoenig(items[:1], ["diesel"], in_area=False)["a"].in_area


def test_tankerkoenig_search_sends_the_key_as_parameter_and_caps_the_radius():
    import asyncio

    session = _TkSession(stations=[_tk_station("a", 48.78, 9.19, e10=1.769)])
    client = api.TankerkoenigClient(session, 48.8, 9.2, 40.0, f" {_TK_KEY} ")
    data = asyncio.run(client.async_fetch(["e10"], []))
    url, params = session.gets[0]
    assert url == f"{api.TANKERKOENIG_URL}/stations/search"
    assert params == {"lat": "48.8", "lng": "9.2", "rad": "25.0", "apikey": _TK_KEY}
    assert list(data.stations) == ["a"] and not client.fallback
    assert client.attribution == "Preise: MTS-K über Tankerkönig (CC BY 4.0)"
    assert client.provider == "tankerkoenig" and client.provider_name == "Tankerkönig"


def test_tankerkoenig_rejects_a_malformed_key_without_asking():
    import asyncio

    for key in ("", "abc", "0000-0000"):
        session = _TkSession()
        with pytest.raises(api.TankAuthError):
            asyncio.run(api.TankerkoenigClient(session, 48.8, 9.2, 5.0, key).async_validate())
        assert session.gets == []


def test_tankerkoenig_maps_status_codes_to_errors():
    import asyncio

    for status, error in ((401, api.TankAuthError), (503, api.TankRateLimitError), (429, api.TankRateLimitError)):
        client = api.TankerkoenigClient(_TkSession(tankerkoenig=status), 48.8, 9.2, 5.0, _TK_KEY)
        with pytest.raises(error):
            asyncio.run(client.async_validate())


def test_tankerkoenig_error_messages_do_not_contain_the_key():
    import asyncio

    class _Boom:
        def get(self, url, params=None, headers=None, timeout=None):
            raise api.aiohttp.ClientError(f"400, url='{url}?apikey={params['apikey']}&lat=1'")

    client = api.TankerkoenigClient(_Boom(), 48.8, 9.2, 5.0, _TK_KEY)
    with pytest.raises(api.TankConnectionError) as caught:
        asyncio.run(client.async_validate())
    assert _TK_KEY not in str(caught.value) and "apikey=***" in str(caught.value)


def test_tankerkoenig_primary_falls_back_to_mehrtanken_when_rate_limited():
    import asyncio

    session = _TkSession(
        listing=[_mt_station("m1", "uuid-1", 48.801, 9.201, [_mtsk(4, "1.699")])], tankerkoenig=503
    )
    client = api.TankerkoenigClient(session, 48.8, 9.2, 5.0, _TK_KEY)
    data = asyncio.run(client.async_fetch(["diesel"], []))
    assert client.fallback and data.stations["uuid-1"].prices == {"diesel": 1.699}
    assert "Mehr-Tanken" in client.attribution and "Tankerkönig" in client.attribution
    asyncio.run(client.async_fetch(["diesel"], []))
    assert len(session.gets) == 1  # paused, Tankerkoenig is not asked again at once
    session.codes["tk"], session.stations = 200, [_tk_station("a", 48.8, 9.2, diesel=1.8)]
    client._down_until = 0.0
    data = asyncio.run(client.async_fetch(["diesel"], []))
    assert not client.fallback and list(data.stations) == ["a"]


def test_tankerkoenig_primary_does_not_hide_a_rejected_key():
    import asyncio

    client = api.TankerkoenigClient(_TkSession(tankerkoenig=401), 48.8, 9.2, 5.0, _TK_KEY)
    with pytest.raises(api.TankAuthError):
        asyncio.run(client.async_fetch(["diesel"], []))
    assert not client.fallback


def test_tankerkoenig_fetches_tracked_stations_outside_the_radius_by_id():
    import asyncio

    near = _tk_station("near", 48.8, 9.2, e10=1.7)
    far = [_tk_station(f"far-{i}", 49.0, 9.5, e10=1.8, diesel=1.9) for i in range(12)]
    session = _TkSession(stations=[near])
    client = api.TankerkoenigClient(session, 48.8, 9.2, 5.0, _TK_KEY)
    session.stations = [near, *far]
    found = asyncio.run(client.async_stations([s["id"] for s in far], 48.8, 9.2))
    id_calls = [params for url, params in session.gets if url.endswith("/stations/ids")]
    assert [len(p["ids"].split(",")) for p in id_calls] == [10, 2]
    assert len(found) == 12 and not any(s.in_area for s in found.values())
    assert found["far-0"].prices == {"e10": 1.8, "diesel": 1.9}


def test_tankerkoenig_extras_and_nearby_use_mehrtanken_for_the_other_fuels():
    import asyncio

    session = _TkSession(
        listing=[_mt_entry("m1", 48.78, 9.19, None, [_fresh(35, "2.009")], mts_id="a")],
        stations=[_tk_station("a", 48.78, 9.19, diesel=1.8)],
    )
    client = api.TankerkoenigClient(session, 48.8, 9.2, 5.0, _TK_KEY)
    nearby = asyncio.run(client.async_fetch_nearby(["hvo"], 48.78, 9.19, 3.0, None))
    assert nearby["a"].prices == {"hvo": 2.009}  # diesel was only searched to find the station
    assert [params["rad"] for url, params in session.gets] == ["3.0"]


def test_tankpuls_chain_prefers_tankerkoenig_over_mehrtanken():
    import asyncio

    session = _TkSession(
        listing=[_mt_station("m1", "mt-1", 48.801, 9.201, [_mtsk(4, "1.599")])],
        stations=[_tk_station("tk-1", 48.78, 9.19, diesel=1.8)],
    )
    client = api.TankPulsClient(session, 48.8, 9.2, 5.0, tankerkoenig_key=_TK_KEY)
    data = asyncio.run(client.async_fetch(["diesel"], []))
    assert client.standin == "Tankerkönig" and client.fallback
    assert list(data.stations) == ["tk-1"]
    # Mehr-Tanken is only asked for the 24 hour flags, never for prices.
    assert [call[1]["fuelType"] for call in session.calls] == ["4"]
    assert data.stations["tk-1"].prices == {"diesel": 1.8}
    assert client.attribution == "Preise: MTS-K über Tankerkönig (CC BY 4.0)"


def test_tankpuls_chain_fetches_tracked_stations_through_tankerkoenig():
    import asyncio

    far = _tk_station("far", 49.0, 9.5, diesel=1.9)
    session = _TkSession(stations=[_tk_station("tk-1", 48.78, 9.19, diesel=1.8)], only_by_id=[far])
    client = api.TankPulsClient(session, 48.8, 9.2, 5.0, tankerkoenig_key=_TK_KEY)
    data = asyncio.run(client.async_fetch(["diesel"], ["far"]))
    assert {"tk-1", "far"} <= set(data.stations)
    assert not data.stations["far"].in_area and data.stations["far"].prices == {"diesel": 1.9}


def test_tankpuls_chain_continues_with_mehrtanken_when_tankerkoenig_fails_too():
    import asyncio

    session = _TkSession(
        listing=[_mt_station("m1", "mt-1", 48.801, 9.201, [_mtsk(4, "1.599")])], tankerkoenig=503
    )
    client = api.TankPulsClient(session, 48.8, 9.2, 5.0, tankerkoenig_key=_TK_KEY)
    data = asyncio.run(client.async_fetch(["diesel"], []))
    assert client.standin == "Mehr-Tanken" and list(data.stations) == ["mt-1"]
    # A recovered TankPuls ends the stand-in.
    working = _Session(200, {"items": [{"id": "tp-1", "name": "A", "lat": 48.8, "lng": 9.2, "priceCents": 1699}]})
    client._session, client._down_until = working, 0.0
    data = asyncio.run(client.async_fetch(["diesel"], []))
    assert client.standin == "" and not client.fallback and list(data.stations) == ["tp-1"]


def test_tankpuls_without_a_tankerkoenig_key_never_asks_tankerkoenig():
    import asyncio

    session = _TkSession(listing=[_mt_station("m1", "mt-1", 48.801, 9.201, [_mtsk(4, "1.599")])])
    for key in (None, "", "   "):
        client = api.TankPulsClient(session, 48.8, 9.2, 5.0, tankerkoenig_key=key)
        assert client._tankerkoenig is None
        asyncio.run(client.async_fetch(["diesel"], []))
        assert client.standin == "Mehr-Tanken"
    assert all("tankerkoenig" not in url for url, _ in session.gets)


def test_tankerkoenig_marks_24_hour_stations_it_lists_without_hours():
    import asyncio

    hours = [{"days": ["mon"], "times": [{"open": "06:00", "close": "22:00"}]}]
    session = _TkSession(
        listing=[
            _mt_station("m1", "a", 48.781, 9.191, [_mtsk(4, "1.8")], open247=True),
            _mt_station("m2", "b", 48.782, 9.192, [_mtsk(4, "1.8")], open247=True),
            _mt_station("m3", "c", 48.783, 9.193, [_mtsk(4, "1.8")], open247=False),
            _mt_station("m4", "d", 48.784, 9.194, [_mtsk(4, "1.8")], open247=True),
        ],
        stations=[
            _tk_station("a", 48.781, 9.191, diesel=1.8),
            _tk_station("b", 48.782, 9.192, diesel=1.8, openingTimes=hours),  # has hours already
            _tk_station("c", 48.783, 9.193, diesel=1.8),
        ],
    )
    client = api.TankerkoenigClient(session, 48.78, 9.19, 5.0, _TK_KEY)
    data = asyncio.run(client.async_fetch(["diesel"], []))
    assert data.stations["a"].open_24h  # no hours in Tankerkoenig, 24 hours in Mehr-Tanken
    assert not data.stations["b"].open_24h and data.stations["b"].opening_hours == [
        {"days": ["mon"], "open": "06:00", "close": "22:00"}
    ]
    assert not data.stations["c"].open_24h  # Mehr-Tanken knows it is not a 24 hour station
    assert "d" not in data.stations  # Mehr-Tanken only supplies the flag, never stations
    assert [call[1]["fuelType"] for call in session.calls] == ["4"]


def test_open_24h_fill_is_skipped_without_gaps_and_survives_a_failure():
    import asyncio

    hours = [{"days": ["mon"], "times": [{"open": "06:00", "close": "22:00"}]}]
    session = _TkSession(stations=[_tk_station("a", 48.78, 9.19, diesel=1.8, openingTimes=hours)])
    client = api.TankerkoenigClient(session, 48.8, 9.2, 5.0, _TK_KEY)
    asyncio.run(client.async_fetch(["diesel"], []))
    assert session.calls == []  # every station has hours, nothing to ask

    class _Down(_TkSession):
        def post(self, *args, **kwargs):
            raise api.aiohttp.ClientError("down")

    down = _Down(stations=[_tk_station("a", 48.78, 9.19, diesel=1.8)])
    data = asyncio.run(api.TankerkoenigClient(down, 48.8, 9.2, 5.0, _TK_KEY).async_fetch(["diesel"], []))
    assert list(data.stations) == ["a"] and not data.stations["a"].open_24h


def test_no_24_hour_lookup_while_mehrtanken_delivers_the_prices_itself():
    import asyncio

    session = _TkSession(
        listing=[_mt_station("m1", "uuid-1", 48.801, 9.201, [_mtsk(4, "1.7")], open247=True)], tankerkoenig=503
    )
    client = api.TankerkoenigClient(session, 48.8, 9.2, 5.0, _TK_KEY)
    data = asyncio.run(client.async_fetch(["diesel"], []))
    assert client.fallback and data.stations["uuid-1"].open_24h
    assert len(session.calls) == 1  # only the price search, no extra flag lookup


def test_tankpuls_itself_never_triggers_the_24_hour_lookup():
    import asyncio

    class _Working(_PostSession):
        def get(self, url, params=None, headers=None, timeout=None):
            item = {"id": "tp-1", "name": "A", "lat": 48.8, "lng": 9.2, "priceCents": 1699}
            return _Resp(200, {"items": [item]})

    session = _Working([])
    client = api.TankPulsClient(session, 48.8, 9.2, 5.0, tankerkoenig_key=_TK_KEY)
    asyncio.run(client.async_fetch(["diesel"], []))
    assert session.calls == [] and client.standin == ""


def test_a_rejected_tankerkoenig_key_is_warned_about_once(caplog):
    import asyncio

    session = _TkSession(
        listing=[_mt_station("m1", "mt-1", 48.801, 9.201, [_mtsk(4, "1.599")])], tankerkoenig=401
    )
    client = api.TankPulsClient(session, 48.8, 9.2, 5.0, tankerkoenig_key=_TK_KEY)
    for _ in range(3):
        client._down_until = 0.0
        data = asyncio.run(client.async_fetch(["diesel"], []))
    assert client.standin == "Mehr-Tanken" and list(data.stations) == ["mt-1"]
    warned = [r for r in caplog.records if "rejected the API key" in r.getMessage()]
    assert len(warned) == 1 and _TK_KEY not in caplog.text
