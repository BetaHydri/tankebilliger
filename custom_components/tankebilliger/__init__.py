"""TankeBilliger: fuel prices for Germany and other European countries."""

from __future__ import annotations

from pathlib import Path

from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.const import CONF_LATITUDE, CONF_LONGITUDE, Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv, device_registry as dr
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.typing import ConfigType
from homeassistant.loader import async_get_integration

from .api import InfraNodeClient, TankerkoenigClient, TankPulsClient
from .const import (
    CARD_FILE,
    CARD_URL_PATH,
    CONF_API_KEY,
    CONF_CITY,
    CONF_COUNTRY,
    CONF_PROVIDER,
    CONF_RADIUS,
    CONF_TANKERKOENIG_KEY,
    CONF_TANKPULS_KEY,
    DEFAULT_RADIUS,
    DOMAIN,
    PROVIDER_COUNTRY,
    PROVIDER_TANKERKOENIG,
    PROVIDER_TANKPULS,
    station_device_id,
)
from .coordinator import TankeBilligerConfigEntry, TankeBilligerCoordinator
from .countries import create_country_client
from .view import ChargerMarkerView, MarkerView

PLATFORMS = [Platform.SENSOR, Platform.BINARY_SENSOR, Platform.GEO_LOCATION]

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Serve the bundled Lovelace card and load it on every dashboard."""
    folder = Path(__file__).parent / "frontend"
    await hass.http.async_register_static_paths(
        [StaticPathConfig(CARD_URL_PATH, str(folder), cache_headers=False)]
    )
    integration = await async_get_integration(hass, DOMAIN)
    add_extra_js_url(hass, f"{CARD_URL_PATH}/{CARD_FILE}?v={integration.version}")
    hass.http.register_view(MarkerView())
    hass.http.register_view(ChargerMarkerView())
    return True


async def async_setup_entry(
    hass: HomeAssistant, entry: TankeBilligerConfigEntry
) -> bool:
    session = async_get_clientsession(hass)
    if entry.data[CONF_PROVIDER] == PROVIDER_TANKPULS:
        client = TankPulsClient(
            session,
            entry.data[CONF_LATITUDE],
            entry.data[CONF_LONGITUDE],
            entry.options.get(CONF_RADIUS, DEFAULT_RADIUS),
            api_key=entry.options.get(CONF_TANKPULS_KEY),
            tankerkoenig_key=entry.options.get(CONF_TANKERKOENIG_KEY),
        )
    elif entry.data[CONF_PROVIDER] == PROVIDER_TANKERKOENIG:
        client = TankerkoenigClient(
            session,
            entry.data[CONF_LATITUDE],
            entry.data[CONF_LONGITUDE],
            entry.options.get(CONF_RADIUS, DEFAULT_RADIUS),
            api_key=entry.options.get(CONF_TANKERKOENIG_KEY),
        )
    elif entry.data[CONF_PROVIDER] == PROVIDER_COUNTRY:
        client = create_country_client(
            session,
            entry.data[CONF_COUNTRY],
            entry.data[CONF_LATITUDE],
            entry.data[CONF_LONGITUDE],
            entry.options.get(CONF_RADIUS, DEFAULT_RADIUS),
            entry.options.get(CONF_API_KEY),
        )
    else:
        client = InfraNodeClient(session, entry.data[CONF_CITY])

    coordinator = TankeBilligerCoordinator(hass, entry, client)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    if coordinator.nearby_tracker:
        entry.async_on_unload(coordinator.async_track_tracker())

    _async_remove_stale_devices(hass, entry, coordinator.tracked)
    # Station devices link to this one by id, so it has to exist before the platforms
    coordinator.area_device_id = (
        dr.async_get(hass)
        .async_get_or_create(
            config_entry_id=entry.entry_id,
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry.title,
            manufacturer=client.provider_name,
            entry_type=dr.DeviceEntryType.SERVICE,
        )
        .id
    )

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_async_reload))
    if coordinator.nearby_tracker:
        entry.async_create_background_task(
            hass,
            coordinator.async_load_nearby_in_background(),
            f"{DOMAIN} first nearby lookup",
        )
    return True


async def async_unload_entry(
    hass: HomeAssistant, entry: TankeBilligerConfigEntry
) -> bool:
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def _async_reload(
    hass: HomeAssistant, entry: TankeBilligerConfigEntry
) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


def _async_remove_stale_devices(
    hass: HomeAssistant, entry: TankeBilligerConfigEntry, tracked: list[str]
) -> None:
    valid = {(DOMAIN, entry.entry_id)} | {
        (DOMAIN, station_device_id(entry.entry_id, sid)) for sid in tracked
    }
    registry = dr.async_get(hass)
    for device in dr.async_entries_for_config_entry(registry, entry.entry_id):
        if not device.identifiers & valid:
            registry.async_remove_device(device.id)
