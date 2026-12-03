/*
 * TankeBilliger card - Lovelace card for the TankeBilliger integration.
 * Served by the integration at /tankebilliger/tankebilliger-card.js
 * and loaded automatically on every dashboard.
 */

const CARD_TAG = "tankebilliger-card";
const EDITOR_TAG = "tankebilliger-card-editor";
const REPO_URL = "https://github.com/BetaHydri/tankebilliger";

const FUELS = {
  e5: { short: "E5", label: "Super E5", color: "#e53935", text: "#ffffff" },
  e10: { short: "E10", label: "Super E10", color: "#43a047", text: "#ffffff" },
  diesel: { short: "Diesel", label: "Diesel", color: "#fdd835", text: "#1f1f1f" },
};

const STRINGS = {
  en: {
    title: "Fuel prices",
    cheapest: "Cheapest nearby",
    cheaperThanAvg: "cheaper than average",
    average: "average",
    stations: "stations",
    since: "since",
    open: "Open",
    closed: "Closed",
    noData: "No open station with a price",
    missing: "Entity not found",
    myStations: "My stations",
    km: "km",
    source: "Source",
    unavailable: "Unavailable",
    openMap: "Open in maps",
    editorTitle: "Title",
    editorEntities: "Cheapest price sensors",
    editorStations: "Station price sensors",
    editorStyle: "Style",
    editorShowAverage: "Show average",
    editorShowAddress: "Show address",
    editorShowMap: "Link to maps",
    stylePylon: "Price pylon (dark)",
    stylePlain: "Plain (follows theme)",
  },
  de: {
    title: "Spritpreise",
    cheapest: "Günstigster in der Nähe",
    cheaperThanAvg: "günstiger als Durchschnitt",
    average: "Durchschnitt",
    stations: "Tankstellen",
    since: "seit",
    open: "Geöffnet",
    closed: "Geschlossen",
    noData: "Keine geöffnete Tankstelle mit Preis",
    missing: "Entität nicht gefunden",
    myStations: "Meine Tankstellen",
    km: "km",
    source: "Quelle",
    unavailable: "Nicht verfügbar",
    openMap: "In Karten öffnen",
    editorTitle: "Titel",
    editorEntities: "Sensoren \"Günstigster ...\"",
    editorStations: "Preissensoren von Tankstellen",
    editorStyle: "Stil",
    editorShowAverage: "Durchschnitt anzeigen",
    editorShowAddress: "Adresse anzeigen",
    editorShowMap: "Link zu Karten",
    stylePylon: "Preistafel (dunkel)",
    stylePlain: "Schlicht (folgt dem Theme)",
  },
};

const FALLBACK_ATTRIBUTION = "Preise: MTS-K über Tankerkönig (CC BY 4.0)";

const esc = (value) =>
  String(value ?? "").replace(
    /[&<>"']/g,
    (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]
  );

const isValue = (state) =>
  state && state.state !== "unavailable" && state.state !== "unknown" && state.state !== "";

/** Split 1.729 into the big part "1,72" and the superscript "9". */
function priceParts(value, decimal) {
  const thousandths = Math.round(Number(value) * 1000);
  const euros = Math.floor(thousandths / 1000);
  const cents = String(Math.floor((thousandths % 1000) / 10)).padStart(2, "0");
  return { main: `${euros}${decimal}${cents}`, sup: String(thousandths % 10) };
}

function renderPrice(value, decimal, unit = true) {
  const { main, sup } = priceParts(value, decimal);
  return `<span class="price-main">${main}</span><sup>${sup}</sup>${
    unit ? '<span class="unit">€/L</span>' : ""
  }`;
}

class TankeBilligerCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._config = null;
    this._hass = null;
    this.shadowRoot.addEventListener("click", (ev) => {
      const target = ev.target.closest("[data-entity]");
      if (target && this._hass) {
        this.dispatchEvent(
          new CustomEvent("hass-more-info", {
            detail: { entityId: target.dataset.entity },
            bubbles: true,
            composed: true,
          })
        );
      }
    });
  }

  static getConfigElement() {
    return document.createElement(EDITOR_TAG);
  }

  static getStubConfig(hass) {
    const entities = Object.values((hass && hass.states) || {})
      .filter((s) => s.entity_id.startsWith("sensor.") && s.attributes.fuel && "average" in s.attributes)
      .slice(0, 3)
      .map((s) => s.entity_id);
    return { entities, style: "pylon" };
  }

  setConfig(config) {
    const entities = config.entities || [];
    const stations = config.stations || [];
    if (!Array.isArray(entities) || !Array.isArray(stations)) {
      throw new Error("'entities' and 'stations' must be lists");
    }
    if (!entities.length && !stations.length) {
      throw new Error("Add at least one entry to 'entities' or 'stations'");
    }
    this._config = {
      style: "pylon",
      show_average: true,
      show_address: true,
      show_map_link: true,
      ...config,
      entities,
      stations,
    };
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    this._render();
  }

  getCardSize() {
    if (!this._config) return 3;
    const stationIds = new Set(this._config.stations);
    return 1 + this._config.entities.length * 2 + Math.ceil(stationIds.size / 2);
  }

  getGridOptions() {
    return { columns: 12, min_columns: 6, rows: "auto" };
  }

  get _lang() {
    const lang = (this._hass && (this._hass.locale?.language || this._hass.language)) || "en";
    return lang.toLowerCase().startsWith("de") ? "de" : "en";
  }

  get _decimal() {
    return this._lang === "de" ? "," : ".";
  }

  _time(iso) {
    if (!iso) return "";
    const date = new Date(iso);
    if (Number.isNaN(date.getTime())) return "";
    const lang = this._lang;
    const sameDay = date.toDateString() === new Date().toDateString();
    return sameDay
      ? date.toLocaleTimeString(lang, { hour: "2-digit", minute: "2-digit" })
      : date.toLocaleDateString(lang, { day: "2-digit", month: "2-digit" });
  }

  _number(value, digits = 1) {
    return Number(value).toLocaleString(this._lang, {
      minimumFractionDigits: digits,
      maximumFractionDigits: digits,
    });
  }

  _fuelTag(fuel) {
    const meta = FUELS[fuel] || { short: String(fuel || "?").toUpperCase(), color: "#607d8b", text: "#fff" };
    return `<span class="tag" style="background:${meta.color};color:${meta.text}">${esc(meta.short)}</span>`;
  }

  _mapLink(attrs, label) {
    const { latitude, longitude } = attrs;
    if (!this._config.show_map_link || latitude == null || longitude == null) {
      return esc(label);
    }
    const url = `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(latitude)},${encodeURIComponent(longitude)}`;
    return `<a href="${url}" target="_blank" rel="noopener noreferrer" title="${esc(
      STRINGS[this._lang].openMap
    )}">${esc(label)}</a>`;
  }

  _fuelRow(entityId) {
    const t = STRINGS[this._lang];
    const state = this._hass.states[entityId];
    if (!state) {
      return `<div class="row muted">${esc(t.missing)}: ${esc(entityId)}</div>`;
    }
    const a = state.attributes;
    const fuel = a.fuel;
    if (!isValue(state)) {
      return `<div class="row" data-entity="${esc(entityId)}">
        ${this._fuelTag(fuel)}
        <div class="info"><div class="station muted">${esc(
          state.state === "unavailable" ? t.unavailable : t.noData
        )}</div></div>
        <div class="price muted">–</div>
      </div>`;
    }

    const price = Number(state.state);
    const name = a.brand || a.station || "";
    const detail = [
      a.brand && a.station && a.station !== a.brand ? a.station : null,
      this._config.show_address ? a.address : null,
      a.distance_km != null ? `${this._number(a.distance_km, 1)} ${t.km}` : null,
    ]
      .filter(Boolean)
      .join(" · ");

    const chips = [];
    if (this._config.show_average && a.average != null) {
      const diff = (Number(a.average) - price) * 100;
      if (diff >= 0.05) {
        chips.push(`<span class="chip good">−${this._number(diff, 1)} ct ${esc(t.cheaperThanAvg)}</span>`);
      }
      chips.push(
        `<span class="chip">Ø ${renderPrice(a.average, this._decimal, false)} €/L</span>`
      );
    }
    if (a.stations != null) {
      chips.push(`<span class="chip">${esc(a.stations)} ${esc(t.stations)}</span>`);
    }
    const since = this._time(a.price_since);
    if (since) chips.push(`<span class="chip">${esc(t.since)} ${esc(since)}</span>`);

    return `<div class="row" data-entity="${esc(entityId)}">
        ${this._fuelTag(fuel)}
        <div class="info">
          <div class="station">${this._mapLink(a, name)}</div>
          <div class="meta">${esc(detail)}</div>
        </div>
        <div class="price">${renderPrice(price, this._decimal)}</div>
      </div>
      ${chips.length ? `<div class="chips">${chips.join("")}</div>` : ""}`;
  }

  _stationsSection() {
    const t = STRINGS[this._lang];
    const groups = new Map();
    for (const entityId of this._config.stations) {
      const state = this._hass.states[entityId];
      if (!state) continue;
      const key = state.attributes.station_id || entityId;
      if (!groups.has(key)) groups.set(key, []);
      groups.get(key).push(state);
    }
    if (!groups.size) return "";

    const best = {};
    for (const states of groups.values()) {
      for (const s of states) {
        if (isValue(s) && s.attributes.fuel) {
          const v = Number(s.state);
          best[s.attributes.fuel] = Math.min(best[s.attributes.fuel] ?? Infinity, v);
        }
      }
    }

    const cards = [...groups.values()].map((states) => {
      const a = states[0].attributes;
      const open = a.is_open;
      const prices = states
        .slice()
        .sort((x, y) => Object.keys(FUELS).indexOf(x.attributes.fuel) - Object.keys(FUELS).indexOf(y.attributes.fuel))
        .map((s) => {
          const fuel = s.attributes.fuel;
          const ok = isValue(s);
          const isBest = ok && Number(s.state) === best[fuel] && groups.size > 1;
          return `<div class="sprice${isBest ? " best" : ""}" data-entity="${esc(s.entity_id)}">
              ${this._fuelTag(fuel)}
              <span class="sprice-value">${ok ? renderPrice(Number(s.state), this._decimal, false) : "–"}</span>
            </div>`;
        })
        .join("");
      return `<div class="scard">
          <div class="shead">
            <div class="sname">${this._mapLink(a, a.station || a.brand || "")}</div>
            <span class="badge ${open ? "open" : "closed"}">${esc(open ? t.open : t.closed)}</span>
          </div>
          <div class="meta">${esc(
            [this._config.show_address ? a.address : null, a.distance_km != null ? `${this._number(a.distance_km, 1)} ${t.km}` : null]
              .filter(Boolean)
              .join(" · ")
          )}</div>
          <div class="sprices">${prices}</div>
        </div>`;
    });

    return `<div class="section-title">${esc(t.myStations)}</div><div class="sgrid">${cards.join("")}</div>`;
  }

  _attribution() {
    const ids = [...this._config.entities, ...this._config.stations];
    for (const id of ids) {
      const attribution = this._hass.states[id]?.attributes?.attribution;
      if (attribution) return attribution;
    }
    return FALLBACK_ATTRIBUTION;
  }

  _render() {
    if (!this._config || !this._hass) return;
    const t = STRINGS[this._lang];
    const title = this._config.title ?? t.title;
    const rows = this._config.entities.map((id) => this._fuelRow(id)).join("");
    const stations = this._stationsSection();
    const pylon = this._config.style !== "plain";

    this.shadowRoot.innerHTML = `
      <style>${CARD_CSS}</style>
      <ha-card class="${pylon ? "pylon" : "plain"}">
        <div class="head">
          <ha-icon icon="mdi:gas-station"></ha-icon>
          <span class="title">${esc(title)}</span>
        </div>
        ${rows ? `<div class="rows">${rows}</div>` : ""}
        ${stations}
        <div class="foot">${esc(this._attribution())}</div>
      </ha-card>`;
  }
}

const CARD_CSS = `
  :host { display: block; }
  ha-card { padding: 16px; overflow: hidden; }
  ha-card.pylon {
    --tb-text: #f5f7fa;
    --tb-muted: #9aa7b8;
    --tb-line: rgba(255, 255, 255, 0.10);
    --tb-chip: rgba(255, 255, 255, 0.08);
    --tb-card: rgba(255, 255, 255, 0.06);
    background: linear-gradient(160deg, #1f2937 0%, #111827 100%);
    color: var(--tb-text);
  }
  ha-card.plain {
    --tb-text: var(--primary-text-color);
    --tb-muted: var(--secondary-text-color);
    --tb-line: var(--divider-color);
    --tb-chip: var(--secondary-background-color);
    --tb-card: var(--secondary-background-color);
  }
  .head { display: flex; align-items: center; gap: 10px; margin-bottom: 8px; color: var(--tb-text); }
  .head ha-icon { --mdc-icon-size: 26px; color: #fdd835; }
  .title { font-size: 1.2em; font-weight: 600; letter-spacing: 0.2px; }
  .rows { display: flex; flex-direction: column; }
  .row {
    display: grid;
    grid-template-columns: auto 1fr auto;
    align-items: center;
    gap: 12px;
    padding: 10px 0 4px;
    cursor: pointer;
  }
  .row.muted { cursor: default; }
  .tag {
    display: inline-flex; align-items: center; justify-content: center;
    min-width: 44px; padding: 4px 8px; border-radius: 999px;
    font-size: 0.8em; font-weight: 700; letter-spacing: 0.4px;
  }
  .info { min-width: 0; }
  .station { font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .station a, .sname a { color: inherit; text-decoration: none; }
  .station a:hover, .sname a:hover { text-decoration: underline; }
  .meta { color: var(--tb-muted); font-size: 0.85em; }
  .price { font-variant-numeric: tabular-nums; white-space: nowrap; text-align: right; }
  .price .price-main { font-size: 2.3em; font-weight: 700; line-height: 1; }
  .price sup { font-size: 1.2em; font-weight: 700; margin-left: 1px; vertical-align: top; position: relative; top: 2px; }
  .unit { color: var(--tb-muted); font-size: 0.8em; margin-left: 4px; }
  .muted { color: var(--tb-muted); }
  .chips { display: flex; flex-wrap: wrap; gap: 6px; padding: 2px 0 10px; border-bottom: 1px solid var(--tb-line); }
  .rows > .chips:last-child { border-bottom: none; }
  .chip {
    background: var(--tb-chip); color: var(--tb-muted);
    border-radius: 999px; padding: 2px 10px; font-size: 0.78em; white-space: nowrap;
  }
  .chip sup { font-size: 0.7em; }
  .chip.good { background: rgba(67, 160, 71, 0.22); color: #66bb6a; font-weight: 600; }
  .section-title {
    margin: 14px 0 8px; font-size: 0.8em; font-weight: 600;
    text-transform: uppercase; letter-spacing: 1px; color: var(--tb-muted);
  }
  .sgrid { display: grid; grid-template-columns: repeat(auto-fill, minmax(190px, 1fr)); gap: 10px; }
  .scard { background: var(--tb-card); border-radius: 12px; padding: 10px 12px; }
  .scard .meta { white-space: normal; }
  .shead { display: flex; justify-content: space-between; align-items: center; gap: 8px; }
  .sname { font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .badge { font-size: 0.7em; font-weight: 700; padding: 2px 8px; border-radius: 999px; white-space: nowrap; }
  .badge.open { background: rgba(67, 160, 71, 0.22); color: #66bb6a; }
  .badge.closed { background: rgba(229, 57, 53, 0.22); color: #ef5350; }
  .sprices { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 8px; }
  .sprice {
    display: flex; align-items: center; gap: 6px; cursor: pointer;
    padding: 3px 8px 3px 4px; border-radius: 999px; border: 1px solid transparent;
  }
  .sprice.best { border-color: #66bb6a; }
  .sprice .tag { min-width: 0; padding: 2px 7px; font-size: 0.7em; }
  .sprice-value { font-variant-numeric: tabular-nums; font-weight: 700; font-size: 1.1em; }
  .sprice-value sup { font-size: 0.75em; }
  .foot { margin-top: 12px; font-size: 0.7em; color: var(--tb-muted); }
`;

class TankeBilligerCardEditor extends HTMLElement {
  constructor() {
    super();
    this._config = {};
    this._hass = null;
    this._form = null;
  }

  set hass(hass) {
    this._hass = hass;
    if (this._form) this._form.hass = hass;
  }

  setConfig(config) {
    this._config = config;
    this._ensureForm();
    this._form.data = config;
  }

  _ensureForm() {
    if (this._form) return;
    const form = document.createElement("ha-form");
    form.hass = this._hass;
    form.computeLabel = (schema) => this._label(schema.name);
    form.addEventListener("value-changed", (ev) => {
      ev.stopPropagation();
      this._config = { ...this._config, ...ev.detail.value };
      this.dispatchEvent(
        new CustomEvent("config-changed", {
          detail: { config: this._config },
          bubbles: true,
          composed: true,
        })
      );
    });
    this._form = form;
    this._updateSchema();
    this.appendChild(form);
  }

  _label(name) {
    const lang =
      ((this._hass && (this._hass.locale?.language || this._hass.language)) || "en")
        .toLowerCase()
        .startsWith("de")
        ? "de"
        : "en";
    const t = STRINGS[lang];
    return (
      {
        title: t.editorTitle,
        entities: t.editorEntities,
        stations: t.editorStations,
        style: t.editorStyle,
        show_average: t.editorShowAverage,
        show_address: t.editorShowAddress,
        show_map_link: t.editorShowMap,
      }[name] || name
    );
  }

  _updateSchema() {
    const lang =
      ((this._hass && (this._hass.locale?.language || this._hass.language)) || "en")
        .toLowerCase()
        .startsWith("de")
        ? "de"
        : "en";
    const t = STRINGS[lang];
    const picker = { entity: { multiple: true, domain: "sensor", integration: "tankebilliger" } };
    this._form.schema = [
      { name: "title", selector: { text: {} } },
      { name: "entities", selector: picker },
      { name: "stations", selector: picker },
      {
        name: "style",
        selector: {
          select: {
            mode: "dropdown",
            options: [
              { value: "pylon", label: t.stylePylon },
              { value: "plain", label: t.stylePlain },
            ],
          },
        },
      },
      {
        type: "grid",
        name: "",
        schema: [
          { name: "show_average", selector: { boolean: {} } },
          { name: "show_address", selector: { boolean: {} } },
          { name: "show_map_link", selector: { boolean: {} } },
        ],
      },
    ];
  }
}

if (!customElements.get(CARD_TAG)) customElements.define(CARD_TAG, TankeBilligerCard);
if (!customElements.get(EDITOR_TAG)) customElements.define(EDITOR_TAG, TankeBilligerCardEditor);

window.customCards = window.customCards || [];
if (!window.customCards.some((card) => card.type === CARD_TAG)) {
  window.customCards.push({
    type: CARD_TAG,
    name: "TankeBilliger",
    description: "Cheapest fuel prices and favourite stations / Günstigste Spritpreise und Lieblingstankstellen",
    preview: true,
    documentationURL: REPO_URL,
  });
}
