"""Constants for TankeBilliger."""

from __future__ import annotations

from .api import DE_ALL_FUELS, DE_FUELS, FUEL_LABELS, FUELS

DOMAIN = "tankebilliger"

CONF_PROVIDER = "provider"
PROVIDER_TANKPULS = "tankpuls"
PROVIDER_TANKERKOENIG = "tankerkoenig"
PROVIDER_INFRANODE = "infranode"
PROVIDER_COUNTRY = "country"

CONF_LOCATION = "location"
CONF_CITY = "city"
CONF_COUNTRY = "country"
CONF_RADIUS = "radius"
CONF_FUELS = "fuels"
CONF_TRAVEL_FUELS = "travel_fuels"
CONF_STATIONS = "stations"
CONF_SCAN_INTERVAL = "scan_interval"
CONF_MAP_STATIONS = "map_stations"
CONF_NEARBY_TRACKER = "nearby_tracker"
CONF_NEARBY_RADIUS = "nearby_radius"
CONF_SHOW_CHARGERS = "show_chargers"
CONF_OCM_KEY = "ocm_api_key"
CONF_NOBIL_KEY = "nobil_api_key"
CONF_TANKPULS_KEY = "tankpuls_api_key"
CONF_TANKERKOENIG_KEY = "tankerkoenig_api_key"
CONF_API_KEY = "api_key"

DEFAULT_RADIUS = 5.0
MAX_RADIUS = 25.0
DEFAULT_NEARBY_RADIUS = 5.0
NEARBY_LIST_SIZE = 5
CHARGER_LIST_SIZE = 12
CHARGER_MARKERS = 12
NEARBY_MOVE_KM = 1.0
NEARBY_MIN_INTERVAL = 120
# While the tracker moves, extra fuels (Mehr-Tanken) are asked for at most this often.
NEARBY_EXTRAS_INTERVAL = 300
# No tracker update for this long after moving counts as stopped.
NEARBY_SETTLE_SECONDS = 180
# After a start the tracker may not report a position yet, so the first lookup is retried.
NEARBY_RETRY_SECONDS = 30
NEARBY_MAX_RETRIES = 20
DEFAULT_MAP_STATIONS = 10
MAX_MAP_STATIONS = 50
DEFAULT_SCAN_INTERVAL = 10
MIN_SCAN_INTERVAL = 5
MAX_SCAN_INTERVAL = 120

PRICE_UNIT = "€/L"

TANKERKOENIG_KEY_URL = "https://onboarding.tankerkoenig.de"

CARD_URL_PATH = "/tankebilliger"
CARD_FILE = "tankebilliger-card.js"
MARKER_URL = "/api/tankebilliger/marker"
CHARGER_MARKER_URL = "/api/tankebilliger/charger"

__all__ = ["DE_ALL_FUELS", "DE_FUELS", "FUELS", "FUEL_LABELS"]


def station_device_id(entry_id: str, station_id: str) -> str:
    return f"{entry_id}_{station_id}"
