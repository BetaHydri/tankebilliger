"""Build tests/map-preview.html: the card's map dialog for a sample city (Cologne).

Uses live TankPuls data and the integration's real price badge renderer, so the
documentation screenshot shows an example location instead of a private one.
"""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import sys
import types
import urllib.request

ROOT = Path(__file__).parent.parent
COMPONENT = ROOT / "custom_components" / "tankebilliger"
HOME = (50.9375, 6.9603)  # Cologne, Neumarkt
FUEL = "e10"
COUNT = 12


def load_marker():
    def load(name: str, path: Path):
        spec = importlib.util.spec_from_file_location(name, path)
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        spec.loader.exec_module(module)
        return module

    pkg = types.ModuleType("tbpkg")
    pkg.__path__ = [str(COMPONENT)]
    sys.modules["tbpkg"] = pkg
    load("tbpkg.api", COMPONENT / "api.py")
    return load("tbpkg.marker", COMPONENT / "marker.py")


def fetch_stations() -> list[dict]:
    url = (
        "https://api.tankpuls.de/api/stations/search"
        f"?lat={HOME[0]}&lng={HOME[1]}&rad=4&fuel={FUEL}&limit=500"
    )
    request = urllib.request.Request(url, headers={"Accept": "application/json"})
    with urllib.request.urlopen(request, timeout=20) as response:
        items = json.load(response)["items"]
    open_items = [i for i in items if i.get("status") == "open" and i.get("priceCents")]
    open_items.sort(key=lambda i: i["priceCents"])
    return open_items[:COUNT]


def main() -> None:
    marker = load_marker()
    stations = fetch_stations()
    payload = []
    for item in stations:
        thousandths = round(item["priceCents"])
        payload.append(
            {
                "name": item.get("name"),
                "address": ", ".join(
                    p
                    for p in (
                        item.get("street"),
                        " ".join(
                            x for x in (item.get("postcode"), item.get("city")) if x
                        ),
                    )
                    if p
                ),
                "lat": item["lat"],
                "lng": item["lng"],
                "svg": marker.render_marker(FUEL, thousandths),
            }
        )
    template = (ROOT / "tests" / "map-preview.template.html").read_text(encoding="utf-8")
    html = template.replace("__DATA__", json.dumps({"home": HOME, "stations": payload}))
    (ROOT / "tests" / "map-preview.html").write_text(html, encoding="utf-8")
    print(f"{len(payload)} stations written")


if __name__ == "__main__":
    main()
