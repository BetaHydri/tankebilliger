"""Config and options flow for TankeBilliger."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import (
    ConfigEntryState,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.const import CONF_LATITUDE, CONF_LONGITUDE, CONF_NAME
from homeassistant.core import callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    BooleanSelector,
    EntitySelector,
    EntitySelectorConfig,
    LocationSelector,
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)
from homeassistant.util import slugify

from .api import (
    InfraNodeClient,
    NobilClient,
    OpenChargeMapClient,
    TankAuthError,
    TankDataError,
    TankNotFoundError,
    TankeBilligerError,
    TankerkoenigClient,
    TankPulsClient,
    TankRateLimitError,
    async_get_infranode_cities,
)
from .const import (
    CONF_CITY,
    CONF_COUNTRY,
    CONF_FUELS,
    CONF_LOCATION,
    CONF_MAP_STATIONS,
    CONF_NEARBY_RADIUS,
    CONF_NEARBY_TRACKER,
    CONF_NOBIL_KEY,
    CONF_OCM_KEY,
    CONF_PROVIDER,
    CONF_RADIUS,
    CONF_SCAN_INTERVAL,
    CONF_SHOW_CHARGERS,
    CONF_STATIONS,
    CONF_TANKERKOENIG_KEY,
    CONF_TANKPULS_KEY,
    CONF_TRAVEL_FUELS,
    DEFAULT_MAP_STATIONS,
    DEFAULT_NEARBY_RADIUS,
    DEFAULT_RADIUS,
    DEFAULT_SCAN_INTERVAL,
    DE_ALL_FUELS,
    DOMAIN,
    FUELS,
    MAX_MAP_STATIONS,
    MAX_RADIUS,
    MAX_SCAN_INTERVAL,
    MIN_SCAN_INTERVAL,
    PROVIDER_COUNTRY,
    PROVIDER_INFRANODE,
    PROVIDER_TANKERKOENIG,
    PROVIDER_TANKPULS,
    TANKERKOENIG_KEY_URL,
)
from .coordinator import TankeBilligerConfigEntry
from .countries import (
    COUNTRY_CLIENTS,
    create_country_client,
)


def _fuel_selector(fuels: tuple[str, ...]) -> SelectSelector:
    return SelectSelector(
        SelectSelectorConfig(
            options=list(fuels),
            multiple=True,
            mode=SelectSelectorMode.LIST,
            translation_key="fuel",
        )
    )


_FUEL_SELECTOR = _fuel_selector(DE_ALL_FUELS)
_RADIUS_SELECTOR = NumberSelector(
    NumberSelectorConfig(
        min=1,
        max=MAX_RADIUS,
        step=0.5,
        unit_of_measurement="km",
        mode=NumberSelectorMode.BOX,
    )
)
_INTERVAL_SELECTOR = NumberSelector(
    NumberSelectorConfig(
        min=MIN_SCAN_INTERVAL,
        max=MAX_SCAN_INTERVAL,
        step=1,
        unit_of_measurement="min",
        mode=NumberSelectorMode.BOX,
    )
)
_MAP_STATIONS_SELECTOR = NumberSelector(
    NumberSelectorConfig(
        min=0,
        max=MAX_MAP_STATIONS,
        step=1,
        mode=NumberSelectorMode.BOX,
    )
)
_TRACKER_SELECTOR = EntitySelector(
    EntitySelectorConfig(domain=["device_tracker", "person"])
)
_KEY_SELECTOR = TextSelector(TextSelectorConfig(type=TextSelectorType.PASSWORD))


class TankeBilligerConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    def __init__(self) -> None:
        self._cities: list[tuple[str, str]] | None = None
        self._country = ""

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        return self.async_show_menu(
            step_id="user",
            menu_options=[
                PROVIDER_TANKPULS,
                PROVIDER_TANKERKOENIG,
                PROVIDER_INFRANODE,
                PROVIDER_COUNTRY,
            ],
        )

    async def async_step_tankerkoenig(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            lat = user_input[CONF_LOCATION][CONF_LATITUDE]
            lon = user_input[CONF_LOCATION][CONF_LONGITUDE]
            radius = float(user_input[CONF_RADIUS])
            key = str(user_input.get(CONF_TANKERKOENIG_KEY) or "").strip()
            if not user_input[CONF_FUELS]:
                errors["base"] = "no_fuel"
            else:
                await self.async_set_unique_id(
                    f"{PROVIDER_TANKERKOENIG}_{lat:.3f}_{lon:.3f}_{slugify(user_input[CONF_NAME])}"
                )
                self._abort_if_unique_id_configured()
                client = TankerkoenigClient(
                    async_get_clientsession(self.hass), lat, lon, radius, key
                )
                try:
                    await client.async_validate()
                except TankAuthError:
                    errors[CONF_TANKERKOENIG_KEY] = "invalid_tankerkoenig_key"
                except TankRateLimitError:
                    errors["base"] = "rate_limited"
                except TankeBilligerError:
                    errors["base"] = "cannot_connect"
                else:
                    return self.async_create_entry(
                        title=user_input[CONF_NAME],
                        data={
                            CONF_PROVIDER: PROVIDER_TANKERKOENIG,
                            CONF_LATITUDE: lat,
                            CONF_LONGITUDE: lon,
                        },
                        options={
                            CONF_FUELS: user_input[CONF_FUELS],
                            CONF_RADIUS: radius,
                            CONF_SCAN_INTERVAL: int(user_input[CONF_SCAN_INTERVAL]),
                            CONF_STATIONS: [],
                            CONF_TANKERKOENIG_KEY: key,
                        },
                    )

        defaults = user_input or {}
        schema = self._search_schema(defaults, _FUEL_SELECTOR, "e10").extend(
            {
                vol.Required(
                    CONF_TANKERKOENIG_KEY,
                    description={"suggested_value": defaults.get(CONF_TANKERKOENIG_KEY)},
                ): _KEY_SELECTOR
            }
        )
        return self.async_show_form(
            step_id=PROVIDER_TANKERKOENIG,
            data_schema=schema,
            errors=errors,
            description_placeholders={"key_url": TANKERKOENIG_KEY_URL},
        )

    async def async_step_tankpuls(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            lat = user_input[CONF_LOCATION][CONF_LATITUDE]
            lon = user_input[CONF_LOCATION][CONF_LONGITUDE]
            radius = float(user_input[CONF_RADIUS])
            if not user_input[CONF_FUELS]:
                errors["base"] = "no_fuel"
            else:
                # The name is part of the id, so every person can have an entry of their own.
                await self.async_set_unique_id(
                    f"{PROVIDER_TANKPULS}_{lat:.3f}_{lon:.3f}_{slugify(user_input[CONF_NAME])}"
                )
                self._abort_if_unique_id_configured()
                client = TankPulsClient(
                    async_get_clientsession(self.hass), lat, lon, radius
                )
                try:
                    await client.async_validate()
                except TankRateLimitError:
                    errors["base"] = "rate_limited"
                except TankeBilligerError:
                    errors["base"] = "cannot_connect"
                else:
                    return self.async_create_entry(
                        title=user_input[CONF_NAME],
                        data={
                            CONF_PROVIDER: PROVIDER_TANKPULS,
                            CONF_LATITUDE: lat,
                            CONF_LONGITUDE: lon,
                        },
                        options={
                            CONF_FUELS: user_input[CONF_FUELS],
                            CONF_RADIUS: radius,
                            CONF_SCAN_INTERVAL: int(user_input[CONF_SCAN_INTERVAL]),
                            CONF_STATIONS: [],
                        },
                    )

        defaults = user_input or {}
        return self.async_show_form(
            step_id=PROVIDER_TANKPULS,
            data_schema=self._search_schema(defaults, _FUEL_SELECTOR, "e10"),
            errors=errors,
        )

    def _search_schema(
        self,
        defaults: dict[str, Any],
        fuel_selector: SelectSelector,
        default_fuel: str,
    ) -> vol.Schema:
        return vol.Schema(
            {
                vol.Required(
                    CONF_NAME,
                    default=defaults.get(CONF_NAME, self.hass.config.location_name),
                ): str,
                vol.Required(
                    CONF_LOCATION,
                    default=defaults.get(
                        CONF_LOCATION,
                        {
                            CONF_LATITUDE: self.hass.config.latitude,
                            CONF_LONGITUDE: self.hass.config.longitude,
                        },
                    ),
                ): LocationSelector(),
                vol.Required(
                    CONF_RADIUS, default=defaults.get(CONF_RADIUS, DEFAULT_RADIUS)
                ): _RADIUS_SELECTOR,
                vol.Required(
                    CONF_FUELS, default=defaults.get(CONF_FUELS, [default_fuel])
                ): fuel_selector,
                vol.Required(
                    CONF_SCAN_INTERVAL,
                    default=defaults.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL),
                ): _INTERVAL_SELECTOR,
            }
        )

    async def async_step_country(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        if user_input is not None:
            self._country = user_input[CONF_COUNTRY].upper()
            return await self.async_step_country_search()
        return self.async_show_form(
            step_id=PROVIDER_COUNTRY,
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_COUNTRY): SelectSelector(
                        SelectSelectorConfig(
                            # Translation keys must be lower case.
                            options=[code.lower() for code in COUNTRY_CLIENTS],
                            mode=SelectSelectorMode.DROPDOWN,
                            translation_key="country",
                        )
                    )
                }
            ),
        )

    async def async_step_country_search(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        code = self._country
        fuels = COUNTRY_CLIENTS[code].country.fuels
        errors: dict[str, str] = {}
        if user_input is not None:
            lat = user_input[CONF_LOCATION][CONF_LATITUDE]
            lon = user_input[CONF_LOCATION][CONF_LONGITUDE]
            radius = float(user_input[CONF_RADIUS])
            if not user_input[CONF_FUELS]:
                errors["base"] = "no_fuel"
            else:
                await self.async_set_unique_id(
                    f"{PROVIDER_COUNTRY}_{code}_{lat:.3f}_{lon:.3f}_{slugify(user_input[CONF_NAME])}"
                )
                self._abort_if_unique_id_configured()
                client = create_country_client(
                    async_get_clientsession(self.hass), code, lat, lon, radius
                )
                try:
                    await client.async_validate()
                except TankNotFoundError:
                    errors["base"] = "no_stations"
                except TankRateLimitError:
                    errors["base"] = "rate_limited"
                except TankeBilligerError:
                    errors["base"] = "cannot_connect"
                else:
                    return self.async_create_entry(
                        title=user_input[CONF_NAME],
                        data={
                            CONF_PROVIDER: PROVIDER_COUNTRY,
                            CONF_COUNTRY: code,
                            CONF_LATITUDE: lat,
                            CONF_LONGITUDE: lon,
                        },
                        options={
                            CONF_FUELS: user_input[CONF_FUELS],
                            CONF_RADIUS: radius,
                            CONF_SCAN_INTERVAL: int(user_input[CONF_SCAN_INTERVAL]),
                            CONF_STATIONS: [],
                        },
                    )

        return self.async_show_form(
            step_id="country_search",
            data_schema=self._search_schema(
                user_input or {}, _fuel_selector(fuels), fuels[0]
            ),
            errors=errors,
        )

    async def async_step_infranode(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        session = async_get_clientsession(self.hass)
        if self._cities is None:
            try:
                self._cities = await async_get_infranode_cities(session)
            except TankeBilligerError:
                return self.async_abort(reason="cannot_connect")

        errors: dict[str, str] = {}
        if user_input is not None:
            slug = user_input[CONF_CITY]
            if not user_input[CONF_FUELS]:
                errors["base"] = "no_fuel"
            else:
                await self.async_set_unique_id(f"{PROVIDER_INFRANODE}_{slug}")
                self._abort_if_unique_id_configured()
                try:
                    await InfraNodeClient(session, slug).async_validate()
                except TankNotFoundError:
                    errors["base"] = "unknown_city"
                except TankRateLimitError:
                    errors["base"] = "rate_limited"
                except TankeBilligerError:
                    errors["base"] = "cannot_connect"
                else:
                    title = next(n for s, n in self._cities if s == slug)
                    return self.async_create_entry(
                        title=title,
                        data={CONF_PROVIDER: PROVIDER_INFRANODE, CONF_CITY: slug},
                        options={
                            CONF_FUELS: user_input[CONF_FUELS],
                            CONF_SCAN_INTERVAL: int(user_input[CONF_SCAN_INTERVAL]),
                            CONF_STATIONS: [],
                        },
                    )

        defaults = user_input or {}
        schema = vol.Schema(
            {
                vol.Required(CONF_CITY, default=defaults.get(CONF_CITY)): SelectSelector(
                    SelectSelectorConfig(
                        options=[
                            SelectOptionDict(value=slug, label=name)
                            for slug, name in self._cities
                        ],
                        mode=SelectSelectorMode.DROPDOWN,
                    )
                ),
                vol.Required(
                    CONF_FUELS, default=defaults.get(CONF_FUELS, ["e10"])
                ): _FUEL_SELECTOR,
                vol.Required(
                    CONF_SCAN_INTERVAL,
                    default=defaults.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL),
                ): _INTERVAL_SELECTOR,
            }
        )
        return self.async_show_form(
            step_id=PROVIDER_INFRANODE, data_schema=schema, errors=errors
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: TankeBilligerConfigEntry) -> OptionsFlow:
        return TankeBilligerOptionsFlow()


class TankeBilligerOptionsFlow(OptionsFlow):
    async def _check_tankpuls_key(self, key: str) -> dict[str, str]:
        """Ask TankPuls itself, without the Mehr-Tanken fallback; the errors, or empty."""
        client = TankPulsClient(
            async_get_clientsession(self.hass),
            self.hass.config.latitude,
            self.hass.config.longitude,
            1.0,
            key,
        )
        try:
            await client.async_check_key()
        except TankAuthError:
            return {CONF_TANKPULS_KEY: "invalid_tankpuls_key"}
        except TankRateLimitError:
            return {"base": "rate_limited"}
        except TankeBilligerError:
            return {"base": "cannot_connect"}
        return {}

    async def _check_tankerkoenig_key(self, key: str) -> dict[str, str]:
        """Ask Tankerkönig for stations near home; the errors, or empty."""
        client = TankerkoenigClient(
            async_get_clientsession(self.hass),
            self.hass.config.latitude,
            self.hass.config.longitude,
            1.0,
            key,
        )
        try:
            await client.async_validate()
        except TankAuthError:
            return {CONF_TANKERKOENIG_KEY: "invalid_tankerkoenig_key"}
        except TankRateLimitError:
            return {"base": "rate_limited"}
        except TankeBilligerError:
            return {"base": "cannot_connect"}
        return {}

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        entry: TankeBilligerConfigEntry = self.config_entry
        errors: dict[str, str] = {}
        if user_input is not None:
            key = str(user_input.get(CONF_OCM_KEY) or "").strip()
            nobil_key = str(user_input.get(CONF_NOBIL_KEY) or "").strip()
            tankpuls_key = str(user_input.get(CONF_TANKPULS_KEY) or "").strip()
            tankerkoenig_key = str(user_input.get(CONF_TANKERKOENIG_KEY) or "").strip()
            if not user_input[CONF_FUELS]:
                errors["base"] = "no_fuel"
            elif (
                entry.data[CONF_PROVIDER] == PROVIDER_TANKERKOENIG
                and not tankerkoenig_key
            ):
                errors[CONF_TANKERKOENIG_KEY] = "invalid_tankerkoenig_key"
            elif tankpuls_key and (error := await self._check_tankpuls_key(tankpuls_key)):
                errors.update(error)
            elif tankerkoenig_key and (
                error := await self._check_tankerkoenig_key(tankerkoenig_key)
            ):
                errors.update(error)
            elif user_input.get(CONF_SHOW_CHARGERS):
                # OpenStreetMap needs no key; a given Open Charge Map or NOBIL key is checked.
                if not user_input.get(CONF_NEARBY_TRACKER):
                    errors["base"] = "tracker_required"
                elif key:
                    try:
                        await OpenChargeMapClient(
                            async_get_clientsession(self.hass), key
                        ).async_validate()
                    except TankAuthError:
                        errors[CONF_OCM_KEY] = "invalid_ocm_key"
                    except TankRateLimitError:
                        errors["base"] = "rate_limited"
                    except TankeBilligerError:
                        errors["base"] = "cannot_connect"
                if nobil_key and not errors:
                    try:
                        await NobilClient(
                            async_get_clientsession(self.hass), nobil_key
                        ).async_validate()
                    except TankAuthError:
                        errors[CONF_NOBIL_KEY] = "invalid_nobil_key"
                    except TankRateLimitError:
                        errors["base"] = "rate_limited"
                    except TankDataError:
                        # Unexpected answer: do not block saving, the source is skipped and logged.
                        pass
                    except TankeBilligerError:
                        errors["base"] = "cannot_connect"
            if not errors:
                user_input[CONF_SCAN_INTERVAL] = int(user_input[CONF_SCAN_INTERVAL])
                user_input[CONF_MAP_STATIONS] = int(user_input[CONF_MAP_STATIONS])
                user_input[CONF_NEARBY_RADIUS] = float(user_input[CONF_NEARBY_RADIUS])
                user_input[CONF_OCM_KEY] = key
                user_input[CONF_NOBIL_KEY] = nobil_key
                user_input[CONF_TANKPULS_KEY] = tankpuls_key
                user_input[CONF_TANKERKOENIG_KEY] = tankerkoenig_key
                return self.async_create_entry(data=user_input)

        options = user_input if user_input is not None else entry.options
        provider = entry.data[CONF_PROVIDER]
        fuels = (
            COUNTRY_CLIENTS[entry.data[CONF_COUNTRY]].country.fuels
            if provider == PROVIDER_COUNTRY
            else DE_ALL_FUELS
        )
        schema: dict[Any, Any] = {
            vol.Required(
                CONF_FUELS, default=options.get(CONF_FUELS, [fuels[0]])
            ): _fuel_selector(fuels),
        }
        if provider in (PROVIDER_TANKPULS, PROVIDER_TANKERKOENIG, PROVIDER_COUNTRY):
            schema[
                vol.Required(CONF_RADIUS, default=options.get(CONF_RADIUS, DEFAULT_RADIUS))
            ] = _RADIUS_SELECTOR
        schema[
            vol.Required(
                CONF_SCAN_INTERVAL,
                default=options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL),
            )
        ] = _INTERVAL_SELECTOR
        schema[
            vol.Required(
                CONF_MAP_STATIONS,
                default=options.get(CONF_MAP_STATIONS, DEFAULT_MAP_STATIONS),
            )
        ] = _MAP_STATIONS_SELECTOR
        schema[
            vol.Optional(
                CONF_NEARBY_TRACKER,
                description={"suggested_value": options.get(CONF_NEARBY_TRACKER)},
            )
        ] = _TRACKER_SELECTOR
        schema[
            vol.Required(
                CONF_NEARBY_RADIUS,
                default=options.get(CONF_NEARBY_RADIUS, DEFAULT_NEARBY_RADIUS),
            )
        ] = _RADIUS_SELECTOR
        schema[
            vol.Optional(
                CONF_TRAVEL_FUELS, default=list(options.get(CONF_TRAVEL_FUELS, []))
            )
        ] = _fuel_selector(FUELS)
        schema[
            vol.Optional(
                CONF_SHOW_CHARGERS,
                default=bool(options.get(CONF_SHOW_CHARGERS, False)),
            )
        ] = BooleanSelector()
        key_field = vol.Required if provider == PROVIDER_TANKERKOENIG else vol.Optional
        schema[
            key_field(
                CONF_TANKERKOENIG_KEY,
                description={"suggested_value": options.get(CONF_TANKERKOENIG_KEY)},
            )
        ] = _KEY_SELECTOR
        schema[
            vol.Optional(
                CONF_TANKPULS_KEY,
                description={"suggested_value": options.get(CONF_TANKPULS_KEY)},
            )
        ] = _KEY_SELECTOR
        schema[
            vol.Optional(
                CONF_OCM_KEY,
                description={"suggested_value": options.get(CONF_OCM_KEY)},
            )
        ] = _KEY_SELECTOR
        schema[
            vol.Optional(
                CONF_NOBIL_KEY,
                description={"suggested_value": options.get(CONF_NOBIL_KEY)},
            )
        ] = _KEY_SELECTOR
        schema[
            vol.Optional(CONF_STATIONS, default=options.get(CONF_STATIONS, []))
        ] = SelectSelector(
            SelectSelectorConfig(
                options=self._station_options(entry),
                multiple=True,
                mode=SelectSelectorMode.DROPDOWN,
            )
        )
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(schema),
            errors=errors,
            description_placeholders={
                "ocm_url": "https://openchargemap.org/profile/applications",
                "nobil_url": "https://info.nobil.no/api",
                "key_url": TANKERKOENIG_KEY_URL,
            },
        )

    def _station_options(self, entry: TankeBilligerConfigEntry) -> list[SelectOptionDict]:
        tracked = entry.options.get(CONF_STATIONS, [])
        if entry.state is ConfigEntryState.LOADED:
            known = entry.runtime_data.data.stations
        else:
            # While the entry reloads, the stations of the last update are still known.
            known = self.hass.data.get(DOMAIN, {}).get("stations", {}).get(
                entry.entry_id, {}
            )

        ordered = sorted(
            (s for s in known.values() if s.in_area),
            key=lambda s: s.distance_km if s.distance_km is not None else 1e9,
        )[:150]
        options = [
            SelectOptionDict(
                value=s.id,
                label=f"{s.name} · {s.address}"
                + (f" ({s.distance_km:g} km)" if s.distance_km is not None else ""),
            )
            for s in ordered
        ]
        listed = {o["value"] for o in options}
        # Keep tracked stations selectable even if they dropped out of the list.
        for sid in tracked:
            if sid not in listed:
                station = known.get(sid)
                options.append(
                    SelectOptionDict(
                        value=sid, label=station.name if station else sid
                    )
                )
        return options
