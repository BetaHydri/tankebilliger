"""Official fuel price feeds of other European countries (Home Assistant independent).

Every client turns the feed of one country into the shared `Station` model.
Values are taken as the feed lists them; the mapping of the feed's fuel names to
the fuel keys of this integration is in the `_*_FUELS` tables.
"""

from __future__ import annotations

import asyncio
import csv
from collections.abc import Collection
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from functools import lru_cache
import json
import logging
import re
from statistics import median
import time
from typing import Any
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import aiohttp

from .api import (
    REQUEST_TIMEOUT,
    Station,
    TankData,
    TankDataError,
    TankeBilligerError,
    TankNotFoundError,
    _get_json,
    _get_text,
    haversine_km,
)

BULK_TIMEOUT = aiohttp.ClientTimeout(total=90)
_LOGGER = logging.getLogger(__name__)
BULK_TTL = 240
STALE_MAX = 6 * 3600  # how long the last good data is served while a source is down
STATION_LIMIT_PAGES = 30

FR_URL = (
    "https://data.economie.gouv.fr/api/explore/v2.1/catalog/datasets/"
    "prix-des-carburants-en-france-flux-instantane-v2/records"
)
AT_URL = "https://api.e-control.at/sprit/1.0/search/gas-stations/by-address"
IT_STATIONS_URL = "https://www.mimit.gov.it/images/exportCSV/anagrafica_impianti_attivi.csv"
IT_PRICES_URL = "https://www.mimit.gov.it/images/exportCSV/prezzo_alle_8.csv"
IT_STATIONS_TTL = 86400
PT_URL = "https://precoscombustiveis.dgeg.gov.pt/api/PrecoComb/PesquisarPostos"
ES_URL = (
    "https://sedeaplicaciones.minetur.gob.es/ServiciosRESTCarburantes/"
    "PreciosCarburantes/EstacionesTerrestres/"
)
HR_URL = "https://mzoe-gor.hr/data.json"
# Fallback for Spain while the ministry service is down: Gasolina hoy, same ministry data.
ES_NEARBY_URL = "https://api.preciosgasolina.es/v1/stations/nearby"
_ES_NEARBY_FUELS = {
    "gasoline_95": "e5",
    "gasoline_98": "petrol98",
    "diesel": "diesel",
    "diesel_premium": "diesel_premium",
    "lpg": "lpg",
}
_ES_BOX = (27.0, 44.5, -19.0, 5.0)
DK_OK_URL = "https://mobility-prices.ok.dk/api/v1/fuel-prices"
DK_SHELL_URL = "https://shellpumpepriser.geoapp.me/v1/prices"
DK_OIL_URL = "https://apim-fuel-prices-prod.azure-api.net/Oil-FuelPrices/prices"
DK_GOON_URL = "https://goon.nu/wp-json/goon/v1/pump-prices"
_DK_BOX = (54.4, 57.9, 7.7, 15.3)
_DK_OK = {"Blyfri 95": "petrol95", "Svovlfri Diesel": "diesel"}
_DK_SHELL = {
    "Blyfri 95": "petrol95",
    "FuelSave Diesel": "diesel",
    "V-Power Diesel": "diesel_premium",
}
_DK_OIL = {"95E10": "petrol95", "DieselB7": "diesel"}
_DK_GOON = {"Blyfri 95": "petrol95", "Diesel": "diesel"}

_FR_FUELS = {
    "gazole": "diesel",
    "sp95": "e5",
    "e10": "e10",
    "sp98": "petrol98",
    "e85": "e85",
    "gplc": "lpg",
}
_AT_FUELS = {"SUP": "petrol95", "DIE": "diesel"}
_AT_DAYS = {"MO": "mon", "DI": "tue", "MI": "wed", "DO": "thu", "FR": "fri", "SA": "sat", "SO": "sun"}
_IT_FUELS = {
    "Benzina": "petrol95",
    "Gasolio": "diesel",
    "Gasolio speciale": "diesel_premium",
    "Gasolio Premium": "diesel_premium",
    "HVO": "hvo",
    "HVO100": "hvo",
    "GPL": "lpg",
}
# DGEG fuel type ids (GetTiposCombustiveis) and the names used in the result rows.
_PT_IDS = {
    "diesel": "2101",
    "diesel_premium": "2105",
    "petrol95": "3201",
    "petrol98": "3400",
    "lpg": "1120",
}
_PT_NAMES = {
    "Gasóleo simples": "diesel",
    "Gasóleo especial": "diesel_premium",
    "Gasolina simples 95": "petrol95",
    "Gasolina 98": "petrol98",
    "GPL Auto": "lpg",
}
# Columns of the Spanish ministry feed; the first present column of a fuel wins.
_ES_FUELS = {
    "e5": ("Precio Gasolina 95 E5",),
    "e10": ("Precio Gasolina 95 E10",),
    "petrol98": ("Precio Gasolina 98 E5", "Precio Gasolina 98 E10"),
    "diesel": ("Precio Gasoleo A",),
    "diesel_premium": ("Precio Gasoleo Premium",),
    "lpg": ("Precio Gases licuados del petróleo",),
    "e85": ("Precio Bioetanol",),
}
# Croatian fuel kinds (vrsta_goriva); the with/without additives split is per company, same grade.
_HR_KINDS = {1: "petrol95", 2: "petrol95", 7: "diesel", 8: "diesel", 9: "lpg"}
_HR_DAYS = {1: ("mon", "tue", "wed", "thu", "fri"), 2: ("sat",), 3: ("sun",)}

_NUMBER = re.compile(r"-?\d+(?:[.,]\d+)?")


def _num(value: Any) -> float | None:
    """A number from a feed value such as `1,459`, `1.459` or `1,699 €`."""
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    if not isinstance(value, str):
        return None
    match = _NUMBER.search(value)
    return float(match.group().replace(",", ".")) if match else None


def _price(value: Any) -> float | None:
    number = _num(value)
    return number if number and number > 0 else None


@lru_cache(maxsize=None)
def _zone(name: str) -> ZoneInfo | None:
    try:
        return ZoneInfo(name)
    except ZoneInfoNotFoundError:
        return None


def _local_iso(text: Any, fmt: str, zone: str) -> str | None:
    """ISO 8601 timestamp for a local time string; None when it cannot be read."""
    if not isinstance(text, str):
        return None
    try:
        moment = datetime.strptime(text.strip(), fmt)
    except ValueError:
        return None
    tz = _zone(zone)
    return (moment.replace(tzinfo=tz) if tz else moment).isoformat()


def _located(lat: Any, lon: Any, box: tuple[float, float, float, float]) -> tuple[float, float] | None:
    """Coordinates when they lie inside the country's bounding box (lat/lon min/max)."""
    la, lo = _num(lat), _num(lon)
    if la is None or lo is None:
        return None
    lat_min, lat_max, lon_min, lon_max = box
    if lat_min <= la <= lat_max and lon_min <= lo <= lon_max:
        return la, lo
    return None


def drop_implausible(stations: list[Station]) -> list[Station]:
    """Remove prices below half or above twice the national median of their fuel.

    The feeds contain entry errors such as a diesel price of exactly 1.000 that
    would otherwise show up as the cheapest station.
    """
    by_fuel: dict[str, list[float]] = {}
    for station in stations:
        for fuel, price in station.prices.items():
            by_fuel.setdefault(fuel, []).append(price)
    limits = {
        fuel: (median(prices) * 0.5, median(prices) * 2)
        for fuel, prices in by_fuel.items()
        if len(prices) >= 20
    }
    kept: list[Station] = []
    dropped = 0
    for station in stations:
        for fuel in list(station.prices):
            low, high = limits.get(fuel, (0.0, float("inf")))
            if not low <= station.prices[fuel] <= high:
                del station.prices[fuel]
                station.price_since.pop(fuel, None)
                dropped += 1
        if station.prices:
            kept.append(station)
    if dropped:
        _LOGGER.debug("Ignored %d implausible prices", dropped)
    return kept


@dataclass(frozen=True, slots=True)
class Country:
    code: str
    fuels: tuple[str, ...]
    source: str
    attribution: str
    unit: str = "€/L"
    decimals: int = 3


class CountryClient:
    """Base class: stations within a radius around a point, from one country's feed."""

    provider = "country"
    country: Country
    # Date of the data file when the source states one (Italy, Croatia).
    source_date: str | None = None

    def __init__(
        self,
        session: aiohttp.ClientSession,
        latitude: float,
        longitude: float,
        radius_km: float,
        api_key: str | None = None,
    ) -> None:
        self._session = session
        self._lat = latitude
        self._lon = longitude
        self._radius = radius_km
        self._api_key = (api_key or "").strip() or None
        self._last: tuple[float, TankData] | None = None
        self._failing = False

    @property
    def provider_name(self) -> str:
        return self.country.source

    @property
    def attribution(self) -> str:
        return self.country.attribution

    @property
    def price_unit(self) -> str:
        return self.country.unit

    @property
    def price_decimals(self) -> int:
        return self.country.decimals

    async def async_validate(self) -> None:
        data = await self.async_fetch(self.country.fuels, [])
        if not data.stations:
            raise TankNotFoundError("no stations around this location")

    async def _around(
        self, fuels: Collection[str], lat: float, lon: float, radius_km: float
    ) -> dict[str, Station]:
        raise NotImplementedError

    async def _lookup(
        self, fuels: Collection[str], ids: Collection[str]
    ) -> dict[str, Station]:
        """Stations by id, wherever they are; feeds without such a query return nothing."""
        return {}

    async def async_fetch(
        self, fuels: Collection[str], tracked: Collection[str]
    ) -> TankData:
        """Fresh data; on a failing source the last good data is kept for STALE_MAX."""
        try:
            data = await self._fetch_fresh(fuels, tracked)
        except TankeBilligerError as err:
            return self._stale(err)
        except (KeyError, TypeError, ValueError, AttributeError, IndexError) as err:
            wrapped = TankDataError(f"Unreadable data from {self.provider_name}: {err!r}")
            wrapped.__cause__ = err
            return self._stale(wrapped)
        if self._failing:
            _LOGGER.info("%s is available again", self.provider_name)
            self._failing = False
        self._last = (time.monotonic(), data)
        return data

    def _stale(self, err: TankeBilligerError) -> TankData:
        last = self._last
        if last is None or time.monotonic() - last[0] >= STALE_MAX:
            raise err
        _LOGGER.log(
            logging.DEBUG if self._failing else logging.WARNING,
            "%s not available, keeping the last data: %s",
            self.provider_name,
            err,
        )
        self._failing = True
        return last[1]

    async def _fetch_fresh(
        self, fuels: Collection[str], tracked: Collection[str]
    ) -> TankData:
        stations = await self._around(fuels, self._lat, self._lon, self._radius)
        missing = [sid for sid in tracked if sid not in stations]
        if missing:
            for sid, station in (await self._lookup(fuels, missing)).items():
                if station.lat is not None and station.lon is not None:
                    station = replace(
                        station,
                        distance_km=round(
                            haversine_km(self._lat, self._lon, station.lat, station.lon), 2
                        ),
                    )
                stations[sid] = replace(station, in_area=False)
        return TankData(stations=stations)

    async def async_fetch_nearby(
        self,
        fuels: Collection[str],
        lat: float,
        lon: float,
        radius_km: float,
        area: TankData,
    ) -> dict[str, Station]:
        return await self._around(fuels, lat, lon, radius_km)


class _BulkClient(CountryClient):
    """Feeds that only come as one file for the whole country; cached and filtered here."""

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self._cache: tuple[frozenset[str], float, list[Station]] | None = None

    async def _load_all(self, fuels: Collection[str]) -> list[Station]:
        raise NotImplementedError

    async def _all(self, fuels: Collection[str]) -> list[Station]:
        key = frozenset(fuels)
        cache = self._cache
        if cache and cache[0] == key and time.monotonic() - cache[1] < BULK_TTL:
            return cache[2]
        stations = await self._load_all(fuels)
        stations = await asyncio.to_thread(drop_implausible, stations)
        self._cache = (key, time.monotonic(), stations)
        return stations

    async def _around(
        self, fuels: Collection[str], lat: float, lon: float, radius_km: float
    ) -> dict[str, Station]:
        found: dict[str, Station] = {}
        for station in await self._all(fuels):
            if station.lat is None or station.lon is None:
                continue
            distance = haversine_km(lat, lon, station.lat, station.lon)
            if distance <= radius_km and any(f in station.prices for f in fuels):
                found[station.id] = replace(station, distance_km=round(distance, 2))
        return found

    async def _lookup(
        self, fuels: Collection[str], ids: Collection[str]
    ) -> dict[str, Station]:
        wanted = set(ids)
        return {s.id: s for s in await self._all(fuels) if s.id in wanted}


class FranceClient(CountryClient):
    """France: prix-carburants.gouv.fr open data (DGCCRF) via the Opendatasoft API."""

    country = Country(
        "FR",
        ("e10", "e5", "petrol98", "diesel", "lpg", "e85"),
        "data.economie.gouv.fr",
        "Prix : data.economie.gouv.fr, DGCCRF (Licence Ouverte 2.0)",
    )
    _SELECT = ",".join(
        ["id", "adresse", "ville", "cp", "geom"]
        + [f"{key}_{part}" for key in _FR_FUELS for part in ("prix", "maj")]
    )

    async def _query(self, where: str) -> list[dict[str, Any]]:
        records: list[dict[str, Any]] = []
        for page in range(STATION_LIMIT_PAGES):
            body = await _get_json(
                self._session,
                FR_URL,
                {
                    "select": self._SELECT,
                    "where": where,
                    "order_by": "id",
                    "limit": "100",
                    "offset": str(page * 100),
                },
            )
            results = body.get("results") if isinstance(body, dict) else None
            if not isinstance(results, list):
                raise TankDataError("Unexpected response of data.economie.gouv.fr")
            records.extend(results)
            if len(results) < 100:
                break
        return records

    @staticmethod
    def _parse(raw: dict[str, Any]) -> Station | None:
        geom = raw.get("geom") or {}
        lat, lon = _num(geom.get("lat")), _num(geom.get("lon"))
        if lat is None or lon is None:
            return None
        street = raw.get("adresse") or None
        station = Station(
            id=str(raw["id"]),
            name=street or str(raw["id"]),
            brand=None,
            street=street,
            postcode=raw.get("cp"),
            city=raw.get("ville"),
            lat=lat,
            lon=lon,
            is_open=True,
        )
        for key, fuel in _FR_FUELS.items():
            price = _price(raw.get(f"{key}_prix"))
            if price is not None:
                station.prices[fuel] = price
                station.price_since[fuel] = raw.get(f"{key}_maj")
        return station if station.prices else None

    async def _around(
        self, fuels: Collection[str], lat: float, lon: float, radius_km: float
    ) -> dict[str, Station]:
        where = f"within_distance(geom, geom'POINT({lon} {lat})', {radius_km}km)"
        found: dict[str, Station] = {}
        for raw in await self._query(where):
            station = self._parse(raw)
            if station is None or not any(f in station.prices for f in fuels):
                continue
            station.distance_km = round(
                haversine_km(lat, lon, station.lat, station.lon), 2
            )
            found[station.id] = station
        return found

    async def _lookup(
        self, fuels: Collection[str], ids: Collection[str]
    ) -> dict[str, Station]:
        numeric = [i for i in ids if str(i).isdigit()]
        if not numeric:
            return {}
        found: dict[str, Station] = {}
        for raw in await self._query(f"id in ({','.join(numeric)})"):
            station = self._parse(raw)
            if station is not None:
                found[station.id] = station
        return found


class AustriaClient(CountryClient):
    """Austria: E-Control Spritpreisrechner; the API lists the 10 nearest stations per fuel."""

    country = Country(
        "AT",
        ("petrol95", "diesel"),
        "E-Control Spritpreisrechner",
        "Preise: E-Control Spritpreisrechner",
    )

    @staticmethod
    def _hours(raw: Any) -> list[dict[str, Any]]:
        ranges = []
        for entry in raw or []:
            day = _AT_DAYS.get(entry.get("day"))
            if day and entry.get("from") and entry.get("to"):
                ranges.append({"days": [day], "open": entry["from"], "close": entry["to"]})
        return ranges

    async def _around(
        self, fuels: Collection[str], lat: float, lon: float, radius_km: float
    ) -> dict[str, Station]:
        codes = [code for code, fuel in _AT_FUELS.items() if fuel in fuels]
        bodies = await asyncio.gather(
            *(
                _get_json(
                    self._session,
                    AT_URL,
                    {
                        "latitude": str(lat),
                        "longitude": str(lon),
                        "fuelType": code,
                        "includeClosed": "false",
                    },
                )
                for code in codes
            )
        )
        stations: dict[str, Station] = {}
        for body in bodies:
            if not isinstance(body, list):
                raise TankDataError("Unexpected response of E-Control")
            for raw in body:
                location = raw.get("location") or {}
                s_lat, s_lon = _num(location.get("latitude")), _num(location.get("longitude"))
                if s_lat is None or s_lon is None:
                    continue
                distance = haversine_km(lat, lon, s_lat, s_lon)
                if distance > radius_km:
                    continue
                sid = str(raw["id"])
                station = stations.get(sid)
                if station is None:
                    station = stations[sid] = Station(
                        id=sid,
                        name=raw.get("name") or sid,
                        brand=None,
                        street=location.get("address"),
                        postcode=location.get("postalCode"),
                        city=location.get("city"),
                        lat=s_lat,
                        lon=s_lon,
                        is_open=bool(raw.get("open", True)),
                        distance_km=round(distance, 2),
                        opening_hours=self._hours(raw.get("openingHours")),
                    )
                for item in raw.get("prices") or []:
                    fuel = _AT_FUELS.get(item.get("fuelType"))
                    price = _price(item.get("amount"))
                    if fuel and price is not None:
                        station.prices[fuel] = price
                        station.price_since[fuel] = None
        return stations


class ItalyClient(_BulkClient):
    """Italy: MIMIT Osservaprezzi carburanti, two CSV files with `|` as separator."""

    country = Country(
        "IT",
        ("petrol95", "diesel", "diesel_premium", "hvo", "lpg"),
        "MIMIT Osservaprezzi",
        "Prezzi: MIMIT Osservaprezzi carburanti (IODL 2.0)",
    )

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self._sites: tuple[float, dict[str, dict[str, str]]] | None = None

    @staticmethod
    def _rows(text: str) -> list[dict[str, str]]:
        """Rows of a feed file; the first line is `Estrazione del <date>`, then the header."""
        lines = text.lstrip("\ufeff").splitlines()
        if len(lines) < 3:
            raise TankDataError("Unexpected MIMIT file")
        reader = csv.DictReader(lines[1:], delimiter="|", quoting=csv.QUOTE_NONE)
        return list(reader)

    @staticmethod
    def extraction_date(text: str) -> str | None:
        """Date of the first line `Estrazione del <date>`."""
        found = re.match(r"Estrazione del (\d{4}-\d{2}-\d{2})", text.lstrip("\ufeff").lstrip())
        return found.group(1) if found else None

    @classmethod
    def parse_sites(cls, text: str) -> dict[str, dict[str, str]]:
        return {row["idImpianto"]: row for row in cls._rows(text) if row.get("idImpianto")}

    @classmethod
    def parse(cls, sites: dict[str, dict[str, str]], prices_text: str) -> list[Station]:
        # Self service beats served; the lowest price decides among several names of a fuel.
        best: dict[tuple[str, str], tuple[tuple[int, float], float, str | None]] = {}
        for row in cls._rows(prices_text):
            fuel = _IT_FUELS.get(row.get("descCarburante", ""))
            price = _price(row.get("prezzo"))
            sid = row.get("idImpianto")
            if not fuel or price is None or not sid or sid not in sites:
                continue
            rank = (0 if row.get("isSelf") == "1" else 1, price)
            if (sid, fuel) not in best or rank < best[(sid, fuel)][0]:
                best[(sid, fuel)] = (rank, price, row.get("dtComu"))
        stations: dict[str, Station] = {}
        for (sid, fuel), (_, price, stamp) in best.items():
            station = stations.get(sid)
            if station is None:
                site = sites[sid]
                position = _located(
                    site.get("Latitudine"), site.get("Longitudine"), (35.0, 48.0, 6.0, 19.0)
                )
                if position is None:
                    continue
                brand = (site.get("Bandiera") or "").strip() or None
                station = stations[sid] = Station(
                    id=sid,
                    name=brand or (site.get("Nome Impianto") or "").strip() or sid,
                    brand=brand,
                    street=(site.get("Indirizzo") or "").strip() or None,
                    postcode=None,
                    city=(site.get("Comune") or "").strip() or None,
                    lat=position[0],
                    lon=position[1],
                    is_open=True,
                )
            station.prices[fuel] = price
            station.price_since[fuel] = _local_iso(stamp, "%d/%m/%Y %H:%M:%S", "Europe/Rome")
        return list(stations.values())

    async def _load_all(self, fuels: Collection[str]) -> list[Station]:
        if self._sites is None or time.monotonic() - self._sites[0] > IT_STATIONS_TTL:
            try:
                text = await _get_text(
                    self._session, IT_STATIONS_URL, timeout=BULK_TIMEOUT
                )
                self._sites = (
                    time.monotonic(),
                    await asyncio.to_thread(self.parse_sites, text),
                )
            except Exception as err:  # noqa: BLE001
                if self._sites is None:
                    raise
                # Station master data changes rarely; the old list is still good.
                _LOGGER.debug("Italian station list not refreshed: %s", err)
        text = await _get_text(self._session, IT_PRICES_URL, timeout=BULK_TIMEOUT)
        self.source_date = self.extraction_date(text)
        return await asyncio.to_thread(self.parse, self._sites[1], text)


class PortugalClient(_BulkClient):
    """Portugal: DGEG Preços de Combustíveis; one row per station and fuel."""

    country = Country(
        "PT",
        ("petrol95", "petrol98", "diesel", "diesel_premium", "lpg"),
        "DGEG Preços de Combustíveis",
        "Preços: DGEG, precoscombustiveis.dgeg.gov.pt",
    )

    @staticmethod
    def parse(rows: list[dict[str, Any]]) -> list[Station]:
        stations: dict[str, Station] = {}
        for raw in rows:
            fuel = _PT_NAMES.get(raw.get("Combustivel", ""))
            price = _price(raw.get("Preco"))
            lat, lon = _num(raw.get("Latitude")), _num(raw.get("Longitude"))
            if not fuel or price is None or lat is None or lon is None:
                continue
            sid = str(raw["Id"])
            station = stations.get(sid)
            if station is None:
                brand = raw.get("Marca") or None
                station = stations[sid] = Station(
                    id=sid,
                    name=raw.get("Nome") or brand or sid,
                    brand=brand,
                    street=raw.get("Morada"),
                    postcode=raw.get("CodPostal"),
                    city=raw.get("Localidade") or raw.get("Municipio"),
                    lat=lat,
                    lon=lon,
                    is_open=True,
                )
            station.prices[fuel] = price
            station.price_since[fuel] = _local_iso(
                raw.get("DataAtualizacao"), "%Y-%m-%d %H:%M", "Europe/Lisbon"
            )
        return list(stations.values())

    async def _load_all(self, fuels: Collection[str]) -> list[Station]:
        ids = [_PT_IDS[f] for f in fuels if f in _PT_IDS]
        if not ids:
            return []
        text = await _get_text(
            self._session,
            PT_URL,
            {
                "idsTiposComb": ",".join(ids),
                "idMarca": "",
                "idTipoPosto": "",
                "idDistrito": "",
                "idsMunicipios": "",
                "qtdPorPagina": "50000",
                "pagina": "1",
            },
            timeout=BULK_TIMEOUT,
        )
        # Parsing reads time zone data from disk and takes long for the whole country.
        try:
            body = await asyncio.to_thread(json.loads, text.lstrip("\ufeff"))
        except ValueError as err:
            raise TankDataError("Invalid response of DGEG") from err
        rows = body.get("resultado") if isinstance(body, dict) else None
        if not isinstance(rows, list):
            raise TankDataError("Unexpected response of DGEG")
        return await asyncio.to_thread(self.parse, rows)


class SpainClient(_BulkClient):
    """Spain: Ministerio para la Transición Ecológica, all land stations in one JSON file."""

    country = Country(
        "ES",
        ("e5", "e10", "petrol98", "diesel", "diesel_premium", "lpg", "e85"),
        "Ministerio para la Transición Ecológica",
        "Precios: Ministerio para la Transición Ecológica y el Reto Demográfico",
    )

    @staticmethod
    def parse(body: dict[str, Any]) -> list[Station]:
        entries = body.get("ListaEESSPrecio")
        if not isinstance(entries, list):
            raise TankDataError("Unexpected response of the Spanish ministry")
        stations: list[Station] = []
        for raw in entries:
            if raw.get("Tipo Venta", "P") != "P":
                continue
            position = _located(
                raw.get("Latitud"), raw.get("Longitud (WGS84)"), _ES_BOX
            )
            if position is None:
                continue
            station = Station(
                id=str(raw.get("IDEESS")),
                name=raw.get("Rótulo") or str(raw.get("IDEESS")),
                brand=raw.get("Rótulo") or None,
                street=raw.get("Dirección"),
                postcode=raw.get("C.P."),
                city=raw.get("Municipio") or raw.get("Localidad"),
                lat=position[0],
                lon=position[1],
                is_open=True,
                open_24h=str(raw.get("Horario", "")).strip().upper() == "L-D: 24H",
            )
            for fuel, columns in _ES_FUELS.items():
                for column in columns:
                    price = _price(raw.get(column))
                    if price is not None:
                        station.prices[fuel] = price
                        station.price_since[fuel] = None
                        break
            if station.prices:
                stations.append(station)
        return stations

    async def _load_all(self, fuels: Collection[str]) -> list[Station]:
        text = await _get_text(self._session, ES_URL, timeout=BULK_TIMEOUT)
        try:
            body = await asyncio.to_thread(json.loads, text.lstrip("\ufeff"))
        except ValueError as err:
            raise TankDataError("Invalid response of the Spanish ministry") from err
        return await asyncio.to_thread(self.parse, body)

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self._via_fallback = False

    @property
    def attribution(self) -> str:
        text = super().attribution
        return f"{text} · Gasolina hoy (preciosgasolina.es)" if self._via_fallback else text

    @staticmethod
    def parse_nearby(bodies: dict[str, Any]) -> dict[str, Station]:
        """Stations of Gasolina hoy answers, one answer per fuel (cheapest first)."""
        stations: dict[str, Station] = {}
        for fuel, body in bodies.items():
            data = body.get("data") if isinstance(body, dict) else None
            rows = data.get("stations") if isinstance(data, dict) else None
            if not isinstance(rows, list):
                raise TankDataError("Unexpected response of Gasolina hoy")
            for raw in rows:
                position = _located(raw.get("lat"), raw.get("lng"), _ES_BOX)
                price = _price(raw.get("price"))
                if position is None or price is None:
                    continue
                sid = str(raw["id"])
                station = stations.get(sid)
                if station is None:
                    brand = (raw.get("brand") or {}).get("name")
                    station = stations[sid] = Station(
                        id=sid,
                        name=raw.get("name") or brand or sid,
                        brand=brand,
                        street=str(raw.get("address") or "").strip(" ,") or None,
                        postcode=raw.get("postal_code"),
                        city=(raw.get("municipality") or {}).get("name"),
                        lat=position[0],
                        lon=position[1],
                        is_open=True,
                        open_24h=bool(raw.get("is_24h")),
                        distance_km=_num(raw.get("distance_km")),
                    )
                station.prices[fuel] = price
                station.price_since[fuel] = raw.get("price_updated_at")
        return stations

    async def _around_fallback(
        self, fuels: Collection[str], lat: float, lon: float, radius_km: float
    ) -> dict[str, Station]:
        codes = {code: fuel for code, fuel in _ES_NEARBY_FUELS.items() if fuel in fuels}
        if not codes:
            return {}
        bodies = await asyncio.gather(
            *(
                _get_json(
                    self._session,
                    ES_NEARBY_URL,
                    {
                        "lat": f"{lat:.4f}",
                        "lng": f"{lon:.4f}",
                        "radius_km": str(min(radius_km, 50)),
                        "fuel": code,
                        "sort": "price",
                        "limit": "50",
                    },
                )
                for code in codes
            )
        )
        found = self.parse_nearby(dict(zip(codes.values(), bodies)))
        meta = bodies[0].get("meta") if isinstance(bodies[0], dict) else None
        self.source_date = (meta or {}).get("last_updated")
        return found

    async def _around(
        self, fuels: Collection[str], lat: float, lon: float, radius_km: float
    ) -> dict[str, Station]:
        try:
            found = await super()._around(fuels, lat, lon, radius_km)
        except TankeBilligerError as err:
            _LOGGER.debug("Spanish ministry not available, using Gasolina hoy: %s", err)
            found = await self._around_fallback(fuels, lat, lon, radius_km)
            self._via_fallback = True
        else:
            self._via_fallback = False
            self.source_date = None
        return found

    async def _lookup(
        self, fuels: Collection[str], ids: Collection[str]
    ) -> dict[str, Station]:
        try:
            return await super()._lookup(fuels, ids)
        except TankeBilligerError:
            return {}


class CroatiaClient(_BulkClient):
    """Croatia: Ministry of Economy price list; the feed swaps the lat and long fields."""

    country = Country(
        "HR",
        ("petrol95", "diesel", "lpg"),
        "Ministarstvo gospodarstva (mzoe-gor.hr)",
        "Cijene: Ministarstvo gospodarstva, mzoe-gor.hr",
    )

    @staticmethod
    def _hours(raw: Any) -> list[dict[str, Any]]:
        ranges = []
        for entry in raw or []:
            days = _HR_DAYS.get(entry.get("vrsta_dana_id"))
            start, end = entry.get("pocetak"), entry.get("kraj")
            if days and start and end:
                ranges.append({"days": list(days), "open": start[:5], "close": end[:5]})
        return ranges

    @staticmethod
    def _position(raw: dict[str, Any]) -> tuple[float, float] | None:
        box = (42.0, 47.0, 13.0, 20.0)
        # The feed's `long` holds the latitude; accept both orders.
        return _located(raw.get("long"), raw.get("lat"), box) or _located(
            raw.get("lat"), raw.get("long"), box
        )

    @classmethod
    def parse(cls, body: dict[str, Any]) -> list[Station]:
        stations_raw = body.get("postajas")
        if not isinstance(stations_raw, list):
            raise TankDataError("Unexpected response of mzoe-gor.hr")
        kinds = {
            g["id"]: g["vrsta_goriva_id"]
            for g in body.get("gorivos") or []
            if g.get("id") is not None
        }
        companies = {o["id"]: o.get("naziv") for o in body.get("obvezniks") or []}
        stations: list[Station] = []
        for raw in stations_raw:
            position = cls._position(raw)
            if position is None:
                continue
            station = Station(
                id=str(raw["id"]),
                name=raw.get("naziv") or str(raw["id"]),
                brand=companies.get(raw.get("obveznik_id")) or None,
                street=raw.get("adresa"),
                postcode=None,
                city=raw.get("mjesto"),
                lat=position[0],
                lon=position[1],
                is_open=True,
                opening_hours=cls._hours(raw.get("radnaVremena")),
            )
            for item in raw.get("cjenici") or []:
                fuel = _HR_KINDS.get(kinds.get(item.get("gorivo_id")))
                price = _price(item.get("cijena"))
                if fuel and price is not None:
                    # Several brand variants of one kind: the lowest price.
                    station.prices[fuel] = min(price, station.prices.get(fuel, price))
                    station.price_since[fuel] = None
            if station.prices:
                stations.append(station)
        return stations

    @staticmethod
    def last_modified(value: str | None) -> str | None:
        """ISO 8601 time (UTC) of an HTTP `Last-Modified` header."""
        try:
            stamp = parsedate_to_datetime(value or "")
        except (TypeError, ValueError):
            return None
        if stamp.tzinfo is None:
            stamp = stamp.replace(tzinfo=timezone.utc)
        return stamp.astimezone(timezone.utc).isoformat()

    async def _load_all(self, fuels: Collection[str]) -> list[Station]:
        body = await _get_json(self._session, HR_URL, timeout=BULK_TIMEOUT)
        # The feed has no dates of its own; the age of the file is all there is.
        try:
            async with self._session.head(HR_URL, timeout=REQUEST_TIMEOUT) as response:
                self.source_date = self.last_modified(response.headers.get("Last-Modified"))
        except (aiohttp.ClientError, TimeoutError):
            self.source_date = None
        return await asyncio.to_thread(self.parse, body)


class DenmarkClient(_BulkClient):
    """Denmark: the price APIs the chains must publish. Only chains that list coordinates.

    Q8/F24 and Circle K/INGO publish addresses but no coordinates, so they are not included.
    Go'on is added when a free API key is given.
    """

    country = Country(
        "DK",
        ("petrol95", "diesel", "diesel_premium"),
        "OK, Shell, OIL!",
        "Priser: OK, Shell, OIL! (brændstofprisbekendtgørelsen)",
        unit="DKK/L",
        decimals=2,
    )

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self._chain_last: dict[str, tuple[float, list[Station]]] = {}
        self._chain_down: set[str] = set()

    @property
    def attribution(self) -> str:
        text = self.country.attribution
        return f"{text} · Go'on" if self._api_key else text

    @staticmethod
    def _street(raw: dict[str, Any], number_key: str) -> str:
        return " ".join(str(p) for p in (raw.get("street"), raw.get(number_key)) if p)

    @classmethod
    def parse_ok(cls, body: Any) -> list[Station]:
        items = body.get("items") if isinstance(body, dict) else None
        if not isinstance(items, list):
            raise TankDataError("Unexpected response of OK")
        stations: list[Station] = []
        for raw in items:
            coords = raw.get("coordinates") or {}
            position = _located(coords.get("latitude"), coords.get("longitude"), _DK_BOX)
            if position is None:
                continue
            street = cls._street(raw, "house_number")
            station = Station(
                id=f"ok-{raw.get('facility_number')}",
                name=f"OK {street}".strip(),
                brand="OK",
                street=street or None,
                postcode=str(raw.get("postal_code") or "") or None,
                city=raw.get("city"),
                lat=position[0],
                lon=position[1],
                is_open=True,
            )
            since = re.sub(r"(\.\d{6})\d+", r"\1", str(raw.get("last_updated_time") or "")) or None
            for item in raw.get("prices") or []:
                fuel = _DK_OK.get(str(item.get("product_name", "")).strip())
                price = _price(item.get("price"))
                if fuel and price is not None:
                    station.prices[fuel] = price
                    station.price_since[fuel] = since
            if station.prices:
                stations.append(station)
        return stations

    @classmethod
    def _parse_keyed(
        cls, items: Any, prefix: str, fuels: dict[str, str], default_brand: str
    ) -> list[Station]:
        """Shell and Go'on share one record layout."""
        if not isinstance(items, list):
            raise TankDataError(f"Unexpected response of {default_brand}")
        stations: list[Station] = []
        for raw in items:
            coords = raw.get("coordinates") or {}
            position = _located(coords.get("latitude"), coords.get("longitude"), _DK_BOX)
            if position is None:
                continue
            street = cls._street(raw, "houseNumber")
            brand = raw.get("brand") or default_brand
            station = Station(
                id=f"{prefix}-{raw.get('stationId')}",
                name=f"{brand} {street}".strip(),
                brand=brand,
                street=street or None,
                postcode=str(raw.get("postalCode") or "") or None,
                city=raw.get("city"),
                lat=position[0],
                lon=position[1],
                is_open=True,
            )
            for item in raw.get("prices") or []:
                fuel = fuels.get(str(item.get("productName", "")).strip())
                price = _price(item.get("price"))
                if fuel and price is not None:
                    station.prices[fuel] = price
                    station.price_since[fuel] = _local_iso(
                        str(item.get("lastUpdated") or "").split(".")[0],
                        "%Y-%m-%dT%H:%M:%S",
                        "Europe/Copenhagen",
                    )
            if station.prices:
                stations.append(station)
        return stations

    @classmethod
    def parse_shell(cls, body: Any) -> list[Station]:
        return cls._parse_keyed(body, "shell", _DK_SHELL, "Shell")

    @classmethod
    def parse_goon(cls, body: Any) -> list[Station]:
        items = body.get("stations") if isinstance(body, dict) else None
        return cls._parse_keyed(items, "goon", _DK_GOON, "Go'on")

    @staticmethod
    def _gps(text: Any) -> tuple[float, float] | None:
        """OIL! writes positions as `55.2739 N, 9.9074 E`."""
        found: dict[str, float] = {}
        for part in str(text or "").split(","):
            tokens = part.split()
            value = _num(tokens[0]) if len(tokens) == 2 else None
            if value is not None:
                found[tokens[1].upper()] = -value if tokens[1].upper() in ("S", "W") else value
        lat = found.get("N", found.get("S"))
        lon = found.get("E", found.get("W"))
        return _located(lat, lon, _DK_BOX)

    @classmethod
    def parse_oil(cls, bodies: dict[str, Any]) -> list[Station]:
        """OIL! answers one fuel type per request: `{fuelType: payload}`."""
        stations: dict[str, Station] = {}
        for fuel_type, body in bodies.items():
            if not isinstance(body, list):
                raise TankDataError("Unexpected response of OIL!")
            fuel = _DK_OIL[fuel_type]
            for raw in body:
                position = cls._gps(raw.get("gps"))
                price = _price(raw.get(fuel_type))
                if position is None or price is None:
                    continue
                sid = f"oil-{raw.get('station_id')}"
                station = stations.get(sid)
                if station is None:
                    street, _, town = str(raw.get("address") or "").rpartition(",")
                    postcode, _, city = town.strip().partition(" ")
                    station = stations[sid] = Station(
                        id=sid,
                        name=raw.get("station_name") or "OIL!",
                        brand="OIL!",
                        street=street.strip() or None,
                        postcode=postcode or None,
                        city=city or None,
                        lat=position[0],
                        lon=position[1],
                        is_open=True,
                    )
                station.prices[fuel] = price
                station.price_since[fuel] = _local_iso(
                    raw.get("updated"), "%Y-%m-%d %H:%M:%S", "Europe/Copenhagen"
                )
        return list(stations.values())

    async def _oil(self) -> list[Station]:
        bodies = {
            fuel_type: await _get_json(self._session, DK_OIL_URL, {"fuelType": fuel_type})
            for fuel_type in _DK_OIL
        }
        return await asyncio.to_thread(self.parse_oil, bodies)

    async def _ok(self) -> list[Station]:
        body = await _get_json(self._session, DK_OK_URL, timeout=BULK_TIMEOUT)
        return await asyncio.to_thread(self.parse_ok, body)

    async def _shell(self) -> list[Station]:
        body = await _get_json(self._session, DK_SHELL_URL)
        return await asyncio.to_thread(self.parse_shell, body)

    async def _goon(self) -> list[Station]:
        assert self._api_key is not None
        return await async_fetch_goon(self._session, self._api_key)

    async def _load_all(self, fuels: Collection[str]) -> list[Station]:
        jobs = {"OK": self._ok(), "Shell": self._shell(), "OIL!": self._oil()}
        if self._api_key:
            jobs["Go'on"] = self._goon()
        results = await asyncio.gather(*jobs.values(), return_exceptions=True)
        stations: list[Station] = []
        errors: list[Exception] = []
        for name, result in zip(jobs, results, strict=True):
            if isinstance(result, BaseException):
                if not isinstance(result, Exception):
                    raise result
                errors.append(result)
                last = self._chain_last.get(name)
                kept = last[1] if last and time.monotonic() - last[0] < STALE_MAX else []
                level = logging.DEBUG if name in self._chain_down else logging.WARNING
                self._chain_down.add(name)
                _LOGGER.log(
                    level,
                    "Danish chain %s not available (%s): %s",
                    name,
                    "showing last data" if kept else "skipped",
                    result,
                )
                stations.extend(kept)
                continue
            if name in self._chain_down:
                _LOGGER.info("Danish chain %s is available again", name)
                self._chain_down.discard(name)
            self._chain_last[name] = (time.monotonic(), result)
            stations.extend(result)
        if not stations and errors:
            raise errors[0]
        return stations


_GOON_CACHE: dict[str, tuple[float, list[Station]]] = {}


async def async_fetch_goon(session: aiohttp.ClientSession, api_key: str) -> list[Station]:
    """Go'on stations; the key allows one request per 30 s, so answers are shared for a while."""
    cached = _GOON_CACHE.get(api_key)
    if cached and time.monotonic() - cached[0] < BULK_TTL:
        return cached[1]
    body = await _get_json(
        session, DK_GOON_URL, headers={"Authorization": f"Bearer {api_key}"}
    )
    stations = await asyncio.to_thread(DenmarkClient.parse_goon, body)
    _GOON_CACHE[api_key] = (time.monotonic(), stations)
    return stations


# Countries whose clients accept an optional free API key (options flow).
KEYED_COUNTRIES = frozenset({"DK"})

COUNTRY_CLIENTS: dict[str, type[CountryClient]] = {
    client.country.code: client
    for client in (
        FranceClient,
        AustriaClient,
        ItalyClient,
        PortugalClient,
        SpainClient,
        CroatiaClient,
        DenmarkClient,
    )
}


# Rough bounding boxes (lat min/max, lon min/max) of the countries with a source,
# Germany included. They overlap at borders; the source that has stations decides.
COUNTRY_BOXES: dict[str, tuple[float, float, float, float]] = {
    "DE": (47.2, 55.1, 5.8, 15.1),
    "AT": (46.3, 49.1, 9.5, 17.2),
    "FR": (41.3, 51.2, -5.2, 9.7),
    "IT": (35.4, 47.1, 6.6, 18.6),
    "PT": (36.9, 42.2, -9.6, -6.1),
    "ES": (35.9, 43.9, -9.4, 4.4),
    "HR": (42.3, 46.6, 13.4, 19.5),
    "DK": (54.4, 57.9, 7.7, 15.3),
}


def candidate_countries(lat: float, lon: float) -> list[str]:
    """Countries whose box contains the point, the one with the nearest centre first."""

    def centre_distance(box: tuple[float, float, float, float]) -> float:
        return ((box[0] + box[1]) / 2 - lat) ** 2 + ((box[2] + box[3]) / 2 - lon) ** 2

    inside = [
        (centre_distance(box), code)
        for code, box in COUNTRY_BOXES.items()
        if box[0] <= lat <= box[1] and box[2] <= lon <= box[3]
    ]
    return [code for _, code in sorted(inside)]


def create_country_client(
    session: aiohttp.ClientSession,
    code: str,
    latitude: float,
    longitude: float,
    radius_km: float,
    api_key: str | None = None,
) -> CountryClient:
    return COUNTRY_CLIENTS[code](session, latitude, longitude, radius_km, api_key)
