"""Sensors for TankeBilliger."""

from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import SensorEntity, SensorStateClass
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .api import Charger, Station
from .const import CHARGER_LIST_SIZE, FUEL_LABELS, NEARBY_LIST_SIZE, PRICE_UNIT
from .coordinator import TankeBilligerConfigEntry, TankeBilligerCoordinator
from .entity import TankeBilligerAreaEntity, TankeBilligerStationEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: TankeBilligerConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data
    entities: list[SensorEntity] = [OpenStationsSensor(coordinator)]
    if coordinator.chargers_enabled:
        entities.append(NearbyChargersSensor(coordinator))
    for fuel in coordinator.fuels:
        entities.append(CheapestPriceSensor(coordinator, fuel))
        entities.append(AveragePriceSensor(coordinator, fuel))
    if coordinator.nearby_tracker:
        for fuel in coordinator.nearby_fuels:
            entities.append(NearbyCheapestPriceSensor(coordinator, fuel))
    for station_id in coordinator.tracked:
        for fuel in coordinator.fuels:
            entities.append(StationPriceSensor(coordinator, station_id, fuel))
    async_add_entities(entities)


class _PriceMixin:
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_icon = "mdi:gas-station"

    @property
    def native_unit_of_measurement(self) -> str:
        return getattr(self.coordinator.client, "price_unit", PRICE_UNIT)

    @property
    def suggested_display_precision(self) -> int:
        return getattr(self.coordinator.client, "price_decimals", 3)


class CheapestPriceSensor(_PriceMixin, TankeBilligerAreaEntity, SensorEntity):
    _attr_translation_key = "cheapest_price"

    def __init__(self, coordinator: TankeBilligerCoordinator, fuel: str) -> None:
        super().__init__(coordinator)
        self._fuel = fuel
        self._attr_translation_placeholders = {"fuel": FUEL_LABELS[fuel]}
        self._attr_unique_id = f"{coordinator.config_entry.entry_id}_cheapest_{fuel}"

    @property
    def native_value(self) -> float | None:
        summary = self.coordinator.data.summary(self._fuel)
        return summary.minimum if summary else None

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        summary = self.coordinator.data.summary(self._fuel)
        if summary is None:
            return None
        station = summary.cheapest
        return {
            "fuel": self._fuel,
            "station": station.name,
            "brand": station.brand,
            "address": station.address,
            "distance_km": station.distance_km,
            "station_id": station.id,
            "station_latitude": station.lat,
            "station_longitude": station.lon,
            "open_24h": station.open_24h,
            "opening_hours": station.opening_hours,
            "price_since": station.price_since.get(self._fuel),
            "average": summary.average,
            "median": summary.median,
            "stations": summary.count,
            "source_date": getattr(self.coordinator.client, "source_date", None),
        }


class AveragePriceSensor(_PriceMixin, TankeBilligerAreaEntity, SensorEntity):
    _attr_translation_key = "average_price"

    def __init__(self, coordinator: TankeBilligerCoordinator, fuel: str) -> None:
        super().__init__(coordinator)
        self._fuel = fuel
        self._attr_translation_placeholders = {"fuel": FUEL_LABELS[fuel]}
        self._attr_unique_id = f"{coordinator.config_entry.entry_id}_average_{fuel}"

    @property
    def native_value(self) -> float | None:
        summary = self.coordinator.data.summary(self._fuel)
        return summary.average if summary else None

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        summary = self.coordinator.data.summary(self._fuel)
        if summary is None:
            return None
        return {"fuel": self._fuel, "median": summary.median, "stations": summary.count}


def _station_attributes(station: Station, fuel: str) -> dict[str, Any]:
    return {
        "station": station.name,
        "brand": station.brand,
        "address": station.address,
        "distance_km": station.distance_km,
        "station_id": station.id,
        "latitude": station.lat,
        "longitude": station.lon,
        "is_open": station.is_open,
        "open_24h": station.open_24h,
        "opening_hours": station.opening_hours,
        "price": station.prices.get(fuel),
        "price_since": station.price_since.get(fuel),
    }


class NearbyCheapestPriceSensor(_PriceMixin, TankeBilligerAreaEntity, SensorEntity):
    """Cheapest open station within the radius around the configured tracker."""

    _attr_translation_key = "nearby_cheapest_price"
    # The unit follows the country (EUR, DKK), so no long-term statistics.
    _attr_state_class = None

    @property
    def native_unit_of_measurement(self) -> str:
        return self.coordinator.nearby_unit

    @property
    def suggested_display_precision(self) -> int:
        return self.coordinator.nearby_decimals

    def __init__(self, coordinator: TankeBilligerCoordinator, fuel: str) -> None:
        super().__init__(coordinator)
        self._fuel = fuel
        self._attr_translation_placeholders = {"fuel": FUEL_LABELS[fuel]}
        self._attr_unique_id = f"{coordinator.config_entry.entry_id}_nearby_{fuel}"

    @property
    def native_value(self) -> float | None:
        top = self.coordinator.data.nearby_top(self._fuel, 1)
        return top[0].prices[self._fuel] if top else None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        coordinator = self.coordinator
        data = coordinator.data
        tracker = coordinator.hass.states.get(coordinator.nearby_tracker or "")
        base: dict[str, Any] = {
            "fuel": self._fuel,
            "nearby": True,
            "tracker": coordinator.nearby_tracker,
            "tracker_name": tracker.name if tracker else None,
            "tracker_located": coordinator.tracker_position() is not None,
            "radius_km": coordinator.nearby_radius,
            "country": coordinator.nearby_country,
            "home_country": coordinator.home_country,
            "roaming": coordinator.nearby_country not in (None, coordinator.home_country),
            "source_date": coordinator.nearby_source_date,
            "nearby_stations": [],
            "nearby_stations_by_distance": [],
        }
        summary = data.nearby_summary(self._fuel)
        if summary is None:
            return base
        station = summary.cheapest
        return {
            **_station_attributes(station, self._fuel),
            **base,
            "station_latitude": station.lat,
            "station_longitude": station.lon,
            "average": summary.average,
            "median": summary.median,
            "stations": summary.count,
            "nearby_stations": [
                _station_attributes(s, self._fuel)
                for s in data.nearby_top(self._fuel, NEARBY_LIST_SIZE)
            ],
            "nearby_stations_by_distance": [
                _station_attributes(s, self._fuel)
                for s in data.nearby_nearest(self._fuel, NEARBY_LIST_SIZE)
            ],
        }


def charger_attributes(charger: Charger) -> dict[str, Any]:
    return {
        "id": charger.id,
        "name": charger.name,
        "operator": charger.operator,
        "address": charger.address,
        "distance_km": charger.distance_km,
        "latitude": charger.lat,
        "longitude": charger.lon,
        "max_power_kw": charger.max_power_kw,
        "points": charger.points,
        "usage": charger.usage,
        "cost": charger.cost,
        "connectors": charger.connectors,
    }


class NearbyChargersSensor(TankeBilligerAreaEntity, SensorEntity):
    """Number of charging sites around the tracker; the list is an attribute."""

    _attr_translation_key = "nearby_chargers"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_icon = "mdi:ev-station"

    def __init__(self, coordinator: TankeBilligerCoordinator) -> None:
        super().__init__(coordinator)
        self._attr_attribution = coordinator.charger_attribution
        self._attr_unique_id = f"{coordinator.config_entry.entry_id}_nearby_chargers"

    @property
    def native_value(self) -> int:
        return len(self.coordinator.data.chargers)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        coordinator = self.coordinator
        tracker = coordinator.hass.states.get(coordinator.nearby_tracker or "")
        nearest = coordinator.data.nearest_chargers(CHARGER_LIST_SIZE)
        powers = [c.max_power_kw for c in coordinator.data.chargers.values() if c.max_power_kw]
        return {
            "charger_list": True,
            "tracker": coordinator.nearby_tracker,
            "tracker_name": tracker.name if tracker else None,
            "tracker_located": coordinator.tracker_position() is not None,
            "radius_km": coordinator.nearby_radius,
            "nearest_distance_km": nearest[0].distance_km if nearest else None,
            "max_power_kw": max(powers) if powers else None,
            "chargers": [charger_attributes(c) for c in nearest],
        }


class OpenStationsSensor(TankeBilligerAreaEntity, SensorEntity):
    _attr_translation_key = "open_stations"
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_icon = "mdi:store-clock"

    def __init__(self, coordinator: TankeBilligerCoordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.config_entry.entry_id}_open_stations"

    @property
    def native_value(self) -> int:
        return self.coordinator.data.open_count

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {
            "total_stations": self.coordinator.data.total_count,
            "retrieved_at": self.coordinator.data.retrieved_at,
        }


class StationPriceSensor(_PriceMixin, TankeBilligerStationEntity, SensorEntity):
    _attr_translation_key = "station_price"

    def __init__(
        self, coordinator: TankeBilligerCoordinator, station_id: str, fuel: str
    ) -> None:
        super().__init__(coordinator, station_id)
        self._fuel = fuel
        self._attr_translation_placeholders = {"fuel": FUEL_LABELS[fuel]}
        self._attr_unique_id = (
            f"{coordinator.config_entry.entry_id}_{station_id}_{fuel}"
        )

    @property
    def available(self) -> bool:
        station = self.station
        return super().available and station is not None and self._fuel in station.prices

    @property
    def native_value(self) -> float | None:
        station = self.station
        return station.prices.get(self._fuel) if station else None

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        station = self.station
        if station is None:
            return None
        return {
            "fuel": self._fuel,
            "station": station.name,
            "brand": station.brand,
            "station_id": station.id,
            "address": station.address,
            "distance_km": station.distance_km,
            "latitude": station.lat,
            "longitude": station.lon,
            "is_open": station.is_open,
            "open_24h": station.open_24h,
            "opening_hours": station.opening_hours,
            "price_since": station.price_since.get(self._fuel),
        }
