"""API clients for TankPuls and InfraNode (Home Assistant independent)."""

from __future__ import annotations

import asyncio
import html
import logging
import math
import re
import time
from collections.abc import Collection
from dataclasses import dataclass, field, replace
from datetime import UTC, datetime, timedelta
from statistics import mean, median
from typing import Any

import aiohttp

# Fuels the German sources (MTS-K) report.
DE_FUELS = ("e5", "e10", "diesel")
# All fuel keys; other countries add the ones their official feeds list.
FUELS = (
    "e5",
    "e10",
    "petrol95",
    "petrol98",
    "petrol100",
    "diesel",
    "diesel_premium",
    "hvo",
    "lpg",
    "e85",
)
FUEL_LABELS = {
    "e5": "Super E5",
    "e10": "Super E10",
    "petrol95": "Super 95",
    "petrol98": "Super 98",
    "petrol100": "Super 100",
    "diesel": "Diesel",
    "diesel_premium": "Premium diesel",
    "hvo": "HVO",
    "lpg": "LPG",
    "e85": "E85",
}

# MTS-K only knows E5, E10 and diesel; Mehr-Tanken adds these for Germany.
DE_EXTRA_FUELS = ("petrol98", "petrol100", "diesel_premium", "hvo", "lpg")
DE_ALL_FUELS = tuple(f for f in FUELS if f in DE_FUELS or f in DE_EXTRA_FUELS)

TANKPULS_URL = "https://api.tankpuls.de"
# TankPuls answers HTTP 400 for a larger `limit`.
TANKPULS_MAX_LIMIT = 100
# Seconds Mehr-Tanken stands in after TankPuls failed, before TankPuls is tried again.
TANKPULS_RETRY = 900
TANKERKOENIG_URL = "https://creativecommons.tankerkoenig.de/api/v4"
TANKERKOENIG_MAX_RADIUS = 25.0
TANKERKOENIG_IDS_PER_REQUEST = 10
# The free API allows about one request per minute and answers HTTP 503 above that.
TANKERKOENIG_RETRY = 120
_TANKERKOENIG_KEY = re.compile(r"^[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}$")
_TANKERKOENIG_FUELS = {"Super E5": "e5", "Super E10": "e10", "Diesel": "diesel"}
INFRANODE_URL = "https://infranode.dev/api/v1"
MEHRTANKEN_URL = "https://page-api.auto-motor-und-sport.de/mt"
# Mehr-Tanken fuel ids per fuel key: Super Plus, RON 100+ brands, premium diesel brands, HVO100, Autogas.
MEHRTANKEN_IDS: dict[str, tuple[int, ...]] = {
    "petrol98": (3, 19, 29),
    "petrol100": (6, 8, 32),
    "diesel_premium": (7, 9, 18, 28, 31),
    "hvo": (35,),
    "lpg": (12,),
}
# Mehr-Tanken fuel ids of the MTS-K fuels.
MEHRTANKEN_MTSK_IDS = {"e10": 1, "e5": 2, "diesel": 4}
MEHRTANKEN_TTL = 600
MEHRTANKEN_MAX_KM = 30.0
MEHRTANKEN_MATCH_KM = 0.15
MEHRTANKEN_RELAXED_KM = 0.45
# Community reported prices go stale; older ones are not shown.
MEHRTANKEN_MAX_AGE = timedelta(days=7)
OCM_URL = "https://api.openchargemap.io/v3/poi"
OCM_LIMIT = 40
NOBIL_URL = "https://nobil.no/api/server/search.php"
NOBIL_LIMIT = 40
# Rough box around the Nordic countries (lat min, lat max, lon min, lon max); NOBIL has nothing elsewhere.
NOBIL_BOX = (54.5, 71.5, 4.0, 32.0)
OVERPASS_URLS = (
    "https://overpass-api.de/api/interpreter",
    "https://overpass.private.coffee/api/interpreter",
)
OSM_LIMIT = 60
BNETZA_LIMIT = 60
BNETZA_MAX_CITY_KM = 50
BNETZA_CITIES_TTL = 86400
BNETZA_SITES_TTL = 21600
CHARGER_MERGE_KM = 0.1
CHARGER_KEEP_KM = 2.0
REQUEST_TIMEOUT = aiohttp.ClientTimeout(total=20)
HEADERS = {"Accept": "application/json", "User-Agent": "HomeAssistant-TankeBilliger/0.1"}

_LOGGER = logging.getLogger(__name__)

_ATTRIBUTION = "Preise: MTS-K über Tankerkönig (CC BY 4.0)"

_PG_TS = re.compile(r"^(\d{4}-\d{2}-\d{2})[ T](\d{2}:\d{2}:\d{2}(?:\.\d+)?)([+-]\d{2})(?::?(\d{2}))?$")


def _with_extras(text: str, extras: Any) -> str:
    return f"{text} · Zusatzsorten: Mehr-Tanken" if extras.used else text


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


# Failures after which Mehr-Tanken stands in for TankPuls.
_TANKPULS_DOWN = (TankAuthError, TankConnectionError, TankRateLimitError, TankDataError)


@dataclass(slots=True)
class Charger:
    """A public charging site from OpenStreetMap or Open Charge Map; there are no prices."""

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
    source: str = "ocm"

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

    def __post_init__(self) -> None:
        # Some sources deliver HTML entities, e.g. `OIL! tank &amp; go`.
        self.name = html.unescape(self.name)
        self.brand = html.unescape(self.brand) if self.brand else self.brand
        self.street = html.unescape(self.street) if self.street else self.street
        self.city = html.unescape(self.city) if self.city else self.city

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

    def nearby_nearest(self, fuel: str, count: int) -> list[Station]:
        """The open stations with a price that are closest to the tracker."""
        return sorted(
            (s for s in self.nearby.values() if s.is_open and fuel in s.prices),
            key=lambda s: (
                s.distance_km if s.distance_km is not None else math.inf,
                s.prices[fuel],
            ),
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


def _redact(text: str, params: dict[str, str] | None) -> str:
    """Hide an API key that travels in the query string."""
    key = (params or {}).get("apikey")
    return text.replace(key, "***") if key else text


async def _fetch(
    session: aiohttp.ClientSession,
    url: str,
    params: dict[str, str] | None,
    headers: dict[str, str] | None,
    timeout: aiohttp.ClientTimeout,
    as_text: bool,
    limited: tuple[int, ...] = (429,),
) -> Any:
    try:
        async with session.get(
            url,
            params=params,
            headers={**HEADERS, **(headers or {})},
            timeout=timeout,
        ) as resp:
            if resp.status in (401, 403):
                raise TankAuthError(url)
            if resp.status == 404:
                raise TankNotFoundError(url)
            if resp.status in limited:
                raise TankRateLimitError(url)
            resp.raise_for_status()
            if as_text:
                return await resp.text(encoding="utf-8", errors="replace")
            return await resp.json(content_type=None)
    except (aiohttp.ClientError, TimeoutError) as err:
        raise TankConnectionError(_redact(str(err), params)) from err
    except ValueError as err:
        raise TankDataError(f"Invalid response from {url}") from err


async def _get_json(
    session: aiohttp.ClientSession,
    url: str,
    params: dict[str, str] | None = None,
    headers: dict[str, str] | None = None,
    timeout: aiohttp.ClientTimeout = REQUEST_TIMEOUT,
    limited: tuple[int, ...] = (429,),
) -> Any:
    return await _fetch(session, url, params, headers, timeout, False, limited)


async def _get_text(
    session: aiohttp.ClientSession,
    url: str,
    params: dict[str, str] | None = None,
    headers: dict[str, str] | None = None,
    timeout: aiohttp.ClientTimeout = REQUEST_TIMEOUT,
) -> str:
    return await _fetch(session, url, params, headers, timeout, as_text=True)


class _ExtraFuels:
    """Adds the Mehr-Tanken extra fuels to the stations of a German MTS-K source."""

    _extras: MehrTankenClient

    def _lacks_open_24h(self) -> bool:
        """True when the source misses the 24 hour flag for some stations."""
        return False

    async def _add_extras(
        self,
        stations: dict[str, Station],
        fuels: Collection[str],
        search: list[str],
        area: tuple[float, float, float],
        min_interval: float | None = None,
    ) -> None:
        extra = await self._extras.async_enrich(
            stations.values(), fuels, min_interval, area
        )
        for station in extra:
            stations.setdefault(station.id, station)
        for fuel in search:
            if fuel not in fuels:
                # Only searched to find the stations that sell the extra fuels.
                for station in stations.values():
                    station.prices.pop(fuel, None)
                    station.price_since.pop(fuel, None)
        if self._lacks_open_24h():
            await self._extras.async_fill_open_24h(stations.values(), area)


class TankPulsClient(_ExtraFuels):
    """TankPuls: search by coordinates and radius, one request per fuel."""

    provider = "tankpuls"
    provider_name = "TankPuls"
    # Seconds the nearby search reuses known extra-fuel prices; 0 asks again every time.
    extras_interval = 0.0

    @property
    def attribution(self) -> str:
        if self.standin == "Tankerkönig":
            return _with_extras(_ATTRIBUTION, self._extras)
        if self.fallback:
            return "Preise: MTS-K über Mehr-Tanken (TankPuls nicht erreichbar)"
        return _with_extras(f"{_ATTRIBUTION} · TankPuls", self._extras)

    @property
    def fallback(self) -> bool:
        """True while another source delivers the prices because TankPuls fails."""
        return bool(self.standin)

    def _lacks_open_24h(self) -> bool:
        return self.standin == "Tankerkönig"

    def __init__(
        self,
        session: aiohttp.ClientSession,
        latitude: float,
        longitude: float,
        radius_km: float,
        api_key: str | None = None,
        tankerkoenig_key: str | None = None,
    ) -> None:
        self._session = session
        self._lat = latitude
        self._lon = longitude
        self._radius = radius_km
        self._api_key = (api_key or "").strip() or None
        self._extras = MehrTankenClient(session)
        # With a Tankerkönig key, that source stands in before Mehr-Tanken does.
        self._tankerkoenig = (
            TankerkoenigClient(session, latitude, longitude, radius_km, tankerkoenig_key)
            if (tankerkoenig_key or "").strip()
            else None
        )
        # Name of the source that stands in while TankPuls fails, else empty.
        self.standin = ""
        self._key_warned = False
        self._down_until = 0.0

    async def async_validate(self) -> None:
        try:
            await self._search("e10", limit=1)
        except _TANKPULS_DOWN:
            await self._extras.async_search_stations(
                ["e10"], self._lat, self._lon, self._radius
            )

    async def async_check_key(self) -> None:
        """Ask TankPuls itself, without the fallback, so a rejected API key shows."""
        await self._search("e10", limit=1)

    def _auth_headers(self) -> dict[str, str] | None:
        if self._api_key is None:
            return None
        # TankPuls does not document the scheme yet, so both common ones are sent.
        return {"Authorization": f"Bearer {self._api_key}", "X-API-Key": self._api_key}

    async def _search_stations(
        self, search: list[str], center: tuple[float, float, float]
    ) -> dict[str, Station]:
        """Stations of all searched fuels; another source stands in while TankPuls fails."""
        if time.monotonic() >= self._down_until:
            try:
                results = await asyncio.gather(
                    *(self._search(f, center=center) for f in search)
                )
            except _TANKPULS_DOWN as err:
                self._down_until = time.monotonic() + TANKPULS_RETRY
                if not self.fallback:
                    _LOGGER.warning("TankPuls is not available (%s)", err)
            else:
                if self.fallback:
                    _LOGGER.info("TankPuls is available again")
                self.standin = ""
                return self._merge(search, results)
        return await self._stand_in(search, center)

    async def _stand_in(
        self, search: list[str], center: tuple[float, float, float]
    ) -> dict[str, Station]:
        if self._tankerkoenig is not None:
            try:
                stations = await self._tankerkoenig.async_search(search, *center)
            except TankeBilligerError as err:
                if isinstance(err, TankAuthError) and not self._key_warned:
                    self._key_warned = True
                    _LOGGER.warning("Tankerkönig rejected the API key, check it in the options")
                else:
                    _LOGGER.debug("Tankerkönig cannot stand in for TankPuls: %s", err)
            else:
                self._use_standin("Tankerkönig")
                return stations
        stations = await self._extras.async_search_stations(search, *center)
        self._use_standin("Mehr-Tanken")
        return stations

    def _use_standin(self, name: str) -> None:
        if self.standin != name:
            _LOGGER.warning("Prices come from %s while TankPuls is not available", name)
        self.standin = name

    async def _search(
        self,
        fuel: str,
        limit: int = TANKPULS_MAX_LIMIT,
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
            self._auth_headers(),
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
        search = _mtsk_fuels(fuels)
        stations = await self._search_stations(search, (lat, lon, radius_km))
        await self._add_extras(
            stations, fuels, search, (lat, lon, radius_km), self.extras_interval
        )
        return stations

    async def async_fetch(
        self, fuels: Collection[str], tracked: Collection[str]
    ) -> TankData:
        search = _mtsk_fuels(fuels)
        stations = await self._search_stations(
            search, (self._lat, self._lon, self._radius)
        )

        # Tracked stations outside the search radius are fetched individually. While
        # Mehr-Tanken stands in they are lost, it cannot look up an MTS-K id.
        missing = [sid for sid in tracked if sid not in stations]
        if missing and self.standin == "Tankerkönig":
            try:
                stations.update(
                    await self._tankerkoenig.async_stations(missing, self._lat, self._lon)
                )
            except TankeBilligerError as err:
                _LOGGER.debug("Tracked stations not fetched from Tankerkönig: %s", err)
        elif missing and not self.fallback:
            found = await asyncio.gather(
                *(self._fetch_station(sid) for sid in missing), return_exceptions=True
            )
            for sid, result in zip(missing, found, strict=True):
                if isinstance(result, Station):
                    stations[sid] = result
                elif isinstance(result, TankRateLimitError):
                    raise result

        await self._add_extras(
            stations, fuels, search, (self._lat, self._lon, self._radius)
        )
        return TankData(stations=stations)

    async def _fetch_station(self, station_id: str) -> Station:
        headers = self._auth_headers()
        raw, prices = await asyncio.gather(
            _get_json(
                self._session, f"{TANKPULS_URL}/api/stations/{station_id}", None, headers
            ),
            _get_json(
                self._session,
                f"{TANKPULS_URL}/api/prices/{station_id}/current",
                None,
                headers,
            ),
        )
        station = _parse_tankpuls_station(raw)
        station.in_area = False
        for item in prices.get("items", []):
            fuel, cents = item.get("fuel"), item.get("priceCents")
            if fuel in DE_FUELS and cents:
                station.prices[fuel] = cents / 1000
                station.price_since[fuel] = normalize_ts(item.get("validFrom"))
        if station.lat is not None and station.lon is not None:
            station.distance_km = round(
                haversine_km(self._lat, self._lon, station.lat, station.lon), 2
            )
        return station


def _mtsk_fuels(fuels: Collection[str]) -> list[str]:
    """The MTS-K fuels to search; E10 when only extra fuels are wanted, to find the stations."""
    return [f for f in DE_FUELS if f in fuels] or ["e10"]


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
        # Only an explicit "closed" counts; stations without hours or prices are not closed.
        is_open=raw.get("status") != "closed",
        distance_km=round(distance_m / 1000, 2) if distance_m is not None else None,
        open_24h=bool(raw.get("isOpen24h")),
        opening_hours=_parse_opening_hours(raw.get("openingHours")),
    )


def _add_tankpuls_price(station: Station, fuel: str, raw: dict[str, Any]) -> None:
    cents = raw.get("priceCents")
    if cents:
        station.prices[fuel] = cents / 1000
        station.price_since[fuel] = normalize_ts(raw.get("priceTs"))


def _parse_tankerkoenig(
    items: list[dict[str, Any]], fuels: Collection[str], in_area: bool = True
) -> dict[str, Station]:
    """Stations with a price for one of the fuels; the data is passed on as delivered."""
    stations: dict[str, Station] = {}
    for raw in items:
        prices: dict[str, float] = {}
        since: dict[str, str | None] = {}
        for item in raw.get("fuels") or []:
            fuel = _TANKERKOENIG_FUELS.get(item.get("name"))
            price = item.get("price")
            if fuel in fuels and isinstance(price, int | float) and price > 0:
                prices[fuel] = float(price)
                since[fuel] = normalize_ts((item.get("lastChange") or {}).get("timestamp"))
        if not prices or not raw.get("id"):
            continue
        coords = raw.get("coords") or {}
        dist = raw.get("dist")
        stations[raw["id"]] = Station(
            id=raw["id"],
            name=raw.get("name") or raw.get("brand") or raw["id"],
            brand=raw.get("brand"),
            street=raw.get("street"),
            postcode=raw.get("postalCode"),
            city=raw.get("place"),
            lat=coords.get("lat"),
            lon=coords.get("lng"),
            is_open=bool(raw.get("isOpen", True)),
            distance_km=round(dist, 2) if isinstance(dist, int | float) else None,
            in_area=in_area,
            prices=prices,
            price_since=since,
            opening_hours=_parse_opening_hours(raw.get("openingTimes")),
        )
    return stations


class TankerkoenigClient(_ExtraFuels):
    """Tankerkönig: MTS-K prices through the free API with a personal key.

    One request returns all fuels of the stations around a point. While it fails
    (rate limit, outage), Mehr-Tanken stands in; a rejected key is not hidden.
    """

    provider = "tankerkoenig"
    provider_name = "Tankerkönig"
    extras_interval = 0.0

    @property
    def attribution(self) -> str:
        if self.fallback:
            return "Preise: MTS-K über Mehr-Tanken (Tankerkönig nicht erreichbar)"
        return _with_extras(_ATTRIBUTION, self._extras)

    def __init__(
        self,
        session: aiohttp.ClientSession,
        latitude: float,
        longitude: float,
        radius_km: float,
        api_key: str | None,
    ) -> None:
        self._session = session
        self._lat = latitude
        self._lon = longitude
        self._radius = radius_km
        self._api_key = (api_key or "").strip()
        self._extras = MehrTankenClient(session)
        self.fallback = False
        self._down_until = 0.0

    async def async_validate(self) -> None:
        await self.async_search(DE_FUELS, self._lat, self._lon, 1.0)

    def _lacks_open_24h(self) -> bool:
        # Mehr-Tanken stations already carry the flag while it stands in.
        return not self.fallback

    async def _get(self, path: str, params: dict[str, str]) -> list[dict[str, Any]]:
        if not _TANKERKOENIG_KEY.match(self._api_key):
            raise TankAuthError("Invalid Tankerkönig API key")
        body = await _get_json(
            self._session,
            f"{TANKERKOENIG_URL}{path}",
            {**params, "apikey": self._api_key},
            None,
            REQUEST_TIMEOUT,
            (429, 503),
        )
        stations = body.get("stations") if isinstance(body, dict) else None
        if not isinstance(stations, list):
            raise TankDataError("Unexpected Tankerkönig response")
        return stations

    async def async_search(
        self, fuels: Collection[str], lat: float, lon: float, radius_km: float
    ) -> dict[str, Station]:
        """Stations with a price around a point, nearest data first as delivered."""
        radius = min(max(radius_km, 0.0), TANKERKOENIG_MAX_RADIUS)
        items = await self._get(
            "/stations/search", {"lat": str(lat), "lng": str(lon), "rad": str(radius)}
        )
        return _parse_tankerkoenig(items, fuels)

    async def async_stations(
        self, ids: list[str], lat: float, lon: float
    ) -> dict[str, Station]:
        """Stations by MTS-K id, for tracked stations outside the search radius."""
        found: dict[str, Station] = {}
        for start in range(0, len(ids), TANKERKOENIG_IDS_PER_REQUEST):
            chunk = ids[start : start + TANKERKOENIG_IDS_PER_REQUEST]
            items = await self._get(
                "/stations/ids",
                {"ids": ",".join(chunk), "lat": str(lat), "lng": str(lon)},
            )
            found.update(_parse_tankerkoenig(items, DE_FUELS, in_area=False))
        return found

    async def _search_stations(
        self, search: list[str], center: tuple[float, float, float]
    ) -> dict[str, Station]:
        if time.monotonic() >= self._down_until:
            try:
                stations = await self.async_search(search, *center)
            except (TankConnectionError, TankRateLimitError, TankDataError) as err:
                self._down_until = time.monotonic() + TANKERKOENIG_RETRY
                if not self.fallback:
                    _LOGGER.warning(
                        "Tankerkönig is not available (%s), using Mehr-Tanken for the prices",
                        err,
                    )
                self.fallback = True
            else:
                if self.fallback:
                    _LOGGER.info("Tankerkönig is available again")
                self.fallback = False
                return stations
        return await self._extras.async_search_stations(search, *center)

    async def async_fetch(
        self, fuels: Collection[str], tracked: Collection[str]
    ) -> TankData:
        search = _mtsk_fuels(fuels)
        center = (self._lat, self._lon, self._radius)
        stations = await self._search_stations(search, center)
        missing = [sid for sid in tracked if sid not in stations]
        if missing and not self.fallback:
            try:
                stations.update(await self.async_stations(missing, self._lat, self._lon))
            except (TankConnectionError, TankRateLimitError, TankDataError) as err:
                _LOGGER.debug("Tracked stations not fetched from Tankerkönig: %s", err)
        await self._add_extras(stations, fuels, search, center)
        return TankData(stations=stations)

    async def async_fetch_nearby(
        self,
        fuels: Collection[str],
        lat: float,
        lon: float,
        radius_km: float,
        area: TankData,
    ) -> dict[str, Station]:
        search = _mtsk_fuels(fuels)
        stations = await self._search_stations(search, (lat, lon, radius_km))
        await self._add_extras(
            stations, fuels, search, (lat, lon, radius_km), self.extras_interval
        )
        return stations


class InfraNodeClient:
    """InfraNode: city based, all fuels and stations in one request."""

    provider = "infranode"
    provider_name = "InfraNode"

    def __init__(self, session: aiohttp.ClientSession, city_slug: str) -> None:
        self._session = session
        self._slug = city_slug
        self._extras = MehrTankenClient(session)

    @property
    def attribution(self) -> str:
        return _with_extras(f"{_ATTRIBUTION} · InfraNode", self._extras)

    async def async_validate(self) -> None:
        await self.async_fetch(DE_FUELS, [])

    async def async_fetch(
        self, fuels: Collection[str], tracked: Collection[str]
    ) -> TankData:
        body = await _get_json(
            self._session, f"{INFRANODE_URL}/cities/{self._slug}/fuel-prices"
        )
        data = parse_infranode(body)
        await self._extras.async_enrich(data.stations.values(), fuels)
        return data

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
        for fuel in DE_FUELS:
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


def _mehrtanken_price(
    item: dict[str, Any],
    now: datetime,
    max_age: timedelta | None = MEHRTANKEN_MAX_AGE,
) -> tuple[float, str] | None:
    """Price and time of a Mehr-Tanken price; None for blanks (`-.---`) and stale ones."""
    try:
        price = float(item["price"])
        since = datetime.fromisoformat(item["date"])
    except (KeyError, TypeError, ValueError):
        return None
    if since.tzinfo is None:
        since = since.replace(tzinfo=UTC)
    if not 0.3 < price < 5 or (max_age is not None and now - since > max_age):
        return None
    return price, item["date"]


def match_mehrtanken(
    stations: Collection[Station], entries: Collection[dict[str, Any]]
) -> dict[str, dict[str, Any]]:
    """Pair stations with Mehr-Tanken entries.

    By MTS-K id, else the nearest entry within 150 m, or within 450 m with the same
    postcode (the two registers place some stations a few hundred metres apart).
    Entries outside the MTS-K are never paired with an MTS-K station.
    """
    entries = [e for e in entries if e.get("mts") is not False]
    by_mts = {e["mtsId"]: e for e in entries if e.get("mtsId")}
    pairs: dict[str, dict[str, Any]] = {}
    taken: set[str] = set()
    candidates: list[tuple[float, str, dict[str, Any]]] = []
    for station in stations:
        entry = by_mts.get(station.id)
        if entry is not None:
            pairs[station.id] = entry
            taken.add(entry["id"])
            continue
        if station.lat is None or station.lon is None:
            continue
        for entry in entries:
            if entry.get("lat") is None or entry.get("lon") is None:
                continue
            same_zip = bool(
                station.postcode and station.postcode == entry.get("zipCode")
            )
            if (
                station.postcode
                and entry.get("zipCode")
                and station.postcode != entry["zipCode"]
            ):
                continue
            km = haversine_km(station.lat, station.lon, entry["lat"], entry["lon"])
            if km <= MEHRTANKEN_MATCH_KM or (same_zip and km <= MEHRTANKEN_RELAXED_KM):
                candidates.append((km, station.id, entry))
    for _km, station_id, entry in sorted(candidates, key=lambda c: c[0]):
        if station_id not in pairs and entry["id"] not in taken:
            pairs[station_id] = entry
            taken.add(entry["id"])
    return pairs


def _mehrtanken_station(entry: dict[str, Any], distance_km: float) -> Station:
    return Station(
        id=entry.get("mtsId") or f"mt-{entry['id']}",
        name=entry.get("name") or "Tankstelle",
        brand=None,
        street=entry.get("address"),
        postcode=entry.get("zipCode"),
        city=entry.get("city"),
        lat=entry["lat"],
        lon=entry["lon"],
        is_open=bool(entry.get("open", True)),
        distance_km=distance_km,
        open_24h=bool(entry.get("open247")),
    )


def apply_mehrtanken_prices(
    station: Station,
    items: Collection[dict[str, Any]],
    fuels: Collection[str],
    now: datetime,
) -> None:
    """Set the cheapest current price of each wanted fuel from the Mehr-Tanken price list."""
    by_id: dict[int, tuple[float, str]] = {}
    for item in items:
        parsed = _mehrtanken_price(item, now)
        fuel_id = item.get("fuelId")
        if parsed is not None and isinstance(fuel_id, int):
            by_id[fuel_id] = min(parsed, by_id.get(fuel_id, parsed))
    for fuel in fuels:
        found = [by_id[i] for i in MEHRTANKEN_IDS[fuel] if i in by_id]
        if found:
            station.prices[fuel], station.price_since[fuel] = min(found)


class MehrTankenClient:
    """Mehr-Tanken: Super Plus, premium diesel, HVO100 and LPG for German stations.

    Unofficial web API without key, so it only adds to MTS-K data and never breaks it.
    """

    def __init__(self, session: aiohttp.ClientSession) -> None:
        self._session = session
        self._cache: dict[tuple[Any, ...], tuple[float, Any]] = {}
        self._limit = asyncio.Semaphore(4)
        # Extra prices per station id from the last lookup, reused between throttled lookups.
        self._known: dict[str, dict[str, tuple[float, str]]] = {}
        # Stations only Mehr-Tanken knows, from the last lookup, per nearby (True) or area search.
        self._only: dict[bool, list[Station]] = {}
        self._nearby_run = -math.inf
        # True once extra fuels were requested, so the source is credited.
        self.used = False

    async def _post(
        self, path: str, body: dict[str, Any], fresh: bool = False
    ) -> Any:
        key = (path, str(sorted(body.items())))
        hit = self._cache.get(key)
        now = time.monotonic()
        if not fresh and hit is not None and now - hit[0] < MEHRTANKEN_TTL:
            return hit[1]
        async with self._limit:
            try:
                async with self._session.post(
                    f"{MEHRTANKEN_URL}{path}",
                    json=body,
                    headers=HEADERS,
                    timeout=REQUEST_TIMEOUT,
                ) as resp:
                    if resp.status == 429:
                        raise TankRateLimitError(path)
                    resp.raise_for_status()
                    data = await resp.json(content_type=None)
            except (aiohttp.ClientError, TimeoutError) as err:
                raise TankConnectionError(str(err)) from err
            except ValueError as err:
                raise TankDataError(f"Invalid response from Mehr-Tanken {path}") from err
        self._cache = {
            k: v for k, v in self._cache.items() if now - v[0] < MEHRTANKEN_TTL
        }
        self._cache[key] = (now, data)
        return data

    async def _search(
        self,
        fuel_id: int,
        lat: float,
        lon: float,
        radius_km: float,
        fresh: bool = False,
    ) -> list[dict[str, Any]]:
        radius = round(radius_km, 1)
        body = await self._post(
            "/webfactor-pois-in-bounds/",
            {
                "center": {"lng": round(lon, 3), "lat": round(lat, 3)},
                "dist": radius,
                "fuelType": str(fuel_id),
                "range": radius,
                "searchText": "",
                "brand": "",
            },
            fresh,
        )
        if not isinstance(body, list):
            raise TankDataError("Unexpected Mehr-Tanken response")
        return body

    async def async_search_stations(
        self, fuels: Collection[str], lat: float, lon: float, radius_km: float
    ) -> dict[str, Station]:
        """Stations around a point with their MTS-K prices, for when TankPuls fails.

        Only MTS-K stations and MTS-K prices count, so the data equals what TankPuls
        lists; the stations keep their MTS-K id.
        """
        ids = {f: MEHRTANKEN_MTSK_IDS[f] for f in fuels if f in MEHRTANKEN_MTSK_IDS}
        radius = min(max(radius_km + 0.2, 2.0), MEHRTANKEN_MAX_KM)
        results = await asyncio.gather(
            *(self._search(i, lat, lon, radius, fresh=True) for i in ids.values())
        )
        now = datetime.now(UTC)
        stations: dict[str, Station] = {}
        for (fuel, fuel_id), entries in zip(ids.items(), results, strict=True):
            for entry in entries:
                mts_id = entry.get("mtsId")
                if (
                    entry.get("mts") is False
                    or not mts_id
                    or entry.get("lat") is None
                    or entry.get("lon") is None
                ):
                    continue
                price = next(
                    (
                        parsed
                        for item in entry.get("prices") or []
                        if item.get("fuelId") == fuel_id
                        and item.get("source") == "mts"
                        and (parsed := _mehrtanken_price(item, now, None))
                    ),
                    None,
                )
                if price is None:
                    continue
                km = haversine_km(lat, lon, entry["lat"], entry["lon"])
                if km > radius_km:
                    continue
                station = stations.get(mts_id)
                if station is None:
                    station = stations[mts_id] = _mehrtanken_station(entry, round(km, 2))
                station.prices[fuel], station.price_since[fuel] = price
        return stations

    async def async_fill_open_24h(
        self, stations: Collection[Station], area: tuple[float, float, float]
    ) -> None:
        """Mark the 24 hour stations that the main source lists without opening hours.

        One cached list request; a failure leaves the stations untouched.
        """
        gaps = [
            s
            for s in stations
            if s.in_area
            and not s.opening_hours
            and not s.open_24h
            and s.lat is not None
            and s.lon is not None
        ]
        if not gaps:
            return
        lat, lon, search_km = area
        radius = min(max(search_km + 0.2, 2.0), MEHRTANKEN_MAX_KM)
        try:
            entries = await self._search(MEHRTANKEN_MTSK_IDS["diesel"], lat, lon, radius)
        except TankeBilligerError as err:
            _LOGGER.debug("Mehr-Tanken 24 hour flags not read: %s", err)
            return
        by_id = {s.id: s for s in gaps}
        for station_id, entry in match_mehrtanken(gaps, entries).items():
            if entry.get("open247"):
                by_id[station_id].open_24h = True

    async def async_enrich(
        self,
        stations: Collection[Station],
        fuels: Collection[str],
        min_interval: float | None = None,
        area: tuple[float, float, float] | None = None,
    ) -> list[Station]:
        """Add the wanted extra fuels to the stations; failures leave them untouched.

        `min_interval` is for the nearby search: within that many seconds after the
        last such lookup, the prices already known are reused instead of asking again.
        `area` is the search circle (lat, lon, radius_km); with it the stations that
        Mehr-Tanken lists there but the MTS-K search did not find are returned.
        """
        wanted = [f for f in MEHRTANKEN_IDS if f in fuels]
        located = [s for s in stations if s.lat is not None and s.lon is not None]
        if not wanted or (not located and area is None):
            return []
        self.used = True
        nearby = min_interval is not None
        if min_interval is not None:
            now = time.monotonic()
            if now - self._nearby_run < min_interval:
                self._apply_known(located, wanted)
                return self._known_only(area, nearby)
            self._nearby_run = now
        results = await asyncio.gather(
            self._enrich_area([s for s in located if s.in_area], wanted, area),
            *(self._enrich_single(s, wanted) for s in located if not s.in_area),
            return_exceptions=True,
        )
        failed = False
        for result in results:
            if isinstance(result, Exception):
                failed = True
                _LOGGER.debug("Mehr-Tanken extra fuels not updated: %r", result)
        if failed:
            return self._known_only(area, nearby)
        self._remember(located, wanted)
        self._only[nearby] = results[0]
        return results[0]

    def _known_only(
        self, area: tuple[float, float, float] | None, nearby: bool
    ) -> list[Station]:
        """The stations only Mehr-Tanken knew at the last lookup, for the current circle."""
        if area is None:
            return []
        found: list[Station] = []
        for station in self._only.get(nearby, []):
            km = haversine_km(area[0], area[1], station.lat, station.lon)
            if km <= area[2]:
                found.append(replace(station, distance_km=round(km, 2)))
        return found

    def _remember(self, stations: list[Station], wanted: list[str]) -> None:
        if len(self._known) > 2000:
            self._known.clear()
        for station in stations:
            self._known[station.id] = {
                f: (station.prices[f], station.price_since.get(f) or "")
                for f in wanted
                if f in station.prices
            }

    def _apply_known(self, stations: list[Station], wanted: list[str]) -> None:
        now = datetime.now(UTC)
        for station in stations:
            for fuel, (price, since) in self._known.get(station.id, {}).items():
                if fuel in wanted and _mehrtanken_price(
                    {"price": price, "date": since}, now
                ):
                    station.prices[fuel] = price
                    station.price_since[fuel] = since

    async def _enrich_area(
        self,
        stations: list[Station],
        wanted: list[str],
        area: tuple[float, float, float] | None,
    ) -> list[Station]:
        if area is not None:
            lat, lon, search_km = area
            radius = min(max(search_km + 0.2, 2.0), MEHRTANKEN_MAX_KM)
        elif stations:
            lat = mean(s.lat for s in stations)
            lon = mean(s.lon for s in stations)
            radius = min(
                max(max(haversine_km(lat, lon, s.lat, s.lon) for s in stations) + 0.5, 2.0),
                MEHRTANKEN_MAX_KM,
            )
        else:
            return []
        ids = [i for fuel in wanted for i in MEHRTANKEN_IDS[fuel]]
        results = await asyncio.gather(
            *(self._search(i, lat, lon, radius) for i in ids)
        )
        entries: dict[str, dict[str, Any]] = {}
        prices: dict[str, list[dict[str, Any]]] = {}
        for items in results:
            for entry in items:
                if entry.get("id") is None:
                    continue
                entries.setdefault(entry["id"], entry)
                prices.setdefault(entry["id"], []).extend(entry.get("prices") or [])
        by_id = {s.id: s for s in stations}
        now = datetime.now(UTC)
        pairs = match_mehrtanken(stations, entries.values())
        for station_id, entry in pairs.items():
            apply_mehrtanken_prices(by_id[station_id], prices[entry["id"]], wanted, now)
        if area is None:
            return []
        # Stations without MTS-K prices (e.g. LPG only) are missing in the MTS-K search.
        matched = {e["id"] for e in pairs.values()}
        only: list[Station] = []
        for mt_id, entry in entries.items():
            if mt_id in matched or entry.get("lat") is None or entry.get("lon") is None:
                continue
            km = haversine_km(lat, lon, entry["lat"], entry["lon"])
            if km > search_km or (
                entry.get("mts") is not False
                and any(
                    s.lat is not None
                    and haversine_km(s.lat, s.lon, entry["lat"], entry["lon"])
                    <= MEHRTANKEN_RELAXED_KM
                    for s in stations
                )
            ):
                continue
            station = _mehrtanken_station(entry, round(km, 2))
            apply_mehrtanken_prices(station, prices[mt_id], wanted, now)
            if any(f in station.prices for f in wanted):
                only.append(station)
        return only

    async def _enrich_single(self, station: Station, wanted: list[str]) -> None:
        """A station outside the search area: find it, then read all its prices at once."""
        # The API returns nothing for radii below about 1.5 km.
        listed = await self._search(4, station.lat, station.lon, 2.0)
        entry = match_mehrtanken([station], listed).get(station.id)
        if entry is None:
            return
        detail = await self._post(
            "/poi-detail/", {"serviceStationId": entry["id"], "fuelType": "4"}
        )
        items = (detail.get("station") or {}).get("prices") or []
        apply_mehrtanken_prices(station, items, wanted, datetime.now(UTC))


def _count(value: Any) -> int | None:
    """A positive whole number from a feed; None for anything else."""
    try:
        number = int(value)
    except (TypeError, ValueError, OverflowError):
        return None
    return number if number > 0 else None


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
                "quantity": _count(conn.get("Quantity")) or 1,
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
        points=_count(raw.get("NumberOfPoints")),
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


# NOBIL API v3 attribute values: availability 3 = employees, 5 = residents (not public).
_NOBIL_NOT_PUBLIC = {"3", "5"}
# Connector types that are always DC: CHAdeMO, CCS, Tesla and their combinations.
_NOBIL_DC_CONNECTORS = {"30", "39", "40", "41", "42", "43"}
# Charging capacity value -> kW; None where the value is not a single power.
_NOBIL_CAPACITY_KW: dict[str, float | None] = {
    "7": 3.6, "8": 7.4, "10": 11.0, "11": 22.0, "12": 43.0, "13": 50.0,
    "19": 20.0, "22": 135.0, "23": 100.0, "24": 150.0, "25": 350.0, "28": 50.0,
    "20": None, "21": None,
}  # fmt: skip
_NOBIL_KW = re.compile(r"(\d+(?:[.,]\d+)?)\s*kW", re.IGNORECASE)
_NOBIL_NUMBER = re.compile(r"-?\d+(?:\.\d+)?")


def _nobil_attr(group: Any, type_id: str) -> dict[str, Any]:
    attr = group.get(type_id) if isinstance(group, dict) else None
    return attr if isinstance(attr, dict) else {}


def _nobil_label(attr: dict[str, Any]) -> str | None:
    value = attr.get("trans") or attr.get("attrval")
    return str(value) if value not in (None, "") else None


def _nobil_power_kw(attr: dict[str, Any]) -> float | None:
    valid = str(attr.get("attrvalid"))
    if valid in _NOBIL_CAPACITY_KW:
        return _NOBIL_CAPACITY_KW[valid]
    match = _NOBIL_KW.search(f"{attr.get('trans') or ''} {attr.get('attrval') or ''}")
    return float(match.group(1).replace(",", ".")) if match else None


def parse_nobil_station(raw: dict[str, Any]) -> Charger | None:
    """Convert a NOBIL charging station; None for unlocated, non-public or hydrogen sites."""
    csmd = raw.get("csmd") if isinstance(raw, dict) else None
    if not isinstance(csmd, dict) or csmd.get("id") is None:
        return None
    position = _NOBIL_NUMBER.findall(str(csmd.get("Position") or ""))
    if len(position) < 2:
        return None
    attrs = raw.get("attr") if isinstance(raw.get("attr"), dict) else {}
    station_attrs = attrs.get("st")
    availability = _nobil_attr(station_attrs, "2")
    if str(availability.get("attrvalid")) in _NOBIL_NOT_PUBLIC:
        return None

    grouped: dict[tuple[Any, ...], dict[str, Any]] = {}
    conns = attrs.get("conn")
    for conn in conns.values() if isinstance(conns, dict) else []:
        kind = _nobil_attr(conn, "4")
        if str(_nobil_attr(conn, "9").get("attrvalid")) == "1":
            continue  # out of service
        if str(_nobil_attr(conn, "26").get("attrvalid")) == "2" or str(kind.get("attrvalid")) == "70":
            continue  # hydrogen
        power = _nobil_power_kw(_nobil_attr(conn, "5"))
        direct = (
            str(kind.get("attrvalid")) in _NOBIL_DC_CONNECTORS
            or str(_nobil_attr(conn, "20").get("attrvalid")) == "4"
        )
        current = "DC" if direct else "AC"
        label = _nobil_label(kind)
        entry = grouped.setdefault(
            (label, power, current),
            {"type": label, "power_kw": power, "current": current, "quantity": 0},
        )
        entry["quantity"] += 1
    connectors = list(grouped.values())
    powers = [c["power_kw"] for c in connectors if c["power_kw"]]
    count = str(csmd.get("Number_charging_points") or "")
    operator = csmd.get("Operator") or csmd.get("Owned_by") or None
    return Charger(
        id=f"nobil-{csmd['id']}",
        name=csmd.get("name") or operator or "Ladestation",
        operator=operator,
        street=" ".join(
            p for p in (csmd.get("Street"), csmd.get("House_number")) if p
        )
        or None,
        postcode=csmd.get("Zipcode") or None,
        city=csmd.get("City") or None,
        lat=float(position[0]),
        lon=float(position[1]),
        max_power_kw=max(powers) if powers else None,
        points=int(count) if count.isdigit() else (sum(c["quantity"] for c in connectors) or None),
        usage=_nobil_label(availability),
        connectors=connectors,
        updated=csmd.get("Updated") or None,
        source="nobil",
    )


class NobilClient:
    """NOBIL (Enova): the official Nordic charging register; needs a free API key."""

    attribution = "NOBIL / Enova (CC BY 4.0)"

    def __init__(self, session: aiohttp.ClientSession, api_key: str) -> None:
        self._session = session
        self._key = api_key

    async def async_validate(self) -> None:
        await self._search(59.9139, 10.7522, 1.0, 1)

    async def async_fetch(
        self, lat: float, lon: float, radius_km: float, limit: int = NOBIL_LIMIT
    ) -> dict[str, Charger]:
        south, north, west, east = NOBIL_BOX
        if not (south <= lat <= north and west <= lon <= east):
            return {}
        chargers: dict[str, Charger] = {}
        for raw in await self._search(lat, lon, radius_km, limit):
            charger = parse_nobil_station(raw)
            if charger is not None:
                charger.distance_km = round(
                    haversine_km(lat, lon, charger.lat, charger.lon), 2
                )
                chargers[charger.id] = charger
        return chargers

    async def _search(
        self, lat: float, lon: float, radius_km: float, limit: int
    ) -> list[dict[str, Any]]:
        try:
            body = await _get_json(
                self._session,
                NOBIL_URL,
                {
                    "apikey": self._key,
                    "apiversion": "3",
                    "action": "search",
                    "type": "near",
                    "lat": str(lat),
                    "long": str(lon),
                    "distance": str(int(radius_km * 1000)),
                    "limit": str(limit),
                },
            )
        except TankeBilligerError as err:
            # The key is part of the query string and aiohttp puts the URL into its messages.
            raise type(err)(str(err).replace(self._key, "***")) from None
        stations = body.get("chargerstations") if isinstance(body, dict) else None
        if not isinstance(stations, list):
            message = str(body.get("error") or "") if isinstance(body, dict) else ""
            if "key" in message.lower():
                raise TankAuthError(message)
            raise TankDataError("Unexpected NOBIL response")
        return stations


# OSM socket tag -> (connector title, current type)
_OSM_SOCKETS = {
    "type2": ("Type 2", "AC"),
    "type2_cable": ("Type 2 (cable)", "AC"),
    "type2_combo": ("CCS (Type 2)", "DC"),
    "type1": ("Type 1", "AC"),
    "type1_combo": ("CCS (Type 1)", "DC"),
    "chademo": ("CHAdeMO", "DC"),
    "tesla_supercharger": ("Tesla Supercharger", "DC"),
    "tesla_supercharger_ccs": ("CCS (Tesla)", "DC"),
    "tesla_destination": ("Tesla Destination", "AC"),
    "schuko": ("Schuko", "AC"),
}
_OSM_NUMBER = re.compile(r"(\d+(?:[.,]\d+)?)\s*(kw|w)?", re.IGNORECASE)


def _osm_power_kw(value: str | None) -> float | None:
    """Highest power in an OSM output value such as `22 kW`, `11;22` or `150000 W`."""
    powers = []
    for number, unit in _OSM_NUMBER.findall(value or ""):
        power = float(number.replace(",", "."))
        if unit.lower() == "w" or (not unit and power > 1000):
            power /= 1000
        powers.append(power)
    return max(powers) if powers else None


def parse_osm_element(element: dict[str, Any]) -> Charger | None:
    """Convert an OpenStreetMap `amenity=charging_station`; None for private or unlocated ones."""
    tags = element.get("tags") or {}
    if tags.get("access") in ("private", "no"):
        return None
    center = element.get("center") or {}
    lat = element.get("lat", center.get("lat"))
    lon = element.get("lon", center.get("lon"))
    if element.get("id") is None or lat is None or lon is None:
        return None

    sockets: dict[str, dict[str, Any]] = {}
    for key, value in tags.items():
        parts = key.split(":")
        if parts[0] != "socket" or value == "no":
            continue
        if len(parts) == 2:
            entry = sockets.setdefault(parts[1], {"quantity": 1, "power_kw": None})
            entry["quantity"] = int(value) if value.isdigit() else 1
        elif len(parts) == 3 and parts[2] == "output":
            entry = sockets.setdefault(parts[1], {"quantity": 1, "power_kw": None})
            entry["power_kw"] = _osm_power_kw(value)
    connectors = []
    for kind, entry in sockets.items():
        if entry["quantity"] < 1:
            continue
        title, current = _OSM_SOCKETS.get(kind, (kind.replace("_", " ").title(), ""))
        connectors.append(
            {
                "type": title,
                "power_kw": entry["power_kw"],
                "current": current,
                "quantity": entry["quantity"],
            }
        )
    powers = [c["power_kw"] for c in connectors if c["power_kw"]]
    if not powers:
        station_power = _osm_power_kw(tags.get("charging_station:output"))
        powers = [station_power] if station_power else []
    capacity = tags.get("capacity")
    operator = tags.get("operator") or tags.get("network") or tags.get("brand")
    return Charger(
        id=f"osm-{str(element.get('type', 'node'))[0]}{element['id']}",
        name=tags.get("name") or operator or "Ladestation",
        operator=operator,
        street=" ".join(
            p for p in (tags.get("addr:street"), tags.get("addr:housenumber")) if p
        )
        or None,
        postcode=tags.get("addr:postcode"),
        city=tags.get("addr:city"),
        lat=float(lat),
        lon=float(lon),
        max_power_kw=max(powers) if powers else None,
        points=int(capacity) if capacity and capacity.isdigit() else None,
        usage=tags.get("access"),
        cost=tags.get("charge") or None,
        connectors=connectors,
        source="osm",
    )


class OverpassChargerClient:
    """OpenStreetMap via the Overpass API: charging sites around a point, no key needed."""

    attribution = "\u00a9 OpenStreetMap-Mitwirkende (ODbL)"

    def __init__(self, session: aiohttp.ClientSession) -> None:
        self._session = session

    async def async_fetch(
        self, lat: float, lon: float, radius_km: float, limit: int = OSM_LIMIT
    ) -> dict[str, Charger]:
        query = (
            f"[out:json][timeout:20];nwr[\"amenity\"=\"charging_station\"]"
            f"(around:{int(radius_km * 1000)},{lat},{lon});out center tags;"
        )
        body: Any = None
        failure: TankeBilligerError | None = None
        for url in OVERPASS_URLS:
            try:
                body = await _get_json(self._session, url, {"data": query})
                break
            except (TankConnectionError, TankRateLimitError) as err:
                failure = err
        if body is None:
            raise failure or TankDataError("No Overpass server answered")
        if not isinstance(body, dict) or not isinstance(body.get("elements"), list):
            raise TankDataError("Unexpected Overpass response")
        found: list[Charger] = []
        for raw in body["elements"]:
            charger = parse_osm_element(raw)
            if charger is not None:
                charger.distance_km = round(
                    haversine_km(lat, lon, charger.lat, charger.lon), 2
                )
                found.append(charger)
        found.sort(key=lambda c: c.distance_km or 0)
        return {c.id: c for c in found[:limit]}


def _bnetza_connector(raw: dict[str, Any]) -> tuple[str, str]:
    """Short title and current type for a Bundesnetzagentur connector description."""
    text = str(raw.get("type") or "")
    upper = text.upper()
    current = "DC" if upper.startswith("DC") else "AC" if upper.startswith("AC") else ""
    for needle, title in (
        ("CCS", "CCS (Type 2)"),
        ("CHAdeMO", "CHAdeMO"),
        ("Typ 2", "Type 2"),
        ("Schuko", "Schuko"),
    ):
        if needle.lower() in text.lower():
            return title, current
    return text or "?", current


def parse_bnetza_stations(stations: list[Any]) -> list[Charger]:
    """Group Bundesnetzagentur entries on the same spot and operator into one site."""
    sites: dict[tuple[float, float, str | None], Charger] = {}
    for raw in stations:
        if not isinstance(raw, dict) or raw.get("status") != "In Betrieb":
            continue
        try:
            lat, lon = float(raw["lat"]), float(raw["lon"])
        except (KeyError, TypeError, ValueError):
            continue
        operator = raw.get("operator") or None
        site = sites.get((round(lat, 4), round(lon, 4), operator))
        if site is None:
            site = sites[(round(lat, 4), round(lon, 4), operator)] = Charger(
                id=f"bnetza-{raw.get('station_id') or len(sites)}",
                name=operator or "Ladestation",
                operator=operator,
                street=None,
                postcode=raw.get("post_code"),
                city=raw.get("place"),
                lat=lat,
                lon=lon,
                points=0,
                source="bnetza",
            )
        site.points = (site.points or 0) + int(raw.get("points") or 1)
        # The register's `power_kw` is the total of the whole charging device, not of one point.
        powers: list[float] = []
        for conn in raw.get("connectors") or []:
            if not isinstance(conn, dict):
                continue
            title, current = _bnetza_connector(conn)
            power = float(conn.get("power_kw") or 0) or None
            powers.append(power or 0)
            known = next(
                (
                    c
                    for c in site.connectors
                    if c["type"] == title and c["power_kw"] == power
                ),
                None,
            )
            if known:
                known["quantity"] += 1
            else:
                site.connectors.append(
                    {"type": title, "power_kw": power, "current": current, "quantity": 1}
                )
        best = max(powers + [site.max_power_kw or 0])
        site.max_power_kw = best or None
    return list(sites.values())


class BnetzaChargerClient:
    """Bundesnetzagentur charging register via InfraNode: the nearest city bucket, no key."""

    attribution = "Bundesnetzagentur (CC BY 4.0) via InfraNode"

    def __init__(self, session: aiohttp.ClientSession) -> None:
        self._session = session
        self._cities: list[tuple[str, float, float]] = []
        self._cities_at = 0.0
        self._sites: dict[str, tuple[float, list[Charger]]] = {}

    async def _nearest_city(self, lat: float, lon: float) -> str | None:
        if not self._cities or time.monotonic() - self._cities_at > BNETZA_CITIES_TTL:
            body = await _get_json(self._session, f"{INFRANODE_URL}/cities")
            data = body.get("data") if isinstance(body, dict) else None
            if not isinstance(data, list):
                raise TankDataError("Unexpected InfraNode city list")
            self._cities = [
                (c["slug"], c["geo"]["lat"], c["geo"]["lon"])
                for c in data
                if isinstance(c, dict) and c.get("slug") and isinstance(c.get("geo"), dict)
            ]
            self._cities_at = time.monotonic()
        if not self._cities:
            return None
        slug, clat, clon = min(
            self._cities, key=lambda c: haversine_km(lat, lon, c[1], c[2])
        )
        return slug if haversine_km(lat, lon, clat, clon) <= BNETZA_MAX_CITY_KM else None

    async def async_fetch(
        self, lat: float, lon: float, radius_km: float, limit: int = BNETZA_LIMIT
    ) -> dict[str, Charger]:
        slug = await self._nearest_city(lat, lon)
        if slug is None:
            return {}
        cached = self._sites.get(slug)
        if cached is None or time.monotonic() - cached[0] > BNETZA_SITES_TTL:
            body = await _get_json(self._session, f"{INFRANODE_URL}/cities/{slug}/charging")
            try:
                stations = body["data"]["payload"]["stations"]
            except (KeyError, TypeError) as err:
                raise TankDataError("Unexpected InfraNode charging response") from err
            if not isinstance(stations, list):
                raise TankDataError("Unexpected InfraNode charging response")
            cached = (time.monotonic(), parse_bnetza_stations(stations))
            self._sites[slug] = cached
        found = []
        for charger in cached[1]:
            distance = haversine_km(lat, lon, charger.lat, charger.lon)
            if distance <= radius_km:
                found.append(replace(charger, distance_km=round(distance, 2)))
        found.sort(key=lambda c: c.distance_km or 0)
        return {c.id: c for c in found[:limit]}


def merge_chargers(
    primary: dict[str, Charger], secondary: dict[str, Charger]
) -> dict[str, Charger]:
    """Add the secondary sites; one next to a primary site only fills gaps in the power data."""
    merged = dict(primary)
    for charger in secondary.values():
        twin = next(
            (
                p
                for p in primary.values()
                if haversine_km(p.lat, p.lon, charger.lat, charger.lon) < CHARGER_MERGE_KM
            ),
            None,
        )
        if twin is None:
            merged[charger.id] = charger
        elif not any(c.get("power_kw") for c in twin.connectors) and not twin.max_power_kw:
            # Never overwrite what the primary source lists; take over only when it has no power at all.
            twin.max_power_kw = charger.max_power_kw
            twin.connectors = charger.connectors or twin.connectors
        if twin is not None:
            for attr in ("street", "postcode", "city", "operator", "usage", "cost"):
                if not getattr(twin, attr) and getattr(charger, attr):
                    setattr(twin, attr, getattr(charger, attr))
            if twin.name in (twin.operator, "Ladestation") and charger.name not in (
                charger.operator,
                "Ladestation",
            ):
                twin.name = charger.name
    return merged


class ChargerClient:
    """Charging sites from OpenStreetMap and the Bundesnetzagentur, plus Open Charge Map with a key.

    A source that fails is only logged; its last result is kept and the others still work.
    """

    def __init__(
        self,
        session: aiohttp.ClientSession,
        ocm_key: str | None = None,
        nobil_key: str | None = None,
    ) -> None:
        # Order is the merge priority: the first source keeps its values, later ones only fill gaps.
        # The register comes before OpenStreetMap because it lists the power per connector.
        self._sources: list[tuple[str, Any]] = []
        names = []
        if nobil_key:
            self._sources.append(("NOBIL", NobilClient(session, nobil_key)))
            names.append(NobilClient.attribution)
        if ocm_key:
            self._sources.append(("Open Charge Map", OpenChargeMapClient(session, ocm_key)))
            names.append(OpenChargeMapClient.attribution)
        self._sources.append(("Bundesnetzagentur", BnetzaChargerClient(session)))
        self._sources.append(("OpenStreetMap", OverpassChargerClient(session)))
        names.append(OverpassChargerClient.attribution)
        names.append(BnetzaChargerClient.attribution)
        self.attribution = "Ladestationen: " + " \u00b7 ".join(names)
        self._last: dict[str, tuple[float, float, dict[str, Charger]]] = {}
        self._down: set[str] = set()

    def _kept(self, name: str, lat: float, lon: float) -> dict[str, Charger]:
        """The last result of a source, but only while the position is still about the same."""
        last = self._last.get(name)
        if last is None or haversine_km(lat, lon, last[0], last[1]) > CHARGER_KEEP_KM:
            return {}
        return last[2]

    async def async_fetch(
        self, lat: float, lon: float, radius_km: float
    ) -> dict[str, Charger]:
        merged: dict[str, Charger] = {}
        for name, source in self._sources:
            try:
                found = await source.async_fetch(lat, lon, radius_km)
            except Exception as err:  # noqa: BLE001 - a broken source must not break the rest
                found = self._kept(name, lat, lon)
                if name not in self._down:
                    self._down.add(name)
                    _LOGGER.warning(
                        "Charging source %s is not available, skipping it: %s", name, err
                    )
                else:
                    _LOGGER.debug("Charging source %s still not available: %s", name, err)
            else:
                self._last[name] = (lat, lon, found)
                if name in self._down:
                    self._down.discard(name)
                    _LOGGER.info("Charging source %s is available again", name)
            merged = merge_chargers(merged, found)
        return merged
