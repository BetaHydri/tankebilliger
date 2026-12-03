"""Map markers (geo_location) for the cheapest and the tracked stations."""

from __future__ import annotations

from typing import Any

from homeassistant.components.geo_location import GeoLocationEntity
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
    entities: dict[str, StationGeoLocation] = {}

    @callback
    def _sync() -> None:
        wanted = {
            s.id
            for s in coordinator.data.map_stations(
                coordinator.marker_fuel, coordinator.map_stations, coordinator.tracked
            )
        }
        for station_id in [sid for sid in entities if sid not in wanted]:
            entry.async_create_task(hass, entities.pop(station_id).async_remove())
        new = [
            StationGeoLocation(coordinator, sid) for sid in wanted if sid not in entities
        ]
        if new:
            entities.update({e.station_id: e for e in new})
            async_add_entities(new)

    _sync()
    entry.async_on_unload(coordinator.async_add_listener(_sync))


class StationGeoLocation(TankeBilligerEntity, GeoLocationEntity):
    """A station as marker on the map; the picture is a price badge."""

    _attr_icon = "mdi:gas-station"
    _attr_unit_of_measurement = UnitOfLength.KILOMETERS
    _attr_should_poll = False

    def __init__(self, coordinator: TankeBilligerCoordinator, station_id: str) -> None:
        super().__init__(coordinator)
        self.station_id = station_id
        station = self.station
        self._attr_name = station.name if station else station_id

    @property
    def station(self) -> Station | None:
        return self.coordinator.data.stations.get(self.station_id)

    @property
    def available(self) -> bool:
        station = self.station
        return super().available and station is not None and station.lat is not None

    @property
    def source(self) -> str:
        return DOMAIN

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
        fuel = self.coordinator.marker_fuel
        if station is None or fuel not in station.prices:
            return None
        return f"{MARKER_URL}/{fuel}/{round(station.prices[fuel] * 1000)}.svg"

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        station = self.station
        if station is None:
            return None
        fuel = self.coordinator.marker_fuel
        attributes: dict[str, Any] = {
            "station_id": station.id,
            "brand": station.brand,
            "address": station.address,
            "is_open": station.is_open,
            "marker_fuel": FUEL_LABELS[fuel],
            "price": station.prices.get(fuel),
            "price_since": station.price_since.get(fuel),
        }
        attributes.update(station.prices)
        return attributes
