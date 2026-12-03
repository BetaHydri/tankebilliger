"""Data update coordinator for TankeBilliger."""

from __future__ import annotations

from datetime import timedelta
import logging
from typing import Protocol

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import TankData, TankeBilligerError, TankRateLimitError
from .const import (
    CONF_FUELS,
    CONF_MAP_STATIONS,
    CONF_SCAN_INTERVAL,
    CONF_STATIONS,
    DEFAULT_MAP_STATIONS,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    FUELS,
)

_LOGGER = logging.getLogger(__name__)

type TankeBilligerConfigEntry = ConfigEntry[TankeBilligerCoordinator]


class TankClient(Protocol):
    provider: str
    provider_name: str
    attribution: str

    async def async_fetch(self, fuels: list[str], tracked: list[str]) -> TankData: ...


class TankeBilligerCoordinator(DataUpdateCoordinator[TankData]):
    config_entry: TankeBilligerConfigEntry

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

    @property
    def marker_fuel(self) -> str:
        """Fuel whose price is drawn on the map marker."""
        return next((f for f in FUELS if f in self.fuels), FUELS[0])

    async def _async_update_data(self) -> TankData:
        try:
            return await self.client.async_fetch(self.fuels, self.tracked)
        except TankRateLimitError as err:
            raise UpdateFailed("Rate limit exceeded, retrying at next interval") from err
        except TankeBilligerError as err:
            raise UpdateFailed(str(err)) from err
