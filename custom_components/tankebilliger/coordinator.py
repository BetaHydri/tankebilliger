"""Data update coordinator for TankeBilliger."""

from __future__ import annotations

from collections.abc import Collection
from dataclasses import replace
from datetime import datetime, timedelta
import logging
import time
from typing import Protocol

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import ATTR_LATITUDE, ATTR_LONGITUDE, STATE_HOME
from homeassistant.core import CALLBACK_TYPE, Event, EventStateChangedData, HomeAssistant, callback
from homeassistant.helpers.event import async_call_later, async_track_state_change_event
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import (
    Charger,
    ChargerClient,
    Station,
    TankData,
    TankeBilligerError,
    TankRateLimitError,
    haversine_km,
)
from .const import (
    CONF_API_KEY,
    CONF_FUELS,
    CONF_MAP_STATIONS,
    CONF_NEARBY_RADIUS,
    CONF_NEARBY_TRACKER,
    CONF_NOBIL_KEY,
    CONF_OCM_KEY,
    CONF_SCAN_INTERVAL,
    CONF_SHOW_CHARGERS,
    CONF_STATIONS,
    CONF_TANKERKOENIG_KEY,
    CONF_TANKPULS_KEY,
    CONF_TRAVEL_FUELS,
    DEFAULT_MAP_STATIONS,
    DEFAULT_NEARBY_RADIUS,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    FUELS,
    NEARBY_MAX_RETRIES,
    NEARBY_MIN_INTERVAL,
    NEARBY_MOVE_KM,
    NEARBY_RETRY_SECONDS,
    NEARBY_SETTLE_SECONDS,
    PRICE_UNIT,
)
from .roaming import Roamer

_LOGGER = logging.getLogger(__name__)

type TankeBilligerConfigEntry = ConfigEntry[TankeBilligerCoordinator]


class TankClient(Protocol):
    provider: str
    provider_name: str
    attribution: str

    async def async_fetch(self, fuels: list[str], tracked: list[str]) -> TankData: ...

    async def async_fetch_nearby(
        self,
        fuels: Collection[str],
        lat: float,
        lon: float,
        radius_km: float,
        area: TankData,
    ) -> dict[str, Station]: ...


class TankeBilligerCoordinator(DataUpdateCoordinator[TankData]):
    config_entry: TankeBilligerConfigEntry
    area_device_id: str

    def __init__(
        self, hass: HomeAssistant, entry: TankeBilligerConfigEntry, client: TankClient
    ) -> None:
        interval = entry.options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=f"{DOMAIN}_{entry.entry_id}",
            update_interval=timedelta(minutes=interval),
        )
        self.client = client
        self.fuels: list[str] = list(entry.options.get(CONF_FUELS, FUELS))
        self.tracked: list[str] = list(entry.options.get(CONF_STATIONS, []))
        self.map_stations: int = int(
            entry.options.get(CONF_MAP_STATIONS, DEFAULT_MAP_STATIONS)
        )
        self.nearby_tracker: str | None = entry.options.get(CONF_NEARBY_TRACKER) or None
        self.nearby_radius: float = float(
            entry.options.get(CONF_NEARBY_RADIUS, DEFAULT_NEARBY_RADIUS)
        )
        # Fuels that are only looked for abroad, e.g. HVO or premium diesel.
        self.travel_fuels: list[str] = list(entry.options.get(CONF_TRAVEL_FUELS, []))
        self.nearby_origin: tuple[float, float] | None = None
        self.nearby_country: str | None = None
        self.nearby_source_date: str | None = None
        self.nearby_unit: str = getattr(client, "price_unit", PRICE_UNIT)
        self.nearby_decimals: int = getattr(client, "price_decimals", 3)
        self._roamer = Roamer(
            async_get_clientsession(hass),
            client,
            (hass.config.latitude, hass.config.longitude),
            DEFAULT_NEARBY_RADIUS,
            entry.options.get(CONF_API_KEY),
            tankpuls_key=entry.options.get(CONF_TANKPULS_KEY),
            tankerkoenig_key=entry.options.get(CONF_TANKERKOENIG_KEY),
        )
        self._nearby: dict[str, Station] = {}
        self._chargers: dict[str, Charger] = {}
        # Charging sites are optional; OpenStreetMap needs no key, Open Charge Map and NOBIL add data with one.
        key = str(entry.options.get(CONF_OCM_KEY) or "").strip()
        nobil_key = str(entry.options.get(CONF_NOBIL_KEY) or "").strip()
        self._charger_client: ChargerClient | None = (
            ChargerClient(async_get_clientsession(hass), key or None, nobil_key or None)
            if self.nearby_tracker and entry.options.get(CONF_SHOW_CHARGERS)
            else None
        )
        self._nearby_fetched = 0.0
        self._nearby_timer: CALLBACK_TYPE | None = None
        self._nearby_retries = 0
        self._settle_timer: CALLBACK_TYPE | None = None

    @property
    def chargers_enabled(self) -> bool:
        return self._charger_client is not None

    @property
    def charger_attribution(self) -> str | None:
        return self._charger_client.attribution if self._charger_client else None

    @property
    def home_country(self) -> str:
        return self._roamer.home_country

    @property
    def nearby_fuels(self) -> list[str]:
        """Fuel types of the nearby search, in canonical order."""
        extra = self.travel_fuels if self.nearby_tracker else []
        return [f for f in FUELS if f in self.fuels or f in extra]

    @property
    def map_fuels(self) -> list[str]:
        """Fuel types that get map markers, in canonical order."""
        return self.nearby_fuels

    async def _async_update_data(self) -> TankData:
        try:
            data = await self.client.async_fetch(self.fuels, self.tracked)
        except TankRateLimitError as err:
            raise UpdateFailed("Rate limit exceeded, retrying at next interval") from err
        except TankeBilligerError as err:
            raise UpdateFailed(str(err)) from err
        except (KeyError, TypeError, ValueError, AttributeError, IndexError) as err:
            raise UpdateFailed(f"Unreadable data from the source: {err!r}") from err
        # Remembered across reloads so the options still list station names meanwhile.
        self.hass.data.setdefault(DOMAIN, {}).setdefault("stations", {})[
            self.config_entry.entry_id
        ] = data.stations
        if self.nearby_tracker:
            # Setup must not wait for the slow nearby and charging lookups.
            if self.data is not None:
                await self._async_load_nearby(data)
            data.nearby = self._nearby
            data.chargers = self._chargers
        return data

    def tracker_position(self) -> tuple[float, float] | None:
        """Coordinates of the configured tracker, or None while they are unknown."""
        if not self.nearby_tracker:
            return None
        state = self.hass.states.get(self.nearby_tracker)
        if state is None:
            return None
        lat = state.attributes.get(ATTR_LATITUDE)
        lon = state.attributes.get(ATTR_LONGITUDE)
        if lat is None or lon is None:
            # Trackers that only report a zone (router based) are at home.
            if state.state == STATE_HOME:
                return self.hass.config.latitude, self.hass.config.longitude
            return None
        # Only about 100 m precise coordinates leave Home Assistant.
        try:
            return round(float(lat), 3), round(float(lon), 3)
        except (TypeError, ValueError):
            return None

    async def _async_load_nearby(self, area: TankData, settled: bool = False) -> bool:
        """Stations and charging sites around the tracker; failures keep the last result.

        Returns False when nothing could be looked up (no position yet, or all sources failed).
        """
        position = self.tracker_position()
        if position is None:
            return False
        updated = False
        try:
            result = await self._roamer.async_fetch_nearby(
                self.nearby_fuels, *position, self.nearby_radius, area, settled
            )
            self._nearby = result.stations
            self.nearby_country = result.country
            self.nearby_source_date = result.source_date
            if result.country is not None:
                self.nearby_unit = result.unit
                self.nearby_decimals = result.decimals
            updated = True
        except Exception as err:  # noqa: BLE001 - optional data must not break the update
            _LOGGER.debug("Nearby stations not updated: %s", err)
        if self._charger_client is not None:
            try:
                self._chargers = await self._charger_client.async_fetch(
                    *position, self.nearby_radius
                )
                updated = True
            except Exception as err:  # noqa: BLE001 - optional data must not break the update
                _LOGGER.debug("Charging sites not updated: %s", err)
        if updated:
            self.nearby_origin = position
            self._nearby_fetched = time.monotonic()
        return updated

    @callback
    def async_track_tracker(self) -> CALLBACK_TYPE:
        """Refresh the nearby stations when the tracker moved; returns the unsubscribe."""
        assert self.nearby_tracker is not None
        unsubscribe = async_track_state_change_event(
            self.hass, [self.nearby_tracker], self._tracker_changed
        )

        @callback
        def _stop() -> None:
            unsubscribe()
            self._cancel_nearby_timer()
            self._cancel_settle_timer()

        return _stop

    def _cancel_nearby_timer(self) -> None:
        if self._nearby_timer is not None:
            self._nearby_timer()
            self._nearby_timer = None

    def _cancel_settle_timer(self) -> None:
        if self._settle_timer is not None:
            self._settle_timer()
            self._settle_timer = None

    @callback
    def _tracker_changed(self, event: Event[EventStateChangedData]) -> None:
        position = self.tracker_position()
        if position is None or self.data is None:
            return
        origin = self.nearby_origin
        if origin is not None and haversine_km(*origin, *position) < NEARBY_MOVE_KM:
            return
        # A moving car must not hammer the API: at most one lookup per interval.
        wait = NEARBY_MIN_INTERVAL - (time.monotonic() - self._nearby_fetched)
        self._cancel_nearby_timer()
        if wait <= 0:
            self.config_entry.async_create_task(self.hass, self._async_refresh_nearby())
        else:
            self._nearby_timer = async_call_later(
                self.hass, wait, self._async_refresh_nearby
            )
        # Quiet for a while after moving means stopped: look once more with fresh extra fuels.
        self._cancel_settle_timer()
        self._settle_timer = async_call_later(
            self.hass, NEARBY_SETTLE_SECONDS, self._async_refresh_settled
        )

    async def _async_refresh_settled(self, _now: datetime | None = None) -> None:
        self._settle_timer = None
        await self._async_refresh_nearby(settled=True)

    async def _async_refresh_nearby(
        self, _now: datetime | None = None, settled: bool = False
    ) -> None:
        self._nearby_timer = None
        if self.data is None:
            return
        done = await self._async_load_nearby(self.data, settled)
        self.async_set_updated_data(
            replace(self.data, nearby=self._nearby, chargers=self._chargers)
        )
        # Right after a start the tracker often has no position yet: ask again until it has.
        if done:
            self._nearby_retries = 0
        elif self.nearby_origin is None and self._nearby_retries < NEARBY_MAX_RETRIES:
            self._nearby_retries += 1
            self._nearby_timer = async_call_later(
                self.hass, NEARBY_RETRY_SECONDS, self._async_refresh_nearby
            )

    async def async_load_nearby_in_background(self) -> None:
        """First nearby and charging lookup after the setup, without delaying it."""
        await self._async_refresh_nearby()
