"""Map markers (geo_location) for the cheapest and the tracked stations."""

from __future__ import annotations

from typing import Any

from homeassistant.components.geo_location import GeolocationEvent
from homeassistant.const import UnitOfLength
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .api import FUEL_LABELS, Station
from .const import DOMAIN, MARKER_URL
from .coordinator import TankeBilligerConfigEntry, TankeBilligerCoordinator
from .entity import TankeBilligerEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: TankeBilligerConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data
    entities: dict[tuple[str, str], StationGeoLocation] = {}

    @callback
    def _sync() -> None:
        wanted = {
            (station.id, fuel)
            for fuel in coordinator.map_fuels
            for station in coordinator.data.map_stations(
                fuel, coordinator.map_stations, coordinator.tracked
            )
        }
        for key in [k for k in entities if k not in wanted]:
            entity = entities.pop(key)
            # A marker the user disabled in the registry was never added.
            if entity.hass is not None:
                entry.async_create_task(hass, entity.async_remove())
        new = [
            StationGeoLocation(coordinator, station_id, fuel)
            for station_id, fuel in wanted
            if (station_id, fuel) not in entities
        ]
        if new:
            entities.update({(e.station_id, e.fuel): e for e in new})
            async_add_entities(new)

    _sync()
    entry.async_on_unload(coordinator.async_add_listener(_sync))


class StationGeoLocation(TankeBilligerEntity, GeolocationEvent):
    """A station as marker on the map for one fuel type; the picture is a price badge."""

    _attr_icon = "mdi:gas-station"
    _attr_source = DOMAIN
    _attr_unit_of_measurement = UnitOfLength.KILOMETERS
    _attr_should_poll = False

    def __init__(
        self, coordinator: TankeBilligerCoordinator, station_id: str, fuel: str
    ) -> None:
        super().__init__(coordinator)
        self.station_id = station_id
        self.fuel = fuel
        self._attr_unique_id = (
            f"{coordinator.config_entry.entry_id}_{station_id}_{fuel}_marker"
        )
        station = self.station
        name = station.name if station else station_id
        self._attr_name = f"{name} {FUEL_LABELS[fuel]}"

    @property
    def station(self) -> Station | None:
        return self.coordinator.data.find_station(self.station_id)

    @property
    def available(self) -> bool:
        station = self.station
        return (
            super().available
            and station is not None
            and station.lat is not None
            and self.fuel in station.prices
        )

    @property
    def latitude(self) -> float | None:
        station = self.station
        return station.lat if station else None

    @property
    def longitude(self) -> float | None:
        station = self.station
        return station.lon if station else None

    @property
    def distance(self) -> float | None:
        station = self.station
        return station.distance_km if station else None

    @property
    def entity_picture(self) -> str | None:
        station = self.station
        if station is None or self.fuel not in station.prices:
            return None
        return f"{MARKER_URL}/{self.fuel}/{round(station.prices[self.fuel] * 1000)}.svg"

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        station = self.station
        if station is None:
            return None
        return {
            "station": station.name,
            "station_id": station.id,
            "brand": station.brand,
            "address": station.address,
            "is_open": station.is_open,
            "fuel": self.fuel,
            "price": station.prices.get(self.fuel),
            "price_since": station.price_since.get(self.fuel),
            **station.prices,
        }
