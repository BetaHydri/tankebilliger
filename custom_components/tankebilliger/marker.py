"""SVG price badge used as map marker picture (Home Assistant independent)."""

from __future__ import annotations

from .api import FUEL_LABELS, FUELS

FUEL_COLORS = {
    "e5": ("#e53935", "#ffffff"),
    "e10": ("#43a047", "#ffffff"),
    "diesel": ("#fdd835", "#1f1f1f"),
}
_SHORT = {"e5": "E5", "e10": "E10", "diesel": "Diesel"}


def render_marker(fuel: str, thousandths: int) -> str:
    """Round badge in the fuel colour showing e.g. `1,72` with a superscript `8`."""
    if fuel not in FUELS:
        raise ValueError(f"unknown fuel {fuel!r}")
    fill, text = FUEL_COLORS[fuel]
    euros, rest = divmod(int(thousandths), 1000)
    cents, tenth = divmod(rest, 10)
    font = "Arial,Helvetica,sans-serif"
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 96 96">'
        f"<title>{FUEL_LABELS[fuel]}</title>"
        f'<circle cx="48" cy="48" r="45" fill="{fill}" stroke="#ffffff" stroke-width="4"/>'
        f'<text x="48" y="33" text-anchor="middle" font-family="{font}" '
        f'font-size="17" font-weight="700" fill="{text}" fill-opacity="0.85">{_SHORT[fuel]}</text>'
        f'<text x="48" y="67" text-anchor="middle" font-family="{font}" '
        f'font-size="28" font-weight="700" fill="{text}">{euros},{cents:02d}'
        f'<tspan font-size="17" dy="-10">{tenth}</tspan></text>'
        "</svg>"
    )
