"""HTTP view serving the price badge SVGs used as map marker pictures."""

from __future__ import annotations

import re

from aiohttp import web

from homeassistant.components.http import HomeAssistantView

from .api import FUELS
from .const import CHARGER_MARKER_URL, MARKER_URL
from .marker import render_charger_marker, render_marker

_THOUSANDTHS = re.compile(r"\d{3,4}")
_KILOWATTS = re.compile(r"\d{1,4}")
_CACHE = {"Cache-Control": "public, max-age=31536000, immutable"}


class ChargerMarkerView(HomeAssistantView):
    """Charging site badge, parameter-only like the price badges."""

    url = CHARGER_MARKER_URL + "/{kw}.svg"
    name = "api:tankebilliger:charger"
    requires_auth = False

    async def get(self, request: web.Request, kw: str) -> web.Response:
        if not _KILOWATTS.fullmatch(kw):
            return web.Response(status=404)
        return web.Response(
            text=render_charger_marker(int(kw)),
            content_type="image/svg+xml",
            headers=_CACHE,
        )


class MarkerView(HomeAssistantView):
    """Static, parameter-only images; no auth because <img> cannot send tokens."""

    url = MARKER_URL + "/{fuel}/{thousandths}.svg"
    name = "api:tankebilliger:marker"
    requires_auth = False

    async def get(
        self, request: web.Request, fuel: str, thousandths: str
    ) -> web.Response:
        if fuel not in FUELS or not _THOUSANDTHS.fullmatch(thousandths):
            return web.Response(status=404)
        return web.Response(
            text=render_marker(fuel, int(thousandths)),
            content_type="image/svg+xml",
            headers={"Cache-Control": "public, max-age=31536000, immutable"},
        )
