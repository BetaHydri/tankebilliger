"""Base entities for TankeBilliger."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .api import Station
from .const import DOMAIN, station_device_id
from .coordinator import TankeBilligerCoordinator

# via_device_id exists since HA 2026.8, via_device stops working in 2027.8
_HAS_VIA_DEVICE_ID = "via_device_id" in DeviceInfo.__annotations__


class TankeBilligerEntity(CoordinatorEntity[TankeBilligerCoordinator]):
    _attr_has_entity_name = True

    def __init__(self, coordinator: TankeBilligerCoordinator) -> None:
        super().__init__(coordinator)
        self._attr_attribution = coordinator.client.attribution


class TankeBilligerAreaEntity(TankeBilligerEntity):
    """Entity of the search area / city device."""

    def __init__(self, coordinator: TankeBilligerCoordinator) -> None:
        super().__init__(coordinator)
        entry = coordinator.config_entry
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry.title,
            manufacturer=coordinator.client.provider_name,
            entry_type=DeviceEntryType.SERVICE,
        )


class TankeBilligerStationEntity(TankeBilligerEntity):
    """Entity of a tracked station device."""

    def __init__(self, coordinator: TankeBilligerCoordinator, station_id: str) -> None:
        super().__init__(coordinator)
        self.station_id = station_id
        entry = coordinator.config_entry
        station = self.station
        parent = (
            {"via_device_id": coordinator.area_device_id}
            if _HAS_VIA_DEVICE_ID
            else {"via_device": (DOMAIN, entry.entry_id)}
        )
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, station_device_id(entry.entry_id, station_id))},
            name=station.name if station else station_id,
            manufacturer=station.brand if station else None,
            model="Tankstelle",
            **parent,
        )

    @property
    def station(self) -> Station | None:
        return self.coordinator.data.stations.get(self.station_id)

    @property
    def available(self) -> bool:
        return super().available and self.station is not None
