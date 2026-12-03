"""Binary sensors for TankeBilliger."""

from __future__ import annotations

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import TankeBilligerConfigEntry, TankeBilligerCoordinator
from .entity import TankeBilligerStationEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: TankeBilligerConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data
    async_add_entities(
        StationOpenSensor(coordinator, station_id) for station_id in coordinator.tracked
    )


class StationOpenSensor(TankeBilligerStationEntity, BinarySensorEntity):
    _attr_translation_key = "station_open"
    _attr_icon = "mdi:store-clock"

    def __init__(self, coordinator: TankeBilligerCoordinator, station_id: str) -> None:
        super().__init__(coordinator, station_id)
        self._attr_unique_id = f"{coordinator.config_entry.entry_id}_{station_id}_open"

    @property
    def is_on(self) -> bool | None:
        station = self.station
        return station.is_open if station else None
