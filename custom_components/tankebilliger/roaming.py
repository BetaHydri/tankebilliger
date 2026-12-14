"""Nearby search that follows the tracker into other countries (Home Assistant independent)."""

from __future__ import annotations

from collections.abc import Collection
from dataclasses import dataclass, field, replace
import logging
from typing import Any

import aiohttp

from .api import DE_ALL_FUELS, Station, TankData, TankPulsClient
from .const import NEARBY_EXTRAS_INTERVAL, PRICE_UNIT
from .countries import KEYED_COUNTRIES, candidate_countries, create_country_client

_LOGGER = logging.getLogger(__name__)

# Super 95 is sold as E5, E10 or plain 95, depending on the country.
SUPER95 = ("e5", "e10", "petrol95")


def supported_fuels(client: Any) -> tuple[str, ...]:
    country = getattr(client, "country", None)
    return country.fuels if country is not None else DE_ALL_FUELS


def plan_fuels(
    wanted: Collection[str], supported: Collection[str]
) -> tuple[list[str], dict[str, tuple[str, ...]]]:
    """Fuels to request from a source, and the wanted Super 95 kinds it has to stand in for."""
    request: list[str] = []
    alias: dict[str, tuple[str, ...]] = {}
    for fuel in wanted:
        if fuel in supported:
            members: tuple[str, ...] = (fuel,)
        elif fuel in SUPER95:
            members = tuple(m for m in SUPER95 if m in supported)
            if not members:
                continue
            alias[fuel] = members
        else:
            continue
        request.extend(m for m in members if m not in request)
    return request, alias


def apply_aliases(
    stations: dict[str, Station], alias: dict[str, tuple[str, ...]]
) -> dict[str, Station]:
    """Give each station the wanted Super 95 key from its cheapest equivalent price."""
    if not alias:
        return stations
    result: dict[str, Station] = {}
    for station_id, station in stations.items():
        prices = dict(station.prices)
        since = dict(station.price_since)
        for fuel, members in alias.items():
            found = [(station.prices[m], m) for m in members if m in station.prices]
            if found:
                price, member = min(found)
                prices[fuel] = price
                since[fuel] = station.price_since.get(member)
        result[station_id] = replace(station, prices=prices, price_since=since)
    return result


@dataclass(slots=True)
class NearbyResult:
    country: str | None
    stations: dict[str, Station] = field(default_factory=dict)
    unit: str = PRICE_UNIT
    decimals: int = 3
    source_date: str | None = None


class Roamer:
    """Fetches the stations around a position from the source of the country it is in."""

    def __init__(
        self,
        session: aiohttp.ClientSession,
        home: Any,
        anchor: tuple[float, float],
        radius_km: float,
        api_key: str | None = None,
        tankpuls_key: str | None = None,
        tankerkoenig_key: str | None = None,
    ) -> None:
        self._session = session
        self._anchor = anchor
        self._radius = radius_km
        self._api_key = (api_key or "").strip() or None
        self._tankpuls_key = tankpuls_key
        self._tankerkoenig_key = tankerkoenig_key
        country = getattr(home, "country", None)
        self.home_country: str = country.code if country is not None else "DE"
        # InfraNode only knows its city; TankPuls searches around any point in Germany.
        self._clients: dict[str, Any] = (
            {} if getattr(home, "provider", "") == "infranode" else {self.home_country: home}
        )

    def _client(self, code: str) -> Any:
        client = self._clients.get(code)
        if client is None:
            lat, lon = self._anchor
            if code == "DE":
                client = TankPulsClient(
                    self._session,
                    lat,
                    lon,
                    self._radius,
                    api_key=self._tankpuls_key,
                    tankerkoenig_key=self._tankerkoenig_key,
                )
            else:
                client = create_country_client(
                    self._session,
                    code,
                    lat,
                    lon,
                    self._radius,
                    self._api_key if code in KEYED_COUNTRIES else None,
                )
            self._clients[code] = client
        return client

    @staticmethod
    def _result(code: str, client: Any, stations: dict[str, Station]) -> NearbyResult:
        return NearbyResult(
            country=code,
            stations=stations,
            unit=getattr(client, "price_unit", PRICE_UNIT),
            decimals=getattr(client, "price_decimals", 3),
            source_date=getattr(client, "source_date", None),
        )

    async def async_fetch_nearby(
        self,
        wanted: Collection[str],
        lat: float,
        lon: float,
        radius_km: float,
        area: TankData,
        settled: bool = False,
    ) -> NearbyResult:
        """Stations around the point; raises when every source in reach failed.

        `settled` is set once the tracker stopped, then extra fuels are asked for again.
        """
        codes = candidate_countries(lat, lon)
        if self.home_country in codes:
            codes.remove(self.home_country)
            codes.insert(0, self.home_country)
        empty: NearbyResult | None = None
        error: Exception | None = None
        for code in codes:
            client = self._client(code)
            if hasattr(client, "extras_interval"):
                client.extras_interval = 0.0 if settled else NEARBY_EXTRAS_INTERVAL
            request, alias = plan_fuels(wanted, supported_fuels(client))
            if not request:
                continue
            try:
                stations = await client.async_fetch_nearby(
                    request, lat, lon, radius_km, area
                )
            except Exception as err:  # noqa: BLE001 - try the next country at a border
                _LOGGER.debug("Nearby search in %s failed: %s", code, err)
                error = err
                continue
            if stations:
                return self._result(code, client, apply_aliases(stations, alias))
            if empty is None:
                empty = self._result(code, client, {})
        if empty is not None:
            return empty
        if error is not None:
            raise error
        return NearbyResult(country=None)
