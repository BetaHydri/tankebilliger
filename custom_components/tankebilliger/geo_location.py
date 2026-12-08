"""Map markers (geo_location) for the cheapest and the tracked stations."""

from __future__ import annotations

from typing import Any

from homeassistant.components.geo_location import GeolocationEvent
from homeassistant.const import UnitOfLength
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .api import FUEL_LABELS, Charger, Station
from .const import CHARGER_MARKER_URL, CHARGER_MARKERS, DOMAIN, MARKER_URL
from .coordinator import TankeBilligerConfigEntry, TankeBilligerCoordinator
from .entity import TankeBilligerEntity
from .sensor import charger_attributes


async def async_setup_entry(
    hass: HomeAssistant,
    entry: TankeBilligerConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data
    entities: dict[tuple[str, str], StationGeoLocation] = {}
    chargers: dict[str, ChargerGeoLocation] = {}
    registry = er.async_get(hass)
    cleaned = False

    @callback
    def _forget(entity: GeolocationEvent) -> None:
        # Removing the registry entry also removes the entity, so no "not provided" leftovers remain.
        if entity.hass is not None and entity.entity_id:
            registry.async_remove(entity.entity_id)

    @callback
    def _clean_leftovers() -> None:
        """Markers of earlier runs that are no longer wanted; markers the user disabled stay."""
        live = {e.unique_id for e in (*entities.values(), *chargers.values())}
        for reg in er.async_entries_for_config_entry(registry, entry.entry_id):
            if (
                reg.domain == "geo_location"
                and reg.unique_id not in live
                and not reg.disabled_by
            ):
                registry.async_remove(reg.entity_id)

    @callback
    def _sync() -> None:
        nonlocal cleaned
        wanted_chargers = (
            {c.id for c in coordinator.data.nearest_chargers(CHARGER_MARKERS)}
            if coordinator.chargers_enabled
            else set()
        )
        for charger_id in [k for k in chargers if k not in wanted_chargers]:
            _forget(chargers.pop(charger_id))
        new_chargers = [
            ChargerGeoLocation(coordinator, charger_id)
            for charger_id in wanted_chargers
            if charger_id not in chargers
        ]
        if new_chargers:
            chargers.update({e.charger_id: e for e in new_chargers})
            async_add_entities(new_chargers)

        wanted = {
            (station.id, fuel)
            for fuel in coordinator.map_fuels
            for station in coordinator.data.map_stations(
                fuel, coordinator.map_stations, coordinator.tracked
            )
        }
        for key in [k for k in entities if k not in wanted]:
            _forget(entities.pop(key))
        new = [
            StationGeoLocation(coordinator, station_id, fuel)
            for station_id, fuel in wanted
            if (station_id, fuel) not in entities
        ]
        if new:
            entities.update({(e.station_id, e.fuel): e for e in new})
            async_add_entities(new)
        # Once the nearby markers are known, drop the markers left over from earlier runs.
        if not cleaned and (
            not coordinator.nearby_tracker or coordinator.nearby_origin is not None
        ):
            cleaned = True
            _clean_leftovers()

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
            "open_24h": station.open_24h,
            "opening_hours": station.opening_hours,
            "fuel": self.fuel,
            "price": station.prices.get(self.fuel),
            "price_since": station.price_since.get(self.fuel),
            **station.prices,
        }


class ChargerGeoLocation(TankeBilligerEntity, GeolocationEvent):
    """A charging site around the tracker; the picture is a power badge."""

    _attr_icon = "mdi:ev-station"
    _attr_source = DOMAIN
    _attr_unit_of_measurement = UnitOfLength.KILOMETERS
    _attr_should_poll = False

    def __init__(self, coordinator: TankeBilligerCoordinator, charger_id: str) -> None:
        super().__init__(coordinator)
        self.charger_id = charger_id
        self._attr_attribution = coordinator.charger_attribution
        self._attr_unique_id = (
            f"{coordinator.config_entry.entry_id}_{charger_id}_charger_marker"
        )
        charger = self.charger
        self._attr_name = charger.name if charger else f"OCM-{charger_id}"

    @property
    def charger(self) -> Charger | None:
        return self.coordinator.data.chargers.get(self.charger_id)

    @property
    def available(self) -> bool:
        return super().available and self.charger is not None

    @property
    def latitude(self) -> float | None:
        charger = self.charger
        return charger.lat if charger else None

    @property
    def longitude(self) -> float | None:
        charger = self.charger
        return charger.lon if charger else None

    @property
    def distance(self) -> float | None:
        charger = self.charger
        return charger.distance_km if charger else None

    @property
    def entity_picture(self) -> str | None:
        charger = self.charger
        if charger is None:
            return None
        return f"{CHARGER_MARKER_URL}/{round(charger.max_power_kw or 0)}.svg"

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        charger = self.charger
        if charger is None:
            return None
        return {"charger": True, **charger_attributes(charger)}
