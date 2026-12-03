"""API clients for TankPuls and InfraNode (Home Assistant independent)."""

from __future__ import annotations

import asyncio
import math
import re
from collections.abc import Collection
from dataclasses import dataclass, field, replace
from statistics import mean, median
from typing import Any

import aiohttp

FUELS = ("e5", "e10", "diesel")
FUEL_LABELS = {"e5": "Super E5", "e10": "Super E10", "diesel": "Diesel"}

TANKPULS_URL = "https://api.tankpuls.de"
INFRANODE_URL = "https://infranode.dev/api/v1"
OCM_URL = "https://api.openchargemap.io/v3/poi"
OCM_LIMIT = 40
REQUEST_TIMEOUT = aiohttp.ClientTimeout(total=20)
HEADERS = {"Accept": "application/json", "User-Agent": "HomeAssistant-TankeBilliger/0.1"}

_ATTRIBUTION = "Preise: MTS-K über Tankerkönig (CC BY 4.0)"

_PG_TS = re.compile(r"^(\d{4}-\d{2}-\d{2}) (\d{2}:\d{2}:\d{2}(?:\.\d+)?)([+-]\d{2})(?::?(\d{2}))?$")


def normalize_ts(value: str | None) -> str | None:
    """Convert PostgreSQL style timestamps (`2026-09-30 08:15:02.321+00`) to ISO 8601."""
    if not value:
        return None
    match = _PG_TS.match(value)
    if match:
        day, clock, hours, minutes = match.groups()
        return f"{day}T{clock}{hours}:{minutes or '00'}"
    return value


class TankeBilligerError(Exception):
    """Base error."""


class TankConnectionError(TankeBilligerError):
    """Server not reachable or returned an error status."""


class TankRateLimitError(TankeBilligerError):
    """HTTP 429."""


class TankNotFoundError(TankeBilligerError):
    """HTTP 404 (unknown city or station)."""


class TankDataError(TankeBilligerError):
    """Response has an unexpected shape or the source is disabled."""


class TankAuthError(TankeBilligerError):
    """HTTP 401 or 403 (invalid API key)."""


@dataclass(slots=True)
class Charger:
    """A public charging site from Open Charge Map; there are no prices."""

    id: str
    name: str
    operator: str | None
    street: str | None
    postcode: str | None
    city: str | None
    lat: float
    lon: float
    distance_km: float | None = None
    max_power_kw: float | None = None
    points: int | None = None
    usage: str | None = None
    cost: str | None = None
    connectors: list[dict[str, Any]] = field(default_factory=list)
    updated: str | None = None

    @property
    def address(self) -> str:
        town = " ".join(p for p in (self.postcode, self.city) if p)
        return ", ".join(p for p in (self.street, town) if p)


@dataclass(slots=True)
class Station:
    """Provider independent gas station."""

    id: str
    name: str
    brand: str | None
    street: str | None
    postcode: str | None
    city: str | None
    lat: float | None
    lon: float | None
    is_open: bool
    distance_km: float | None = None
    in_area: bool = True
    prices: dict[str, float] = field(default_factory=dict)
    price_since: dict[str, str | None] = field(default_factory=dict)
    open_24h: bool = False
    opening_hours: list[dict[str, Any]] = field(default_factory=list)

    @property
    def address(self) -> str:
        town = " ".join(p for p in (self.postcode, self.city) if p)
        return ", ".join(p for p in (self.street, town) if p)


@dataclass(slots=True)
class FuelSummary:
    """Aggregate over the open stations of the search area."""

    fuel: str
    cheapest: Station
    minimum: float
    average: float
    median: float
    count: int


def _cheapest_first(fuel: str):
    return lambda s: (
        s.prices[fuel],
        s.distance_km if s.distance_km is not None else math.inf,
    )


@dataclass(slots=True)
class TankData:
    stations: dict[str, Station]
    retrieved_at: str | None = None
    # Stations around the tracker; their distance_km is measured from the tracker.
    nearby: dict[str, Station] = field(default_factory=dict)
    # Charging sites around the tracker (optional, Open Charge Map).
    chargers: dict[str, Charger] = field(default_factory=dict)

    def find_station(self, station_id: str) -> Station | None:
        return self.stations.get(station_id) or self.nearby.get(station_id)

    @staticmethod
    def _summarize(stations: Collection[Station], fuel: str) -> FuelSummary | None:
        candidates = [
            s for s in stations if s.in_area and s.is_open and fuel in s.prices
        ]
        if not candidates:
            return None
        prices = [s.prices[fuel] for s in candidates]
        return FuelSummary(
            fuel=fuel,
            cheapest=min(candidates, key=_cheapest_first(fuel)),
            minimum=min(prices),
            average=round(mean(prices), 3),
            median=round(median(prices), 3),
            count=len(prices),
        )

    def summary(self, fuel: str) -> FuelSummary | None:
        return self._summarize(self.stations.values(), fuel)

    def nearby_summary(self, fuel: str) -> FuelSummary | None:
        return self._summarize(self.nearby.values(), fuel)

    def nearby_top(self, fuel: str, count: int) -> list[Station]:
        """The cheapest open stations around the tracker."""
        return sorted(
            (s for s in self.nearby.values() if s.is_open and fuel in s.prices),
            key=_cheapest_first(fuel),
        )[: max(count, 0)]

    def nearest_chargers(self, count: int) -> list[Charger]:
        """The charging sites closest to the tracker."""
        return sorted(
            self.chargers.values(),
            key=lambda c: (
                c.distance_km if c.distance_km is not None else math.inf,
                -(c.max_power_kw or 0),
            ),
        )[: max(count, 0)]

    @property
    def total_count(self) -> int:
        return sum(1 for s in self.stations.values() if s.in_area)

    @property
    def open_count(self) -> int:
        return sum(1 for s in self.stations.values() if s.in_area and s.is_open)

    def map_stations(
        self, fuel: str, limit: int, tracked: Collection[str] = ()
    ) -> list[Station]:
        """Stations to show as map markers: the cheapest open ones plus all tracked ones."""
        located = [
            s for s in self.stations.values() if s.lat is not None and s.lon is not None
        ]
        cheapest = sorted(
            (
                s
                for s in located
                if s.in_area and s.is_open and fuel in s.prices
            ),
            key=lambda s: (
                s.prices[fuel],
                s.distance_km if s.distance_km is not None else math.inf,
            ),
        )[: max(limit, 0)]
        chosen = {s.id: s for s in cheapest}
        for station in located:
            if station.id in tracked and fuel in station.prices:
                chosen.setdefault(station.id, station)
        for station in self.nearby_top(fuel, limit):
            if station.lat is not None and station.lon is not None:
                chosen.setdefault(station.id, station)
        return list(chosen.values())


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi = p2 - p1
    dlam = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dlam / 2) ** 2
    return 2 * 6371.0088 * math.asin(math.sqrt(a))


async def _get_json(
    session: aiohttp.ClientSession,
    url: str,
    params: dict[str, str] | None = None,
    headers: dict[str, str] | None = None,
) -> Any:
    try:
        async with session.get(
            url,
            params=params,
            headers={**HEADERS, **(headers or {})},
            timeout=REQUEST_TIMEOUT,
        ) as resp:
            if resp.status in (401, 403):
                raise TankAuthError(url)
            if resp.status == 404:
                raise TankNotFoundError(url)
            if resp.status == 429:
                raise TankRateLimitError(url)
            resp.raise_for_status()
            return await resp.json(content_type=None)
    except (aiohttp.ClientError, TimeoutError) as err:
        raise TankConnectionError(str(err)) from err
    except ValueError as err:
        raise TankDataError(f"Invalid JSON from {url}") from err


class TankPulsClient:
    """TankPuls: search by coordinates and radius, one request per fuel."""

    provider = "tankpuls"
    provider_name = "TankPuls"
    attribution = f"{_ATTRIBUTION} · TankPuls"

    def __init__(
        self,
        session: aiohttp.ClientSession,
        latitude: float,
        longitude: float,
        radius_km: float,
    ) -> None:
        self._session = session
        self._lat = latitude
        self._lon = longitude
        self._radius = radius_km

    async def async_validate(self) -> None:
        await self._search("e10", limit=1)

    async def _search(
        self,
        fuel: str,
        limit: int = 500,
        center: tuple[float, float, float] | None = None,
    ) -> list[dict[str, Any]]:
        lat, lon, radius = center or (self._lat, self._lon, self._radius)
        body = await _get_json(
            self._session,
            f"{TANKPULS_URL}/api/stations/search",
            {
                "lat": str(lat),
                "lng": str(lon),
                "rad": str(radius),
                "fuel": fuel,
                "limit": str(limit),
            },
        )
        return body.get("items", [])

    @staticmethod
    def _merge(
        fuels: list[str], results: list[list[dict[str, Any]]]
    ) -> dict[str, Station]:
        stations: dict[str, Station] = {}
        for fuel, items in zip(fuels, results, strict=True):
            for raw in items:
                station = stations.get(raw["id"])
                if station is None:
                    station = stations[raw["id"]] = _parse_tankpuls_station(raw)
                _add_tankpuls_price(station, fuel, raw)
        return stations

    async def async_fetch_nearby(
        self,
        fuels: Collection[str],
        lat: float,
        lon: float,
        radius_km: float,
        area: TankData,
    ) -> dict[str, Station]:
        fuels = list(fuels)
        results = await asyncio.gather(
            *(self._search(f, center=(lat, lon, radius_km)) for f in fuels)
        )
        return self._merge(fuels, results)

    async def async_fetch(
        self, fuels: Collection[str], tracked: Collection[str]
    ) -> TankData:
        fuels = list(fuels)
        results = await asyncio.gather(*(self._search(f) for f in fuels))
        stations = self._merge(fuels, results)

        # Tracked stations outside the search radius are fetched individually.
        missing = [sid for sid in tracked if sid not in stations]
        if missing:
            found = await asyncio.gather(
                *(self._fetch_station(sid) for sid in missing), return_exceptions=True
            )
            for sid, result in zip(missing, found, strict=True):
                if isinstance(result, Station):
                    stations[sid] = result
                elif isinstance(result, TankRateLimitError):
                    raise result

        return TankData(stations=stations)

    async def _fetch_station(self, station_id: str) -> Station:
        raw, prices = await asyncio.gather(
            _get_json(self._session, f"{TANKPULS_URL}/api/stations/{station_id}"),
            _get_json(
                self._session, f"{TANKPULS_URL}/api/prices/{station_id}/current"
            ),
        )
        station = _parse_tankpuls_station(raw)
        station.in_area = False
        for item in prices.get("items", []):
            fuel, cents = item.get("fuel"), item.get("priceCents")
            if fuel in FUELS and cents:
                station.prices[fuel] = cents / 1000
                station.price_since[fuel] = normalize_ts(item.get("validFrom"))
        if station.lat is not None and station.lon is not None:
            station.distance_km = round(
                haversine_km(self._lat, self._lon, station.lat, station.lon), 2
            )
        return station


def _parse_opening_hours(raw: Any) -> list[dict[str, Any]]:
    """Flatten TankPuls opening hours to `{days, open, close}` ranges."""
    ranges: list[dict[str, Any]] = []
    for entry in raw or []:
        days = [d for d in entry.get("days") or [] if isinstance(d, str)]
        for span in entry.get("times") or []:
            if span.get("open") and span.get("close"):
                ranges.append(
                    {"days": days, "open": span["open"], "close": span["close"]}
                )
    return ranges


def _parse_tankpuls_station(raw: dict[str, Any]) -> Station:
    distance_m = raw.get("distanceM")
    return Station(
        id=raw["id"],
        name=raw.get("name") or raw.get("brandName") or raw["id"],
        brand=raw.get("brandName"),
        street=raw.get("street"),
        postcode=raw.get("postcode"),
        city=raw.get("city"),
        lat=raw.get("lat"),
        lon=raw.get("lng"),
        is_open=raw.get("status") == "open",
        distance_km=round(distance_m / 1000, 2) if distance_m is not None else None,
        open_24h=bool(raw.get("isOpen24h")),
        opening_hours=_parse_opening_hours(raw.get("openingHours")),
    )


def _add_tankpuls_price(station: Station, fuel: str, raw: dict[str, Any]) -> None:
    cents = raw.get("priceCents")
    if cents:
        station.prices[fuel] = cents / 1000
        station.price_since[fuel] = normalize_ts(raw.get("priceTs"))


class InfraNodeClient:
    """InfraNode: city based, all fuels and stations in one request."""

    provider = "infranode"
    provider_name = "InfraNode"
    attribution = f"{_ATTRIBUTION} · InfraNode"

    def __init__(self, session: aiohttp.ClientSession, city_slug: str) -> None:
        self._session = session
        self._slug = city_slug

    async def async_validate(self) -> None:
        await self.async_fetch(FUELS, [])

    async def async_fetch(
        self, fuels: Collection[str], tracked: Collection[str]
    ) -> TankData:
        body = await _get_json(
            self._session, f"{INFRANODE_URL}/cities/{self._slug}/fuel-prices"
        )
        return parse_infranode(body)

    async def async_fetch_nearby(
        self,
        fuels: Collection[str],
        lat: float,
        lon: float,
        radius_km: float,
        area: TankData,
    ) -> dict[str, Station]:
        """InfraNode has no radius search, so filter the stations of the city."""
        found: dict[str, Station] = {}
        for station in area.stations.values():
            if station.lat is None or station.lon is None:
                continue
            distance = haversine_km(lat, lon, station.lat, station.lon)
            if distance <= radius_km:
                found[station.id] = replace(station, distance_km=round(distance, 2))
        return found


def parse_infranode(body: dict[str, Any]) -> TankData:
    meta = body.get("meta") or {}
    if meta.get("source_status") == "disabled":
        raise TankDataError("InfraNode source is disabled")

    data = body.get("data")
    if isinstance(data, list):
        data = data[0] if data else {}
    if not isinstance(data, dict):
        raise TankDataError("Unexpected InfraNode response")

    since = data.get("observed_at") or data.get("retrieved_at")
    stations: dict[str, Station] = {}
    for raw in (data.get("payload") or {}).get("stations") or []:
        street = " ".join(p for p in (raw.get("street"), raw.get("house_number")) if p)
        station = Station(
            id=raw["station_id"],
            name=raw.get("name") or raw.get("brand") or raw["station_id"],
            brand=raw.get("brand") or None,
            street=street or None,
            postcode=raw.get("post_code"),
            city=raw.get("place"),
            lat=raw.get("lat"),
            lon=raw.get("lon"),
            is_open=bool(raw.get("is_open")),
            distance_km=raw.get("distance_km", raw.get("dist_km")),
        )
        for fuel in FUELS:
            if raw.get(fuel) is not None:
                station.prices[fuel] = float(raw[fuel])
                station.price_since[fuel] = since
        stations[station.id] = station

    return TankData(stations=stations, retrieved_at=data.get("retrieved_at"))


async def async_get_infranode_cities(
    session: aiohttp.ClientSession,
) -> list[tuple[str, str]]:
    """Return (slug, name) pairs sorted by name."""
    body = await _get_json(session, f"{INFRANODE_URL}/cities")
    cities = [(c["slug"], c.get("name_de") or c["slug"]) for c in body.get("data", [])]
    return sorted(cities, key=lambda c: c[1])


def parse_ocm_poi(raw: dict[str, Any]) -> Charger | None:
    """Convert an Open Charge Map site; None for unusable or non-operational sites."""
    address = raw.get("AddressInfo") or {}
    lat, lon = address.get("Latitude"), address.get("Longitude")
    if raw.get("ID") is None or lat is None or lon is None:
        return None
    if (raw.get("StatusType") or {}).get("IsOperational") is False:
        return None

    connectors: list[dict[str, Any]] = []
    for conn in raw.get("Connections") or []:
        power = conn.get("PowerKW")
        connectors.append(
            {
                "type": (conn.get("ConnectionType") or {}).get("Title"),
                "power_kw": float(power) if power else None,
                "current": (conn.get("CurrentType") or {}).get("Title"),
                "quantity": conn.get("Quantity") or 1,
            }
        )
    powers = [c["power_kw"] for c in connectors if c["power_kw"]]
    operator = (raw.get("OperatorInfo") or {}).get("Title")
    return Charger(
        id=str(raw["ID"]),
        name=address.get("Title") or operator or f"OCM-{raw['ID']}",
        operator=operator,
        street=address.get("AddressLine1"),
        postcode=address.get("Postcode"),
        city=address.get("Town"),
        lat=float(lat),
        lon=float(lon),
        max_power_kw=max(powers) if powers else None,
        points=raw.get("NumberOfPoints") or None,
        usage=(raw.get("UsageType") or {}).get("Title"),
        cost=raw.get("UsageCost") or None,
        connectors=connectors,
        updated=raw.get("DateLastStatusUpdate"),
    )


class OpenChargeMapClient:
    """Open Charge Map: charging sites around a point; needs a free API key."""

    attribution = "Ladestationen: Open Charge Map (Daten je nach Datenanbieter, z. B. CC BY-SA 4.0)"

    def __init__(self, session: aiohttp.ClientSession, api_key: str) -> None:
        self._session = session
        self._key = api_key

    async def async_validate(self) -> None:
        await self.async_fetch(52.52, 13.405, 1.0, limit=1)

    async def async_fetch(
        self, lat: float, lon: float, radius_km: float, limit: int = OCM_LIMIT
    ) -> dict[str, Charger]:
        body = await _get_json(
            self._session,
            OCM_URL,
            {
                "output": "json",
                "latitude": str(lat),
                "longitude": str(lon),
                "distance": str(radius_km),
                "distanceunit": "km",
                "maxresults": str(limit),
                "client": "tankebilliger",
            },
            headers={"X-API-Key": self._key},
        )
        if not isinstance(body, list):
            raise TankDataError("Unexpected Open Charge Map response")
        chargers: dict[str, Charger] = {}
        for raw in body:
            charger = parse_ocm_poi(raw)
            if charger is not None:
                charger.distance_km = round(
                    haversine_km(lat, lon, charger.lat, charger.lon), 2
                )
                chargers[charger.id] = charger
        return chargers
