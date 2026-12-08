"""SVG price badge used as map marker picture (Home Assistant independent)."""

from __future__ import annotations

from .api import FUEL_LABELS, FUELS

FUEL_COLORS = {
    "e5": ("#e53935", "#ffffff"),
    "e10": ("#43a047", "#ffffff"),
    "petrol95": ("#00897b", "#ffffff"),
    "petrol98": ("#8e24aa", "#ffffff"),
    "petrol100": ("#5e35b1", "#ffffff"),
    "diesel": ("#fdd835", "#1f1f1f"),
    "diesel_premium": ("#6d4c41", "#ffffff"),
    "hvo": ("#2e7d32", "#ffffff"),
    "lpg": ("#546e7a", "#ffffff"),
    "e85": ("#7cb342", "#1f1f1f"),
}
_SHORT = {
    "e5": "E5",
    "e10": "E10",
    "petrol95": "95",
    "petrol98": "98",
    "petrol100": "100",
    "diesel": "Diesel",
    "diesel_premium": "Diesel+",
    "hvo": "HVO",
    "lpg": "LPG",
    "e85": "E85",
}


def render_charger_marker(kw: int) -> str:
    """Blue round badge with a lightning bolt and the power, e.g. `150 kW`."""
    kw = max(int(kw), 0)
    font = "Arial,Helvetica,sans-serif"
    label = (
        f'<text x="48" y="81" text-anchor="middle" font-family="{font}" '
        f'font-size="17" font-weight="700" fill="#ffffff">{kw} kW</text>'
        if kw
        else ""
    )
    bolt_y = 0 if kw else 6
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 96 96">'
        "<title>Ladestation</title>"
        '<circle cx="48" cy="48" r="45" fill="#1e88e5" stroke="#ffffff" stroke-width="4"/>'
        f'<polygon transform="translate(0 {bolt_y})" fill="#ffffff" '
        'points="54,10 31,45 45,45 40,64 65,29 51,29"/>'
        f"{label}"
        "</svg>"
    )


def render_marker(fuel: str, thousandths: int) -> str:
    """Round badge in the fuel colour showing e.g. `1,72` with a superscript `8`."""
    if fuel not in FUELS:
        raise ValueError(f"unknown fuel {fuel!r}")
    fill, text = FUEL_COLORS[fuel]
    euros, rest = divmod(int(thousandths), 1000)
    cents, tenth = divmod(rest, 10)
    # Prices of 10 or more (Danish kroner) are quoted to two decimals.
    sup = (
        ""
        if euros >= 10
        else f'<tspan font-size="17" dy="-10">{tenth}</tspan>'
    )
    font = "Arial,Helvetica,sans-serif"
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 96 96">'
        f"<title>{FUEL_LABELS[fuel]}</title>"
        f'<circle cx="48" cy="48" r="45" fill="{fill}" stroke="#ffffff" stroke-width="4"/>'
        f'<text x="48" y="33" text-anchor="middle" font-family="{font}" '
        f'font-size="17" font-weight="700" fill="{text}" fill-opacity="0.85">{_SHORT[fuel]}</text>'
        f'<text x="48" y="67" text-anchor="middle" font-family="{font}" '
        f'font-size="28" font-weight="700" fill="{text}">{euros},{cents:02d}'
        f"{sup}</text>"
        "</svg>"
    )
