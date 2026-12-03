"""HTTP view serving the price badge SVGs used as map marker pictures."""

from __future__ import annotations

import re

from aiohttp import web

from homeassistant.components.http import HomeAssistantView

from .api import FUELS
from .const import MARKER_URL
from .marker import render_marker

_THOUSANDTHS = re.compile(r"\d{3,4}")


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
