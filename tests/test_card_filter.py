"""Tests of the card's connector type filter, run with Node on the real card file."""

from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess

import pytest

_CARD = (
    Path(__file__).parent.parent
    / "custom_components"
    / "tankebilliger"
    / "frontend"
    / "tankebilliger-card.js"
)

_HARNESS = r"""
const fs = require("fs");
const vm = require("vm");
const source = fs.readFileSync(process.argv[1], "utf8");
const cases = JSON.parse(process.argv[2]);
class FakeElement {
  attachShadow() {
    const node = () => ({
      innerHTML: "", addEventListener() {}, querySelector() { return null; }, querySelectorAll() { return []; },
    });
    this.shadowRoot = { ...node(), getElementById: node };
    return this.shadowRoot;
  }
}
const sandbox = {
  window: {}, document: {}, console,
  HTMLElement: FakeElement,
  customElements: { get() { return undefined; }, define() {} },
};
vm.createContext(sandbox);
vm.runInContext(
  source + "\n;globalThis.__api = { chargerMatchesTypes, connectorKind, TankeBilligerCard };",
  sandbox,
);
const { chargerMatchesTypes, connectorKind, TankeBilligerCard } = sandbox.__api;
const out = cases.map((c) => {
  if (c.kind !== undefined) return connectorKind(c.kind);
  if (c.render !== undefined) {
    const card = new TankeBilligerCard();
    card.setConfig(c.render.config);
    card._hass = { states: c.render.states, language: c.render.language || "en", locale: { language: c.render.language || "en" } };
    return card._chargersSection();
  }
  if (c.detail !== undefined) {
    const card = new TankeBilligerCard();
    card.setConfig({ chargers: [] });
    card._lang = "en";
    card._hass = { states: { "geo_location.x": { state: "1", attributes: c.detail } } };
    let panel;
    sandbox.document.createElement = () => (panel = {
      innerHTML: "", querySelector: () => ({ addEventListener() {} }), addEventListener() {},
    });
    const dialog = { querySelector: () => null, appendChild() {} };
    card._dialog = { querySelector: () => dialog };
    card._showDetail("geo_location.x");
    return panel.innerHTML;
  }
  if (c.config !== undefined) {
    const card = new TankeBilligerCard();
    try { card.setConfig(c.config); } catch (err) { return "error: " + err.message; }
    return card._config.charger_types;
  }
  return chargerMatchesTypes(c.connectors, c.wanted);
});
console.log(JSON.stringify(out));
"""

pytestmark = pytest.mark.skipif(shutil.which("node") is None, reason="Node is not installed")


def _run(cases: list[dict]) -> list:
    done = subprocess.run(
        ["node", "-e", _HARNESS, str(_CARD), json.dumps(cases)],
        capture_output=True,
        encoding="utf-8",
        timeout=60,
        check=False,
    )
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout.strip().splitlines()[-1])


def _match(wanted, *types):
    return {"wanted": wanted, "connectors": [{"type": t} for t in types]}


def test_empty_list_disables_the_filter():
    results = _run(
        [
            {"wanted": [], "connectors": []},
            {"wanted": None, "connectors": [{"type": "Type 2"}]},
            _match(["", "   "], "CHAdeMO"),
        ]
    )
    assert results == [True, True, True]


def test_a_station_shows_when_one_connector_matches_one_wanted_type():
    results = _run(
        [
            _match(["CCS", "Type 2"], "Type 2"),
            _match(["CCS", "Type 2"], "CHAdeMO", "CCS (Type 2)"),
            _match(["CCS", "Type 2"], "CHAdeMO"),
            _match(["CHAdeMO"], "Type 2", "CHAdeMO"),
        ]
    )
    assert results == [True, True, False, True]


def test_type_2_does_not_match_a_ccs_connector():
    results = _run(
        [
            _match(["Type 2"], "CCS (Type 2)"),
            _match(["Type 2"], "CCS/Combo"),
            _match(["Type 2"], "Type 2 (cable)"),
            _match(["Type 2"], "Type 2 (Socket Only)"),
            _match(["CCS"], "CCS (Type 2)"),
            _match(["CCS"], "CCS/Combo"),
            _match(["CCS"], "CCS (Type 1)"),
            _match(["CCS"], "Type 2"),
        ]
    )
    assert results == [False, False, True, True, True, True, True, False]


def test_the_check_ignores_case_and_accepts_german_spelling():
    results = _run(
        [
            _match(["ccs"], "CCS (Type 2)"),
            _match(["TYPE 2"], "type 2"),
            _match(["Typ 2"], "Type 2"),
            _match(["type2"], "Type 2"),
            _match(["Combo"], "CCS (Type 2)"),
            _match(["chademo"], "CHAdeMO"),
            _match(["J1772"], "Type 1"),
        ]
    )
    assert results == [True, True, True, True, True, True, True]


def test_unknown_terms_fall_back_to_a_text_match_and_missing_data_never_matches():
    results = _run(
        [
            _match(["cee"], "CEE 7/4 - Schuko - Type F"),
            _match(["Schuko"], "CEE 7/4 - Schuko - Type F"),
            _match(["nacs"], "Type 2"),
            {"wanted": ["CCS"], "connectors": []},
            {"wanted": ["CCS"], "connectors": None},
            {"wanted": ["CCS"], "connectors": [{"type": None}, {}]},
        ]
    )
    assert results == [True, True, False, False, False, False]


def test_connector_kind_of_the_names_the_sources_deliver():
    names = [
        "CCS (Type 2)",  # OpenStreetMap, Open Charge Map
        "CCS/Combo",  # NOBIL
        "DC Fahrzeugkupplung Typ Combo 2 (CCS)",  # Bundesnetzagentur
        "AC Typ 2 Fahrzeugkupplung",
        "Type 2",
        "Type 1 (J1772)",
        "CHAdeMO",
        "Tesla Supercharger",
        "CCS (Tesla)",
        "Schuko",
        "Something else",
    ]
    kinds = _run([{"kind": name} for name in names])
    assert kinds == ["ccs", "ccs", "ccs", "type2", "type2", "type1", "chademo", "tesla", "ccs", "schuko", ""]


def test_the_card_config_accepts_a_list_a_single_text_or_nothing():
    results = _run(
        [
            {"config": {"chargers": [], "charger_types": ["CCS", "Type 2"]}},
            {"config": {"chargers": [], "charger_types": "CCS"}},
            {"config": {"chargers": []}},
            {"config": {"chargers": [], "charger_types": []}},
        ]
    )
    assert results == [["CCS", "Type 2"], ["CCS"], [], []]


def _charger(cid, name, *types, power=50):
    return {
        "id": cid, "name": name, "operator": "Op", "address": "Street 1", "distance_km": 1.0,
        "max_power_kw": power, "points": 2, "latitude": 48.1, "longitude": 11.6,
        "connectors": [{"type": t, "power_kw": power, "current": "DC", "quantity": 1} for t in types],
    }


def _render(types, chargers, language="en", min_power=0):
    sensor = {
        "state": "2", "attributes": {"tracker": "person.x", "tracker_located": True, "chargers": chargers},
    }
    config = {"chargers": ["sensor.chargers"], "charger_count": 10, "charger_min_power": min_power}
    if types is not None:
        config["charger_types"] = types
    return {"render": {"config": config, "states": {"sensor.chargers": sensor}, "language": language}}


def test_the_charger_list_shows_only_stations_with_a_wanted_connector():
    chargers = [
        _charger("a", "Alpha CCS", "CCS (Type 2)"),
        _charger("b", "Beta Chademo", "CHAdeMO"),
        _charger("c", "Gamma Type2", "Type 2", "Schuko"),
        _charger("d", "Delta nothing"),
    ]
    html = _run([_render(["ccs", "TYPE 2"], chargers), _render([], chargers), _render(None, chargers)])
    shown = [[name for name in ("Alpha", "Beta", "Gamma", "Delta") if name in page] for page in html]
    assert shown == [["Alpha", "Gamma"], ["Alpha", "Beta", "Gamma", "Delta"], ["Alpha", "Beta", "Gamma", "Delta"]]


def test_the_charger_list_says_so_when_the_type_filter_hides_everything():
    chargers = [_charger("b", "Beta Chademo", "CHAdeMO")]
    english, german, nofilter = _run(
        [
            _render(["CCS"], chargers),
            _render(["CCS"], chargers, language="de"),
            _render([], [], language="en"),
        ]
    )
    assert "No charging station with these connector types among the nearest" in english
    assert "Beta" not in english
    assert "Keine Ladestation mit diesen Steckertypen unter den nächsten" in german
    # Without a filter, or without any station, the old message stays.
    assert "No charging station within the radius" in nofilter


def test_the_detail_panel_escapes_the_number_of_points():
    page = _run([{"detail": {"charger": True, "name": "A", "points": "<img src=x>"}}])[0]
    assert "&lt;img src=x&gt;" in page
    assert "<img" not in page


def test_the_type_filter_works_together_with_the_minimum_power():
    chargers = [
        _charger("a", "Alpha slow", "CCS (Type 2)", power=11),
        _charger("b", "Beta fast", "CCS (Type 2)", power=150),
        _charger("c", "Gamma fast chademo", "CHAdeMO", power=150),
    ]
    page = _run([_render(["CCS"], chargers, min_power=50)])[0]
    assert "Beta" in page and "Alpha" not in page and "Gamma" not in page
