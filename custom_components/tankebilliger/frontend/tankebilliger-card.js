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
  petrol95: { short: "95", label: "Super 95", color: "#00897b", text: "#ffffff" },
  petrol98: { short: "98", label: "Super 98", color: "#8e24aa", text: "#ffffff" },
  petrol100: { short: "100", label: "Super 100", color: "#5e35b1", text: "#ffffff" },
  diesel: { short: "Diesel", label: "Diesel", color: "#fdd835", text: "#1f1f1f" },
  diesel_premium: { short: "Diesel+", label: "Premium diesel", color: "#6d4c41", text: "#ffffff" },
  hvo: { short: "HVO", label: "HVO", color: "#2e7d32", text: "#ffffff" },
  lpg: { short: "LPG", label: "LPG", color: "#546e7a", text: "#ffffff" },
  e85: { short: "E85", label: "E85", color: "#7cb342", text: "#1f1f1f" },
};

// Markers within this distance of the opened station stay in view when the fuel type changes.
const MAP_STAY_KM = 10;

// Unit of the price sensors (e.g. "€/L" or "DKK/L"), taken from the first sensor the card shows.
let priceUnit = "€/L";
const minorUnit = () => (priceUnit.startsWith("DKK") ? "øre" : "ct");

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
    openMap: "Show on map",
    emptyHint: "Select at least one sensor in the card editor.",
    showAll: "Show all",
    close: "Close",
    externalMap: "Open in Google Maps",
    navigate: "Navigate to the station",
    closesAt: "Closes at",
    opensAt: "Opens at",
    open24: "24/7",
    wasPrice: "Was",
    changedAt: "changed",
    nearbyOf: "Near",
    nearbyEmpty: "No open station with a price within the radius",
    nearbyWaiting: "Waiting for the position of the tracker",
    noTracker: "Sensor unavailable or no tracker set in the integration options",
    sortPrice: "Price",
    sortDistance: "Distance",
    sortBy: "Sort by",
    chargersOf: "Charging stations near",
    chargersEmpty: "No charging station within the radius",
    chargersNoMatch: "No charging station with these connector types among the nearest",
    points: "points",
    connectorsLabel: "Connectors",
    operatorLabel: "Operator",
    costLabel: "Cost",
    accessLabel: "Access",
    priceSince: "Price since",
    editorChargers: "Charging stations sensor",
    editorChargerCount: "Charging stations shown",
    editorChargerMinPower: "Minimum power in kW (50 = fast chargers only)",
    editorChargerTypes: "Connector types (empty = all)",
    helpEntities: "One sensor per fuel type: the cheapest station of the search area.",
    helpStations: "Price sensors of single stations you picked, for example your favourite one.",
    helpNearby: "Cheapest stations around your tracker. Needs the nearby search in the integration options.",
    helpChargers: "List of charging stations around the tracker. Needs the option to show charging stations.",
    helpChargerCount: "Up to 10. The sensor always has the 12 nearest.",
    helpChargerTypes: "Only charging stations with at least one connector of these types, for example CCS or Type 2. Case does not matter. The filter applies to the 12 nearest sites.",
    editorStationsCollapsed: "Stations collapsed at start",
    editorNearbyCollapsed: "Nearby search collapsed at start",
    editorChargersCollapsed: "Charging stations collapsed at start",
    editorNearby: "Nearby price sensors",
    editorNearbyCount: "Stations per fuel type (nearby)",
    editorNearbySort: "Nearby list sorted by",
    editorShowHours: "Show opening hours",
    editorShowTrend: "Show price trend arrow",
    editorTitle: "Title",
    editorEntities: "Cheapest price sensors",
    editorStations: "Station price sensors",
    editorStyle: "Style",
    editorShowAverage: "Show average",
    editorShowAddress: "Show address",
    editorShowMap: "Show on map",
    editorShowNav: "Show navigation link",
    editorNavProvider: "Navigation app",
    providerAuto: "Automatic (Apple Maps on iPhone and iPad)",
    providerGoogle: "Google Maps",
    providerApple: "Apple Maps",
    editorMapLabel: "Map marker shows",
    labelState: "Price",
    labelIcon: "Gas station icon",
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
    openMap: "Auf Karte zeigen",
    emptyHint: "Wähle im Karteneditor mindestens einen Sensor aus.",
    showAll: "Alle anzeigen",
    close: "Schließen",
    externalMap: "In Google Maps öffnen",
    navigate: "Zur Tankstelle navigieren",
    closesAt: "Schließt um",
    opensAt: "Öffnet um",
    open24: "24/7",
    wasPrice: "Vorher",
    changedAt: "geändert",
    nearbyOf: "In der Nähe von",
    nearbyEmpty: "Keine geöffnete Tankstelle mit Preis im Umkreis",
    nearbyWaiting: "Warte auf die Position des Trackers",
    noTracker: "Sensor nicht verfügbar oder kein Tracker in den Integrationsoptionen gesetzt",
    sortPrice: "Preis",
    sortDistance: "Entfernung",
    sortBy: "Sortieren nach",
    chargersOf: "Ladestationen in der Nähe von",
    chargersEmpty: "Keine Ladestation im Umkreis",
    chargersNoMatch: "Keine Ladestation mit diesen Steckertypen unter den nächsten",
    points: "Ladepunkte",
    connectorsLabel: "Anschlüsse",
    operatorLabel: "Betreiber",
    costLabel: "Kosten",
    accessLabel: "Zugang",
    priceSince: "Preis seit",
    editorChargers: "Sensor Ladestationen",
    editorChargerCount: "Angezeigte Ladestationen",
    editorChargerMinPower: "Mindestleistung in kW (50 = nur Schnelllader)",
    editorChargerTypes: "Steckertypen (leer = alle)",
    helpEntities: "Ein Sensor pro Kraftstoff: die günstigste Tankstelle im Suchgebiet.",
    helpStations: "Preissensoren einzelner Tankstellen, die Sie ausgewählt haben, z. B. Ihre Lieblingstankstelle.",
    helpNearby: "Günstigste Tankstellen rund um Ihren Tracker. Benötigt die Umkreissuche in den Integrationsoptionen.",
    helpChargers: "Liste der Ladestationen rund um den Tracker. Benötigt die Option Ladestationen anzeigen.",
    helpChargerCount: "Bis zu 10. Der Sensor enthält immer die 12 nächsten.",
    helpChargerTypes: "Nur Ladestationen mit mindestens einem Anschluss dieser Typen, zum Beispiel CCS oder Type 2. Groß-/Kleinschreibung ist egal. Der Filter gilt für die 12 nächsten Standorte.",
    editorStationsCollapsed: "Tankstellen zu Beginn eingeklappt",
    editorNearbyCollapsed: "Umkreissuche zu Beginn eingeklappt",
    editorChargersCollapsed: "Ladestationen zu Beginn eingeklappt",
    editorNearby: "Preissensoren in der Nähe",
    editorNearbyCount: "Tankstellen pro Kraftstoff (Umkreis)",
    editorNearbySort: "Umkreisliste sortiert nach",
    editorShowHours: "Öffnungszeiten anzeigen",
    editorShowTrend: "Preis-Trendpfeil anzeigen",
    editorTitle: "Titel",
    editorEntities: "Sensoren \"Günstigster ...\"",
    editorStations: "Preissensoren von Tankstellen",
    editorStyle: "Stil",
    editorShowAverage: "Durchschnitt anzeigen",
    editorShowAddress: "Adresse anzeigen",
    editorShowMap: "Auf Karte zeigen",
    editorShowNav: "Navigations-Link anzeigen",
    editorNavProvider: "Navigations-App",
    providerAuto: "Automatisch (Apple Karten auf iPhone und iPad)",
    providerGoogle: "Google Maps",
    providerApple: "Apple Karten",
    editorMapLabel: "Marker auf der Karte zeigt",
    labelState: "Preis",
    labelIcon: "Tankstellen-Symbol",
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

/** Kind of a connector name, so "Type 2" does not also match "CCS (Type 2)". */
function connectorKind(name) {
  const text = String(name ?? "").toLowerCase();
  if (/ccs|combo/.test(text)) return "ccs";
  if (text.includes("chademo")) return "chademo";
  if (text.includes("tesla")) return "tesla";
  if (/schuko|cee 7/.test(text)) return "schuko";
  if (/(type|typ)\s*2/.test(text)) return "type2";
  if (/(type|typ)\s*1|j1772/.test(text)) return "type1";
  return "";
}

/** True when no type is wanted, or at least one connector is of a wanted type (case-insensitive). */
function chargerMatchesTypes(connectors, wanted) {
  const terms = (wanted || []).map((w) => String(w).trim().toLowerCase()).filter(Boolean);
  if (!terms.length) return true;
  return (connectors || []).some((c) => {
    const name = String(c.type ?? "").toLowerCase();
    const kind = connectorKind(name);
    return terms.some((term) => {
      const wantedKind = connectorKind(term);
      return wantedKind ? wantedKind === kind : name.includes(term);
    });
  });
}

/** Split 1.729 into the big part "1,72" and the superscript "9". */
function priceParts(value, decimal) {
  const thousandths = Math.round(Number(value) * 1000);
  const euros = Math.floor(thousandths / 1000);
  const cents = String(Math.floor((thousandths % 1000) / 10)).padStart(2, "0");
  return {
    main: `${euros}${decimal}${cents}`,
    // Prices of 10 or more (Danish kroner) have two decimals, no superscript.
    sup: euros >= 10 ? "" : String(thousandths % 10),
  };
}

function renderPrice(value, decimal, unit = true) {
  const { main, sup } = priceParts(value, decimal);
  return `<span class="price-main">${main}</span><sup>${sup}</sup>${
    unit ? `<span class="unit">${esc(priceUnit)}</span>` : ""
  }`;
}

class TankeBilligerCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this.shadowRoot.innerHTML = `<style>${CARD_CSS}</style><div id="content"></div><div id="dialog"></div>`;
    this._content = this.shadowRoot.getElementById("content");
    this._dialog = this.shadowRoot.getElementById("dialog");
    this._config = null;
    this._hass = null;
    this._mapCard = null;
    this._open = {};
    this.shadowRoot.addEventListener(
      "toggle",
      (ev) => {
        const key = ev.target.dataset && ev.target.dataset.section;
        if (key) this._open[key] = ev.target.open;
      },
      true
    );
    this._onKey = (ev) => {
      if (ev.key === "Escape") this._closeMap();
    };
    // A click on a map marker shows our details instead of the history dialog of Home Assistant.
    this._dialog.addEventListener("hass-more-info", (ev) => {
      const id = ev.detail && ev.detail.entityId;
      if (!this._mapCard || !id || !id.startsWith("geo_location.")) return;
      ev.stopPropagation();
      this._showDetail(id);
    });
    this.shadowRoot.addEventListener("click", (ev) => {
      if (ev.target.closest("[data-nav]")) {
        ev.stopPropagation();
        return;
      }
      const sortBtn = ev.target.closest("[data-nearby-sort]");
      if (sortBtn) {
        ev.stopPropagation();
        this._nearbySort = sortBtn.dataset.nearbySort;
        this._render();
        return;
      }
      const mapLink = ev.target.closest("[data-map]");
      if (mapLink) {
        ev.preventDefault();
        ev.stopPropagation();
        this._openMap(mapLink.dataset.map, false, null, mapLink.dataset.station || null);
        return;
      }
      const chargerLink = ev.target.closest("[data-charger-map]");
      if (chargerLink) {
        ev.preventDefault();
        ev.stopPropagation();
        this._openChargerMap(chargerLink.dataset.chargerMap);
        return;
      }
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
    const found = sensorGroups(hass);
    const config = { entities: found.entities.slice(0, 3), style: "pylon" };
    if (found.nearby.length) config.nearby = found.nearby;
    if (found.chargers.length) config.chargers = found.chargers.slice(0, 1);
    return config;
  }

  setConfig(config) {
    const entities = config.entities || [];
    const stations = config.stations || [];
    const nearby = config.nearby || [];
    const chargers = config.chargers || [];
    const chargerTypes = Array.isArray(config.charger_types)
      ? config.charger_types
      : config.charger_types
        ? [config.charger_types]
        : [];
    if (
      !Array.isArray(entities) ||
      !Array.isArray(stations) ||
      !Array.isArray(nearby) ||
      !Array.isArray(chargers)
    ) {
      throw new Error("'entities', 'stations', 'nearby' and 'chargers' must be lists");
    }
    this._config = {
      style: "pylon",
      show_average: true,
      show_address: true,
      show_map_link: true,
      show_navigation: false,
      navigation_provider: "auto",
      show_hours: true,
      show_trend: true,
      trend_hours: 24,
      nearby_count: 3,
      nearby_sort: "price",
      charger_count: 3,
      charger_min_power: 0,
      stations_collapsed: false,
      nearby_collapsed: false,
      chargers_collapsed: false,
      ...config,
      entities,
      stations,
      nearby,
      chargers,
      charger_types: chargerTypes,
    };
    this._open = {};
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    this._detectUnit();
    if (this._mapCard) this._mapCard.hass = hass;
    this._checkTrend();
    this._render();
  }

  disconnectedCallback() {
    clearTimeout(this._trendTimer);
    this._closeMap();
  }

  _detectUnit() {
    const cfg = this._config;
    if (!cfg) return;
    for (const id of [...cfg.entities, ...cfg.stations, ...cfg.nearby]) {
      const unit = this._hass.states[id]?.attributes.unit_of_measurement;
      if (unit) {
        priceUnit = unit;
        return;
      }
    }
  }

  getCardSize() {
    if (!this._config) return 3;
    const stationIds = new Set(this._config.stations);
    return 1 + this._config.entities.length * 2 + Math.ceil(stationIds.size / 2) + this._config.nearby.length * 3 + this._config.chargers.length * 3;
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

  /** Section with a clickable title; `<key>_collapsed` sets the initial state, a click overrides it. */
  _collapsible(key, iconHtml, title, hintHtml, bodyHtml) {
    const open = this._open[key] ?? !this._config[`${key}_collapsed`];
    return `<details class="sect" data-section="${key}"${open ? " open" : ""}>
      <summary class="section-title">
        <span class="stitle">${iconHtml}${esc(title)}</span>
        ${hintHtml ? `<span class="shint">${hintHtml}</span>` : ""}
        <ha-icon class="chev" icon="mdi:chevron-down"></ha-icon>
      </summary>
      ${bodyHtml}
    </details>`;
  }

  _fuelTag(fuel) {
    const meta = FUELS[fuel] || { short: String(fuel || "?").toUpperCase(), color: "#607d8b", text: "#fff" };
    return `<span class="tag" style="background:${meta.color};color:${meta.text}">${esc(meta.short)}</span>`;
  }

  _pos(attrs) {
    const lat = attrs.latitude ?? attrs.station_latitude;
    const lon = attrs.longitude ?? attrs.station_longitude;
    return lat == null || lon == null ? null : { lat, lon };
  }

  /** Highest listed power per current type, fastest first, e.g. [{current: "DC", kw: 150}, {current: "AC", kw: 22}]. */
  _powerByCurrent(connectors) {
    const best = {};
    for (const x of connectors || []) {
      if (!x.power_kw) continue;
      const cur = /^DC/i.test(x.current || "") ? "DC" : /^AC/i.test(x.current || "") ? "AC" : "";
      best[cur] = Math.max(best[cur] || 0, x.power_kw);
    }
    return ["DC", "AC", ""].filter((k) => best[k]).map((k) => ({ current: k, kw: best[k] }));
  }

  /** Price trend from the recorder history: the last change of the price within `trend_hours`. */
  _checkTrend() {
    if (!this._config || !this._config.show_trend || !this._hass) return;
    this._trendSeen = this._trendSeen || {};
    const ids = [...this._config.entities, ...this._config.stations];
    const stale = ids.filter(
      (id) =>
        this._hass.states[id] &&
        (!(id in this._trendSeen) || this._trendSeen[id] !== this._hass.states[id].last_changed)
    );
    if (!stale.length) return;
    for (const id of stale) this._trendSeen[id] = this._hass.states[id].last_changed;
    clearTimeout(this._trendTimer);
    this._trendTimer = setTimeout(() => this._loadTrend(ids), 500);
  }

  async _loadTrend(ids) {
    const hours = Number(this._config.trend_hours) || 24;
    const known = ids.filter((id) => this._hass.states[id]);
    if (!known.length) return;
    let result;
    try {
      result = await this._hass.callWS({
        type: "history/history_during_period",
        start_time: new Date(Date.now() - hours * 3600e3).toISOString(),
        end_time: new Date().toISOString(),
        entity_ids: known,
        include_start_time_state: true,
        significant_changes_only: false,
        minimal_response: true,
        no_attributes: true,
      });
    } catch (err) {
      return;
    }
    const trend = {};
    for (const id of known) {
      const runs = [];
      for (const entry of result?.[id] || []) {
        const value = Number(entry.s);
        if (entry.s === "" || !Number.isFinite(value)) continue;
        if (!runs.length || runs[runs.length - 1].value !== value) {
          runs.push({ value, time: entry.lu ?? entry.lc });
        }
      }
      if (runs.length < 2) continue;
      const cur = runs[runs.length - 1];
      const prev = runs[runs.length - 2];
      trend[id] = {
        dir: cur.value > prev.value ? "up" : "down",
        cur: cur.value,
        prev: prev.value,
        time: cur.time,
      };
    }
    this._trend = trend;
    this._render();
  }

  _trendBadge(entityId) {
    const tr = this._config.show_trend && this._trend && this._trend[entityId];
    if (!tr) return "";
    const t = STRINGS[this._lang];
    const up = tr.dir === "up";
    const diff = Math.abs(tr.cur - tr.prev) * 100;
    const when = typeof tr.time === "number" ? this._time(new Date(tr.time * 1000).toISOString()) : "";
    const title = `${up ? "+" : "−"}${this._number(diff, 1)} ${minorUnit()} · ${t.wasPrice} ${this._number(
      tr.prev,
      3
    )} ${priceUnit}${when ? ` · ${t.changedAt} ${when}` : ""}`;
    return `<span class="trend ${up ? "up" : "down"}" title="${esc(title)}">${up ? "▲" : "▼"}</span>`;
  }

  /** Opening state of a station in Germany: 24/7, closes at HH:MM, or opens at HH:MM. */
  _hoursInfo(attrs, isOpen) {
    if (!this._config.show_hours) return null;
    if (attrs.open_24h) return { kind: "24h" };
    const ranges = Array.isArray(attrs.opening_hours) ? attrs.opening_hours : [];
    if (!ranges.length) return null;
    const days = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"];
    const parts = Object.fromEntries(
      new Intl.DateTimeFormat("en-GB", {
        timeZone: "Europe/Berlin",
        weekday: "short",
        hour: "2-digit",
        minute: "2-digit",
        hourCycle: "h23",
      })
        .formatToParts(new Date())
        .map((p) => [p.type, p.value])
    );
    const today = parts.weekday.slice(0, 3).toLowerCase();
    const yesterday = days[(days.indexOf(today) + 6) % 7];
    const now = Number(parts.hour) * 60 + Number(parts.minute);
    const minutes = (s) => {
      const [h, m] = String(s).split(":").map(Number);
      return h * 60 + m;
    };
    const format = (m) => {
      const x = ((m % 1440) + 1440) % 1440;
      return `${String(Math.floor(x / 60)).padStart(2, "0")}:${String(x % 60).padStart(2, "0")}`;
    };
    const spans = [];
    for (const r of ranges) {
      const open = minutes(r.open);
      let close = minutes(r.close);
      const wraps = close <= open;
      if (r.days.includes(today)) spans.push({ open, close: wraps ? close + 1440 : close });
      if (wraps && r.days.includes(yesterday)) spans.push({ open: open - 1440, close });
    }
    if (isOpen) {
      const cur = spans.find((s) => s.open <= now && now < s.close);
      return cur ? { kind: "closes", time: format(cur.close) } : null;
    }
    const next = spans.filter((s) => s.open > now).sort((a, b) => a.open - b.open)[0];
    return next ? { kind: "opens", time: format(next.open) } : null;
  }

  _hoursBadge(attrs, isOpen) {
    const t = STRINGS[this._lang];
    const info = this._hoursInfo(attrs, isOpen);
    if (info?.kind === "24h") return `<span class="badge open24">${esc(t.open24)}</span>`;
    if (info?.kind === "closes") return `<span class="badge open">${esc(t.closesAt)} ${info.time}</span>`;
    if (info?.kind === "opens") return `<span class="badge closed">${esc(t.opensAt)} ${info.time}</span>`;
    return `<span class="badge ${isOpen ? "open" : "closed"}">${esc(isOpen ? t.open : t.closed)}</span>`;
  }

  /** Opens turn-by-turn directions in Google or Apple Maps (the Maps app on phones); only on click. */
  _navLink(attrs, force = false) {
    if (!force && !this._config.show_navigation) return "";
    const pos = this._pos(attrs);
    const destination = pos ? `${pos.lat},${pos.lon}` : attrs.address;
    if (!destination) return "";
    const provider = this._config.navigation_provider;
    const ios =
      /iPad|iPhone|iPod/.test(navigator.userAgent) ||
      (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);
    const url =
      provider === "apple" || (provider !== "google" && ios)
        ? `https://maps.apple.com/?daddr=${encodeURIComponent(destination)}&dirflg=d`
        : `https://www.google.com/maps/dir/?api=1&destination=${encodeURIComponent(
            destination
          )}&travelmode=driving`;
    const title = esc(STRINGS[this._lang].navigate);
    return `<a class="nav" data-nav href="${esc(url)}" target="_blank" rel="noopener noreferrer" title="${title}" aria-label="${title}"><ha-icon icon="mdi:navigation-variant"></ha-icon></a>`;
  }

  _mapLink(attrs, label, entityId, stationId = null) {
    if (!this._config.show_map_link || !this._pos(attrs)) {
      return esc(label);
    }
    const station = stationId ? ` data-station="${esc(stationId)}"` : "";
    return `<a href="#" data-map="${esc(entityId)}"${station} title="${esc(
      STRINGS[this._lang].openMap
    )}">${esc(label)}</a>`;
  }

  _geoIds() {
    const states = this._hass.states;
    return Object.keys(states).filter(
      (id) => id.startsWith("geo_location.") && states[id].attributes.source === "tankebilliger"
    );
  }

  /** Fuel types that have map markers (or, without markers, price sensors with a position). */
  _mapFuels() {
    const states = this._hass.states;
    const found = new Set();
    for (const id of this._geoIds()) found.add(states[id].attributes.fuel);
    if (!found.size) {
      for (const id of [...this._config.entities, ...this._config.stations]) {
        const a = states[id]?.attributes;
        if (a && a.latitude != null && a.longitude != null) found.add(a.fuel);
      }
    }
    return Object.keys(FUELS).filter((f) => found.has(f));
  }

  /** The tracker or the home zone closest to a position, so the map stays in that area when the fuel changes. */
  _mapAnchor(pos) {
    const states = this._hass.states;
    const ids = new Set(states["zone.home"] ? ["zone.home"] : []);
    for (const id of [...this._config.nearby, ...this._config.chargers]) {
      const tracker = states[id]?.attributes?.tracker;
      if (tracker && states[tracker]) ids.add(tracker);
    }
    let best = null;
    let bestKm = Infinity;
    for (const id of ids) {
      const p = this._pos(states[id].attributes);
      const km = p ? this._km(pos, p) : Infinity;
      if (km < bestKm) {
        best = id;
        bestKm = km;
      }
    }
    return best;
  }

  _km(a, b) {
    const rad = Math.PI / 180;
    const h =
      Math.sin(((b.lat - a.lat) * rad) / 2) ** 2 +
      Math.cos(a.lat * rad) * Math.cos(b.lat * rad) * Math.sin(((b.lon - a.lon) * rad) / 2) ** 2;
    return 12742 * Math.asin(Math.sqrt(h));
  }

  /** One marker per station for the chosen fuel: geo_location marker if present, else a price sensor. */
  _mapEntities(focusId, showAll, fuel, stationId = null, pos = null) {
    const states = this._hass.states;
    const stationOf = (id) => states[id]?.attributes?.station_id || id;
    const focusStation = stationId || stationOf(focusId);
    const byStation = new Map();

    for (const id of this._geoIds()) {
      if (states[id].attributes.fuel === fuel) byStation.set(stationOf(id), { id, geo: true });
    }

    for (const id of [...this._config.entities, ...this._config.stations]) {
      const a = states[id]?.attributes;
      if (!a || a.fuel !== fuel || a.latitude == null || a.longitude == null) continue;
      const key = stationOf(id);
      if (!byStation.has(key)) byStation.set(key, { id, geo: false });
    }

    const label = this._config.map_label === "icon" ? "icon" : "state";
    let focusEntity = null;
    const entities = [...byStation.entries()].map(([key, { id, geo }]) => {
      if (key === focusStation) focusEntity = id;
      return {
        entity: id,
        ...(geo ? {} : { label_mode: label }),
        focus: showAll || key === focusStation,
      };
    });
    if (states["zone.home"]) entities.push({ entity: "zone.home", focus: false });
    for (const id of [...this._config.nearby, ...this._config.chargers]) {
      const tracker = states[id]?.attributes?.tracker;
      if (tracker && states[tracker] && !entities.some((e) => e.entity === tracker)) {
        entities.push({ entity: tracker, focus: false });
      }
    }
    if (this._config.chargers.length) {
      for (const id of this._geoIds()) {
        if (states[id].attributes.charger) entities.push({ entity: id, focus: false });
      }
    }
    // The station has no marker for this fuel: stay where it was opened, not at home.
    if (!showAll && !focusEntity && pos) {
      let found = false;
      for (const e of entities) {
        const p = this._pos(states[e.entity]?.attributes || {});
        if (p && !e.entity.startsWith("zone.") && this._km(pos, p) <= MAP_STAY_KM) {
          e.focus = true;
          found = true;
        }
      }
      const anchor = found ? null : this._mapAnchor(pos);
      if (anchor) {
        const existing = entities.find((e) => e.entity === anchor);
        if (existing) existing.focus = true;
        else entities.push({ entity: anchor, focus: true });
      }
    }
    return { entities, focusEntity };
  }

  async _openMap(entityId, showAll = false, fuel = null, stationId = null) {
    const state = this._hass.states[entityId];
    if (!state) return;
    const t = STRINGS[this._lang];
    const a = state.attributes;
    // A station of the nearby list: show that one, not the cheapest of the sensor.
    const entry =
      stationId && Array.isArray(a.nearby_stations)
        ? a.nearby_stations.find((s) => s.station_id === stationId)
        : null;
    const info = entry || a;
    const fuels = this._mapFuels();
    const chosen = fuels.includes(fuel) ? fuel : fuels.includes(a.fuel) ? a.fuel : fuels[0];
    const title = info.station || info.brand || state.attributes.friendly_name || "";
    const pos = this._pos(info) || { lat: 0, lon: 0 };
    const external = `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(pos.lat)},${encodeURIComponent(pos.lon)}`;
    const fuelButtons =
      fuels.length > 1
        ? `<div class="dfuels">${fuels
            .map((f) => {
              const meta = FUELS[f];
              const active = f === chosen;
              return `<button class="fbtn${active ? " active" : ""}" data-fuel="${f}" style="${
                active ? `background:${meta.color};color:${meta.text};border-color:${meta.color}` : ""
              }">${esc(meta.short)}</button>`;
            })
            .join("")}</div>`
        : "";
    this._dialog.innerHTML = `
      <div class="backdrop" data-close>
        <div class="dialog" role="dialog" aria-modal="true" aria-label="${esc(title)}">
          <div class="dhead">
            <ha-icon icon="mdi:gas-station"></ha-icon>
            <div class="dtitle">${esc(title)}<div class="meta">${esc(info.address || "")}</div></div>
            <button class="dbtn" data-toggle-all>${esc(showAll ? t.openMap : t.showAll)}</button>
            <button class="dbtn" data-close aria-label="${esc(t.close)}" title="${esc(t.close)}">
              <ha-icon icon="mdi:close"></ha-icon>
            </button>
          </div>
          ${fuelButtons}
          <div class="dmap" id="dmap"></div>
          <div class="dfoot"><a href="${external}" target="_blank" rel="noopener noreferrer">${esc(t.externalMap)}</a></div>
        </div>
      </div>`;
    const backdrop = this._dialog.querySelector(".backdrop");
    backdrop.addEventListener("click", (ev) => {
      const fuelBtn = ev.target.closest("[data-fuel]");
      if (fuelBtn) {
        this._openMap(entityId, showAll, fuelBtn.dataset.fuel, stationId);
      } else if (ev.target.closest("[data-toggle-all]")) {
        this._openMap(entityId, !showAll, chosen, stationId);
      } else if (ev.target === backdrop || ev.target.closest("button[data-close]")) {
        this._closeMap();
      }
    });
    document.removeEventListener("keydown", this._onKey);
    document.addEventListener("keydown", this._onKey);
    const { entities: mapEntities, focusEntity } = this._mapEntities(
      entityId,
      showAll,
      chosen,
      stationId,
      this._pos(info)
    );
    await this._mountMap(mapEntities, external, focusEntity);
  }

  /** Map of one charging site: all charging markers, the clicked one in focus. */
  async _openChargerMap(chargerId, current = "") {
    const states = this._hass.states;
    const t = STRINGS[this._lang];
    const allGeo = this._geoIds().filter((id) => states[id].attributes.charger);
    const focusId = allGeo.find((id) => states[id].attributes.id === chargerId);
    if (!focusId) return;
    const hasCurrent = (id, cur) =>
      (states[id].attributes.connectors || []).some((x) => (x.current || "").toUpperCase().startsWith(cur));
    const kinds = ["DC", "AC"].filter((cur) => allGeo.some((id) => hasCurrent(id, cur)));
    const chosen = kinds.includes(current) ? current : "";
    const geo = chosen ? allGeo.filter((id) => id === focusId || hasCurrent(id, chosen)) : allGeo;
    const a = states[focusId].attributes;
    const title = a.name || a.operator || "";
    const pos = this._pos(a) || { lat: 0, lon: 0 };
    const external = `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(pos.lat)},${encodeURIComponent(pos.lon)}`;
    // Only offered when the data lists both AC and DC connectors.
    const currentButtons =
      kinds.length > 1
        ? `<div class="dfuels">${["", ...kinds]
            .map(
              (k) =>
                `<button class="fbtn${k === chosen ? " active" : ""}" data-current="${k}">${
                  k || "AC + DC"
                }</button>`
            )
            .join("")}</div>`
        : "";
    this._dialog.innerHTML = `
      <div class="backdrop" data-close>
        <div class="dialog" role="dialog" aria-modal="true" aria-label="${esc(title)}">
          <div class="dhead">
            <ha-icon icon="mdi:ev-station"></ha-icon>
            <div class="dtitle">${esc(title)}<div class="meta">${esc(a.address || "")}</div></div>
            <button class="dbtn" data-close aria-label="${esc(t.close)}" title="${esc(t.close)}">
              <ha-icon icon="mdi:close"></ha-icon>
            </button>
          </div>
          ${currentButtons}
          <div class="dmap" id="dmap"></div>
          <div class="dfoot"><a href="${external}" target="_blank" rel="noopener noreferrer">${esc(t.externalMap)}</a></div>
        </div>
      </div>`;
    const backdrop = this._dialog.querySelector(".backdrop");
    backdrop.addEventListener("click", (ev) => {
      const btn = ev.target.closest("[data-current]");
      if (btn) {
        this._openChargerMap(chargerId, btn.dataset.current);
      } else if (ev.target === backdrop || ev.target.closest("button[data-close]")) {
        this._closeMap();
      }
    });
    document.removeEventListener("keydown", this._onKey);
    document.addEventListener("keydown", this._onKey);
    const entities = geo.map((id) => ({ entity: id, focus: id === focusId }));
    if (states["zone.home"]) entities.push({ entity: "zone.home", focus: false });
    for (const id of this._config.chargers) {
      const tracker = states[id]?.attributes?.tracker;
      if (tracker && states[tracker] && !entities.some((e) => e.entity === tracker)) {
        entities.push({ entity: tracker, focus: false });
      }
    }
    await this._mountMap(entities, external, focusId);
  }

  async _mountMap(entities, external, focusId = null) {
    try {
      const helpers = await window.loadCardHelpers();
      const card = helpers.createCardElement({
        type: "map",
        entities,
        auto_fit: true,
        default_zoom: 15,
        theme_mode: "auto",
        aspect_ratio: "4:3",
      });
      card.hass = this._hass;
      this._mapCard = card;
      const host = this._dialog.querySelector("#dmap");
      if (host) host.appendChild(card);
      this._scaleMarkers(card, focusId);
    } catch (err) {
      this._closeMap();
      window.open(external, "_blank", "noopener,noreferrer");
    }
  }

  /** Newer Home Assistant (no Leaflet map): the focused marker is "selected", so it is never grouped, and gets a ring. */
  _markNativeMap(haMap, focusId) {
    this._focusId = focusId;
    const style = document.createElement("style");
    haMap.shadowRoot.appendChild(style);
    const proto = Object.getPrototypeOf(haMap);
    const desc = Object.getOwnPropertyDescriptor(proto, "entities");
    let raw = desc && desc.get ? desc.get.call(haMap) : null;
    let lastIn = null;
    let lastOut = null;
    let lastFocus = null;
    const decorate = (list) => {
      if (!Array.isArray(list)) return list;
      const focus = this._focusId;
      if (list === lastIn && focus === lastFocus) return lastOut;
      lastIn = list;
      lastFocus = focus;
      lastOut = list.map((e) =>
        typeof e === "string" ? { entity_id: e, selected: e === focus } : { ...e, selected: e.entity_id === focus }
      );
      return lastOut;
    };
    if (desc && desc.get && desc.set) {
      Object.defineProperty(haMap, "entities", {
        configurable: true,
        get() {
          return desc.get.call(this);
        },
        set(value) {
          raw = value;
          desc.set.call(this, decorate(value));
        },
      });
    }
    this._markFocus = () => {
      const focus = this._focusId;
      style.textContent =
        focus && /^[\w.]+$/.test(focus)
          ? `ha-entity-marker[entity-id="${focus}"]::part(marker){` +
            "box-shadow:0 0 0 4px #fff,0 0 0 8px #ff6d00,0 0 20px 10px rgba(255,109,0,.85)}"
          : "";
      if (desc && desc.set && Array.isArray(raw)) desc.set.call(haMap, decorate(raw));
    };
    this._markFocus();
  }

  // The HA map card draws fixed size markers; grow them with the zoom level of its Leaflet map.
  // The clicked station or charging site (focusId) gets an orange ring, drawn as its own Leaflet marker.
  async _scaleMarkers(card, focusId = null) {
    for (let i = 0; i < 40; i++) {
      await new Promise((resolve) => setTimeout(resolve, 250));
      if (this._mapCard !== card) return;
      const haMap = card.shadowRoot && card.shadowRoot.querySelector("ha-map");
      if (haMap && haMap.shadowRoot && typeof haMap.getView === "function") {
        this._markNativeMap(haMap, focusId);
        return;
      }
      const leaflet = haMap && haMap.leafletMap;
      if (!leaflet || !haMap.shadowRoot) continue;
      const style = document.createElement("style");
      style.textContent =
        "ha-entity-marker:not([floating]){display:block}" +
        "ha-entity-marker{transform:scale(var(--tb-marker-scale,1));transform-origin:center}" +
        ".tb-ring{width:64px;height:64px;box-sizing:border-box;border-radius:50%;pointer-events:none;" +
        "border:5px solid #ff6d00;box-shadow:0 0 0 3px #fff,0 0 20px 8px rgba(255,109,0,.85);" +
        "transform:scale(var(--tb-marker-scale,1));transform-origin:center}";
      haMap.shadowRoot.appendChild(style);
      const apply = () => {
        const scale = Math.min(2.5, Math.max(0.9, 1 + (leaflet.getZoom() - 14) * 0.25));
        haMap.style.setProperty("--tb-marker-scale", String(scale));
      };
      leaflet.on("zoomend", apply);
      apply();
      // The ring is created once the map has markers and kept in place when it changes.
      this._focusId = focusId;
      // Leaflet classes: from the map card, else taken from one of its existing markers.
      const leafletLib = () => {
        if (haMap.Leaflet && haMap.Leaflet.marker && haMap.Leaflet.divIcon) return haMap.Leaflet;
        let Marker = null;
        let DivIcon = null;
        leaflet.eachLayer((layer) => {
          if (!Marker && layer.getLatLng && layer.options && layer.options.icon) {
            Marker = layer.constructor;
            DivIcon = layer.options.icon.constructor;
          }
        });
        return Marker ? { marker: (ll, o) => new Marker(ll, o), divIcon: (o) => new DivIcon(o) } : null;
      };
      this._markFocus = () => {
        const focus = this._focusId;
        const attrs = focus && this._hass.states[focus] ? this._hass.states[focus].attributes : null;
        const pos = attrs ? this._pos(attrs) : null;
        if (!pos) {
          if (this._ring) leaflet.removeLayer(this._ring);
          this._ring = null;
          return;
        }
        if (this._ring) {
          const p = this._ring.getLatLng();
          if (p.lat !== pos.lat || p.lng !== pos.lon) this._ring.setLatLng([pos.lat, pos.lon]);
          return;
        }
        const L = leafletLib();
        if (!L) return;
        this._ring = L.marker([pos.lat, pos.lon], {
          icon: L.divIcon({
            className: "",
            html: '<div class="tb-ring"></div>',
            iconSize: [64, 64],
            iconAnchor: [32, 32],
          }),
          interactive: false,
          keyboard: false,
          zIndexOffset: 10000,
        }).addTo(leaflet);
      };
      if (this._markObserver) this._markObserver.disconnect();
      this._markObserver = new MutationObserver(this._markFocus);
      this._markObserver.observe(haMap.shadowRoot, { childList: true, subtree: true });
      this._markFocus();
      return;
    }
  }

  _closeMap() {
    document.removeEventListener("keydown", this._onKey);
    if (this._markObserver) this._markObserver.disconnect();
    this._markObserver = null;
    this._markFocus = null;
    this._focusId = null;
    this._ring = null;
    this._mapCard = null;
    if (this._dialog) this._dialog.innerHTML = "";
  }

  /** Details of a marker (station or charging site) as a panel over the map. */
  _showDetail(entityId) {
    const state = this._hass.states[entityId];
    const dialog = this._dialog.querySelector(".dialog");
    if (!state || !dialog) return;
    this._focusId = entityId;
    if (this._markFocus) this._markFocus();
    const t = STRINGS[this._lang];
    const a = state.attributes;
    const line = (label, value) =>
      value ? `<div class="drow"><span class="dlabel">${esc(label)}</span><span>${value}</span></div>` : "";
    const distance = a.distance_km ?? (a.unit_of_measurement === "km" ? state.state : null);
    const km = distance != null && distance !== "" ? `${this._number(distance, 1)} ${t.km}` : "";
    let icon;
    let title;
    let body;
    if (a.charger) {
      icon = "mdi:ev-station";
      title = a.name || a.operator || a.friendly_name || "";
      const power = this._powerByCurrent(a.connectors)
        .map((p) => `${this._number(p.kw, p.kw % 1 ? 1 : 0)} kW ${p.current}`.trim())
        .join(" \u00b7 ");
      const connectors = (a.connectors || [])
        .map((x) => {
          const cur = /^DC/i.test(x.current || "") ? " DC" : /^AC/i.test(x.current || "") ? " AC" : "";
          const kw = x.power_kw ? ` \u00b7 ${this._number(x.power_kw, x.power_kw % 1 ? 1 : 0)} kW${cur}` : "";
          return `<div>${x.quantity > 1 ? `${x.quantity}\u00d7 ` : ""}${esc(x.type || "?")}${kw}</div>`;
        })
        .join("");
      body = [
        line(t.operatorLabel, a.operator ? esc(a.operator) : ""),
        line("", a.address ? esc(a.address) : ""),
        line("", km),
        line("kW", power),
        line(t.points, a.points ? String(a.points) : ""),
        line(t.connectorsLabel, connectors),
        line(t.costLabel, a.cost ? esc(a.cost) : ""),
        line(t.accessLabel, a.usage ? esc(a.usage) : ""),
      ].join("");
    } else {
      icon = "mdi:gas-station";
      title = a.station || a.brand || a.friendly_name || "";
      const prices = Object.keys(FUELS)
        .filter((f) => a[f] != null)
        .map(
          (f) =>
            `<div class="dprice">${this._fuelTag(f)}<span class="price">${renderPrice(
              a[f],
              this._decimal
            )}</span></div>`
        )
        .join("");
      const hours = this._config.show_hours ? this._hoursBadge(a, a.is_open !== false) : "";
      body = [
        line("", prices),
        line("", a.brand && a.brand !== title ? esc(a.brand) : ""),
        line("", a.address ? esc(a.address) : ""),
        line("", km),
        line("", hours),
        line(t.priceSince, a.price_since ? esc(this._time(a.price_since)) : ""),
      ].join("");
    }
    const old = dialog.querySelector(".detail");
    if (old) old.remove();
    const panel = document.createElement("div");
    panel.className = "detail";
    panel.innerHTML = `
      <div class="dhead">
        <ha-icon icon="${icon}"></ha-icon>
        <div class="dtitle">${esc(title)}</div>
        ${this._navLink(a, true)}
        <button class="dbtn" data-detail-close aria-label="${esc(t.close)}" title="${esc(t.close)}">
          <ha-icon icon="mdi:close"></ha-icon>
        </button>
      </div>
      <div class="dbody">${body}</div>`;
    panel.addEventListener("click", (ev) => {
      ev.stopPropagation();
      if (ev.target.closest("[data-detail-close]")) panel.remove();
    });
    dialog.appendChild(panel);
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
        chips.push(`<span class="chip good">−${this._number(diff, 1)} ${minorUnit()} ${esc(t.cheaperThanAvg)}</span>`);
      }
      chips.push(
        `<span class="chip">Ø ${renderPrice(a.average, this._decimal, false)} ${esc(priceUnit)}</span>`
      );
    }
    if (a.stations != null) {
      chips.push(`<span class="chip">${esc(a.stations)} ${esc(t.stations)}</span>`);
    }
    const since = this._time(a.price_since);
    if (since) chips.push(`<span class="chip">${esc(t.since)} ${esc(since)}</span>`);
    const hours = this._hoursInfo(a, true);
    if (hours) {
      const label = hours.kind === "24h" ? t.open24 : `${t.closesAt} ${hours.time}`;
      chips.push(`<span class="chip">${esc(label)}</span>`);
    }

    return `<div class="row" data-entity="${esc(entityId)}">
        ${this._fuelTag(fuel)}
        <div class="info">
          <div class="nameline">
            <div class="station">${this._mapLink(a, name, entityId)}</div>
            ${this._navLink(a)}
          </div>
          <div class="meta">${esc(detail)}</div>
        </div>
        <div class="price">${this._trendBadge(entityId)}${renderPrice(price, this._decimal)}</div>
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
              <span class="sprice-value">${ok ? this._trendBadge(s.entity_id) + renderPrice(Number(s.state), this._decimal, false) : "–"}</span>
            </div>`;
        })
        .join("");
      return `<div class="scard">
          <div class="shead">
            <div class="sname">${this._mapLink(a, a.station || a.brand || "", states[0].entity_id)}</div>
            ${this._navLink(a)}
            ${this._hoursBadge(a, open)}
          </div>
          <div class="meta">${esc(
            [this._config.show_address ? a.address : null, a.distance_km != null ? `${this._number(a.distance_km, 1)} ${t.km}` : null]
              .filter(Boolean)
              .join(" · ")
          )}</div>
          <div class="sprices">${prices}</div>
        </div>`;
    });

    return this._collapsible("stations", "", t.myStations, "", `<div class="sgrid">${cards.join("")}</div>`);
  }

  _nearbySection() {
    if (!this._config.nearby.length) return "";
    const t = STRINGS[this._lang];
    const limit = Math.min(Math.max(Number(this._config.nearby_count) || 3, 1), 5);
    const byDistance = (this._nearbySort || this._config.nearby_sort) === "distance";
    const dist = (s) => (s.distance_km != null ? s.distance_km : Infinity);
    let head = null;
    let headUnit = "";
    const hints = [];
    const blocks = this._config.nearby.map((id) => {
      const state = this._hass.states[id];
      if (!state) return `<div class="row muted">${esc(t.missing)}: ${esc(id)}</div>`;
      const a = state.attributes;
      if (a.tracker && !head) {
        head = a;
        headUnit = a.unit_of_measurement || "";
      }
      const cheapest = Array.isArray(a.nearby_stations) ? a.nearby_stations : [];
      // Older versions of the integration have no nearest-first list, so sort what there is.
      const nearest = Array.isArray(a.nearby_stations_by_distance)
        ? a.nearby_stations_by_distance
        : [...cheapest].sort((x, y) => dist(x) - dist(y));
      const list = (byDistance ? nearest : cheapest).slice(0, limit);
      const lowest = list.reduce((m, s) => (s.price != null && s.price < m ? s.price : m), Infinity);
      if (cheapest.length && cheapest[0].price != null) {
        const meta = FUELS[a.fuel];
        hints.push(
          `<span class="hint-item">${esc(meta ? meta.short : String(a.fuel || "").toUpperCase())} ${renderPrice(cheapest[0].price, this._decimal, false)}</span>`
        );
      }
      const waiting = !list.length && a.tracker_located === false;
      // Without attributes the sensor is unavailable or the entry has no tracker.
      const noTracker = !list.length && !a.tracker;
      const rows = list.length
        ? list
            .map((s) => {
              const detail = [
                this._config.show_address ? s.address : null,
                s.distance_km != null ? `${this._number(s.distance_km, 1)} ${t.km}` : null,
              ]
                .filter(Boolean)
                .join(" · ");
              return `<div class="nrow${s.price === lowest ? " best" : ""}" data-entity="${esc(id)}">
                <div class="ninfo">
                  <div class="nameline">
                    <div class="sname">${this._mapLink(s, s.station || s.brand || "", id, s.station_id)}</div>
                    ${this._navLink(s)}
                    ${this._hoursBadge(s, s.is_open !== false)}
                  </div>
                  <div class="meta">${esc(detail)}</div>
                </div>
                <div class="nprice">${renderPrice(s.price, this._decimal, false)}</div>
              </div>`;
            })
            .join("")
        : `<div class="meta nempty">${esc(noTracker ? t.noTracker : waiting ? t.nearbyWaiting : t.nearbyEmpty)}</div>`;
      return `<div class="nblock">${this._fuelTag(a.fuel)}<div class="nlist">${rows}</div></div>`;
    });
    // Abroad the prices are those of that country, so name it and its currency.
    const abroad = head && head.roaming && head.country ? ` · ${head.country}${headUnit ? ` · ${headUnit}` : ""}` : "";
    const title = head
      ? `${t.nearbyOf} ${head.tracker_name || head.tracker} · ${this._number(head.radius_km, 1)} ${t.km}${abroad}`
      : t.nearbyOf;
    return this._collapsible(
      "nearby",
      '<ha-icon icon="mdi:crosshairs-gps"></ha-icon> ',
      title,
      hints.join(""),
      this._sortToggle(byDistance) + blocks.join("")
    );
  }

  _sortToggle(byDistance) {
    const t = STRINGS[this._lang];
    const btn = (mode, label, active) =>
      `<button class="sbtn${active ? " active" : ""}" data-nearby-sort="${mode}">${esc(label)}</button>`;
    return `<div class="sortbar"><span>${esc(t.sortBy)}</span>${btn("price", t.sortPrice, !byDistance)}${btn("distance", t.sortDistance, byDistance)}</div>`;
  }

  _chargersSection() {
    if (!this._config.chargers.length) return "";
    const t = STRINGS[this._lang];
    const limit = Math.min(Math.max(Number(this._config.charger_count) || 3, 1), 10);
    const minPower = Number(this._config.charger_min_power) || 0;
    const wantedTypes = this._config.charger_types;
    let head = null;
    let hint = "";
    const blocks = this._config.chargers.map((id) => {
      const state = this._hass.states[id];
      if (!state) return `<div class="row muted">${esc(t.missing)}: ${esc(id)}</div>`;
      const a = state.attributes;
      if (a.tracker && !head) head = a;
      const known = Array.isArray(a.chargers) ? a.chargers : [];
      const list = known
        .filter((c) => (c.max_power_kw || 0) >= minPower && chargerMatchesTypes(c.connectors, wantedTypes))
        .slice(0, limit);
      if (list.length && !hint) {
        const first = list[0];
        hint = [
          first.distance_km != null ? `${this._number(first.distance_km, 1)} ${t.km}` : null,
          first.max_power_kw ? `${this._number(first.max_power_kw, first.max_power_kw % 1 ? 1 : 0)} kW` : null,
        ]
          .filter(Boolean)
          .join(" \u00b7 ");
      }
      if (!list.length) {
        const waiting = a.tracker_located === false;
        const noTracker = !a.tracker;
        const filteredOut = known.length > 0 && wantedTypes.length > 0;
        const text = noTracker
          ? t.noTracker
          : waiting
            ? t.nearbyWaiting
            : filteredOut
              ? t.chargersNoMatch
              : t.chargersEmpty;
        return `<div class="meta nempty">${esc(text)}</div>`;
      }
      return `<div class="clist">${list
        .map((c) => {
          const detail = [
            this._config.show_address ? c.address : null,
            c.distance_km != null ? `${this._number(c.distance_km, 1)} ${t.km}` : null,
          ]
            .filter(Boolean)
            .join(" · ");
          const types = [...new Set((c.connectors || []).map((x) => x.type).filter(Boolean))].slice(0, 3);
          const extra = [
            types.join(", "),
            c.points ? `${c.points} ${t.points}` : null,
            c.operator,
          ]
            .filter(Boolean)
            .join(" · ");
          const byCurrent = this._powerByCurrent(c.connectors);
          const power = byCurrent.length
            ? byCurrent
                .map(
                  (p) =>
                    `<div class="npw">${this._number(p.kw, p.kw % 1 ? 1 : 0)} kW${
                      p.current ? `<small>${p.current}</small>` : ""
                    }</div>`
                )
                .join("")
            : c.max_power_kw
              ? `<div class="npw">${this._number(c.max_power_kw, c.max_power_kw % 1 ? 1 : 0)} kW</div>`
              : "";
          return `<div class="nrow" data-entity="${esc(id)}">
            <div class="ninfo">
              <div class="nameline">
                <div class="sname">${
                  this._config.show_map_link && c.latitude != null
                    ? `<a href="#" data-charger-map="${esc(c.id)}" title="${esc(t.openMap)}">${esc(
                        c.name || c.operator || ""
                      )}</a>`
                    : esc(c.name || c.operator || "")
                }</div>
                ${this._navLink(c)}
              </div>
              <div class="meta">${esc(detail)}</div>
              ${extra ? `<div class="meta">${esc(extra)}</div>` : ""}
            </div>
            <div class="ncharge">${power}</div>
          </div>`;
        })
        .join("")}</div>`;
    });
    const title = head
      ? `${t.chargersOf} ${head.tracker_name || head.tracker} · ${this._number(head.radius_km, 1)} ${t.km}`
      : t.chargersOf;
    return this._collapsible(
      "chargers",
      '<ha-icon icon="mdi:ev-station"></ha-icon> ',
      title,
      esc(hint),
      blocks.join("")
    );
  }

  _attribution() {
    const ids = [
      ...this._config.entities,
      ...this._config.stations,
      ...this._config.nearby,
      ...this._config.chargers,
    ];
    const seen = new Set();
    for (const id of ids) {
      const attribution = this._hass.states[id]?.attributes?.attribution;
      if (attribution) seen.add(attribution);
    }
    return seen.size ? [...seen].join(" \u00b7 ") : FALLBACK_ATTRIBUTION;
  }

  _render() {
    if (!this._config || !this._hass) return;
    const t = STRINGS[this._lang];
    const title = this._config.title ?? t.title;
    const rows = this._config.entities.map((id) => this._fuelRow(id)).join("");
    const stations = this._stationsSection();
    const nearby = this._nearbySection();
    const chargers = this._chargersSection();
    const pylon = this._config.style !== "plain";
    const empty =
      !this._config.entities.length &&
      !this._config.stations.length &&
      !this._config.nearby.length &&
      !this._config.chargers.length
        ? `<div class="row muted">${esc(t.emptyHint)}</div>`
        : "";

    this._content.innerHTML = `
      <ha-card class="${pylon ? "pylon" : "plain"}">
        <div class="head">
          <ha-icon icon="mdi:gas-station"></ha-icon>
          <span class="title">${esc(title)}</span>
        </div>
        ${rows ? `<div class="rows">${rows}</div>` : ""}
        ${empty}
        ${nearby}
        ${chargers}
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
  .nameline { display: flex; align-items: center; gap: 6px; min-width: 0; }
  .nameline .station { min-width: 0; }
  .shead .sname { flex: 1 1 140px; min-width: 0; }
  a.nav {
    display: inline-flex; align-items: center; justify-content: center; flex: none;
    width: 26px; height: 26px; border-radius: 50%; color: #fff; background: #1e88e5;
    text-decoration: none; cursor: pointer;
  }
  a.nav ha-icon { --mdc-icon-size: 16px; }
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
  .shead { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 6px 8px; }
  .sname { font-weight: 600; overflow-wrap: break-word; }
  .badge { font-size: 0.7em; font-weight: 700; padding: 2px 8px; border-radius: 999px; white-space: nowrap; }
  .badge.open { background: rgba(67, 160, 71, 0.22); color: #66bb6a; }
  .badge.closed { background: rgba(229, 57, 53, 0.22); color: #ef5350; }
  .badge.open24 { background: rgba(253, 216, 53, 0.22); color: #fdd835; }
  .trend { font-size: 0.8em; margin-right: 6px; vertical-align: middle; cursor: help; }
  .trend.up { color: #ef5350; }
  .trend.down { color: #66bb6a; }
  .price .trend { font-size: 1.6em; margin-right: 6px; }
  .sprice-value .trend { font-size: 1em; margin-right: 4px; }
  .sprices { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 8px; }
  .sprice {
    display: flex; align-items: center; gap: 6px; cursor: pointer;
    padding: 3px 8px 3px 4px; border-radius: 999px; border: 1px solid transparent;
  }
  .sprice.best { border-color: #66bb6a; }
  .sprice .tag { min-width: 0; padding: 2px 7px; font-size: 0.7em; }
  .sprice-value { font-variant-numeric: tabular-nums; font-weight: 700; font-size: 1.1em; }
  .sprice-value sup { font-size: 0.75em; }
  .section-title ha-icon { --mdc-icon-size: 16px; vertical-align: -3px; color: #42a5f5; }
  summary.section-title {
    display: flex; align-items: center; gap: 8px; cursor: pointer; list-style: none; user-select: none;
  }
  summary.section-title::-webkit-details-marker { display: none; }
  summary.section-title::marker { content: ""; }
  .stitle { flex: 1; min-width: 0; }
  .shint {
    display: none; text-transform: none; letter-spacing: 0; font-weight: 600;
    color: var(--tb-text); font-size: 1.05em; white-space: nowrap;
  }
  details.sect:not([open]) .shint { display: inline-flex; gap: 10px; }
  .hint-item sup { font-size: 0.75em; }
  .section-title .chev { color: var(--tb-muted); --mdc-icon-size: 20px; transition: transform 0.2s; }
  details.sect[open] > summary .chev { transform: rotate(180deg); }
  .nblock { display: grid; grid-template-columns: auto 1fr; gap: 10px; align-items: start; padding: 6px 0; border-bottom: 1px solid var(--tb-line); }
  .nblock:last-of-type { border-bottom: none; }
  .nblock > .tag { margin-top: 8px; }
  .nlist { min-width: 0; }
  .nrow { display: grid; grid-template-columns: 1fr auto; align-items: center; gap: 8px; padding: 6px 0; cursor: pointer; }
  .nrow + .nrow { border-top: 1px dashed var(--tb-line); }
  .ninfo { min-width: 0; }
  .nrow .nameline { flex-wrap: wrap; }
  .nrow .nameline .sname { flex: 0 1 auto; }
  .nprice { font-variant-numeric: tabular-nums; font-weight: 700; font-size: 1.25em; white-space: nowrap; }
  .nprice sup { font-size: 0.7em; }
  .nrow.best .nprice { color: #66bb6a; }
  .nempty { padding: 8px 0; }
  .sortbar { display: flex; align-items: center; gap: 6px; padding: 2px 0 6px; font-size: 0.85em; color: var(--tb-muted); }
  .sbtn {
    font: inherit; color: var(--tb-muted); background: none; cursor: pointer;
    border: 1px solid var(--tb-line); border-radius: 12px; padding: 1px 10px;
  }
  .sbtn.active { color: var(--tb-text); border-color: var(--tb-muted); font-weight: 600; }
  .clist { padding: 2px 0; }
  .ncharge { font-weight: 700; font-size: 1.15em; color: #42a5f5; white-space: nowrap; text-align: right; }
  .ncharge small { display: inline; margin-left: 3px; font-size: 0.6em; color: var(--tb-muted); font-weight: 600; }
  .clist + .clist { border-top: 1px solid var(--tb-line); }
  .foot { margin-top: 12px; font-size: 0.7em; color: var(--tb-muted); }
  .backdrop {
    position: fixed; inset: 0; z-index: 9999; display: flex;
    align-items: center; justify-content: center; padding: 12px;
    background: rgba(0, 0, 0, 0.55);
  }
  .dialog {
    position: relative;
    width: min(720px, 100%); max-height: 100%; display: flex; flex-direction: column;
    background: var(--card-background-color, #fff); color: var(--primary-text-color);
    border-radius: 16px; overflow: hidden; box-shadow: 0 8px 32px rgba(0, 0, 0, 0.5);
  }
  .dhead { display: flex; align-items: center; gap: 10px; padding: 12px 16px; }
  .dhead > ha-icon { --mdc-icon-size: 26px; color: #fdd835; }
  .dtitle { flex: 1; min-width: 0; font-weight: 600; font-size: 1.1em; }
  .dtitle .meta { color: var(--secondary-text-color); font-weight: 400; font-size: 0.8em; }
  .dbtn {
    display: inline-flex; align-items: center; justify-content: center; cursor: pointer;
    border: 1px solid var(--divider-color); border-radius: 999px; padding: 4px 12px;
    background: transparent; color: var(--primary-text-color); font: inherit; font-size: 0.85em;
  }
  .dbtn ha-icon { --mdc-icon-size: 20px; }
  .dmap { min-height: 200px; overflow: auto; }
  .dfuels { display: flex; gap: 8px; padding: 0 16px 10px; }
  .fbtn {
    cursor: pointer; border: 1px solid var(--divider-color); border-radius: 999px;
    padding: 3px 14px; background: transparent; color: var(--primary-text-color);
    font: inherit; font-size: 0.8em; font-weight: 700;
  }
  .fbtn.active { background: var(--primary-color); color: var(--text-primary-color, #fff); border-color: var(--primary-color); }
  .dmap > * { display: block; }
  .detail {
    position: absolute; left: 12px; right: 12px; bottom: 12px; z-index: 2; max-height: 60%;
    overflow: auto; border-radius: 14px; background: var(--card-background-color, #fff);
    box-shadow: 0 4px 24px rgba(0, 0, 0, 0.55); border: 1px solid var(--divider-color);
  }
  .dbody { padding: 0 16px 12px; }
  .drow { display: flex; gap: 12px; padding: 3px 0; font-size: 0.9em; }
  .dlabel { min-width: 84px; color: var(--secondary-text-color); }
  .dprice { display: flex; align-items: center; gap: 10px; padding: 2px 0; }
  .dprice .price { font-size: 1.3em; font-weight: 700; }
  .dfoot { padding: 8px 16px; font-size: 0.8em; }
  .dfoot a { color: var(--primary-color); }
`;

// Sorts the TankeBilliger sensors by what they show, so the editor offers only fitting ones.
function sensorGroups(hass) {
  const groups = { entities: [], stations: [], nearby: [], chargers: [] };
  for (const s of Object.values((hass && hass.states) || {})) {
    if (!s.entity_id.startsWith("sensor.")) continue;
    const a = s.attributes || {};
    if (a.charger_list) groups.chargers.push(s.entity_id);
    else if (a.nearby) groups.nearby.push(s.entity_id);
    else if (a.fuel && "average" in a) groups.entities.push(s.entity_id);
    else if (a.fuel && a.station_id) groups.stations.push(s.entity_id);
  }
  return groups;
}

class TankeBilligerCardEditor extends HTMLElement {
  constructor() {
    super();
    this._config = {};
    this._hass = null;
    this._form = null;
  }

  set hass(hass) {
    this._hass = hass;
    if (!this._form) return;
    this._form.hass = hass;
    const signature = JSON.stringify(sensorGroups(hass));
    if (signature !== this._signature) this._updateSchema();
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
    form.computeHelper = (schema) => this._helper(schema.name);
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

  _helper(name) {
    const lang =
      ((this._hass && (this._hass.locale?.language || this._hass.language)) || "en")
        .toLowerCase()
        .startsWith("de")
        ? "de"
        : "en";
    const t = STRINGS[lang];
    return (
      {
        entities: t.helpEntities,
        stations: t.helpStations,
        nearby: t.helpNearby,
        chargers: t.helpChargers,
        charger_count: t.helpChargerCount,
        charger_types: t.helpChargerTypes,
      }[name] || ""
    );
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
        nearby: t.editorNearby,
        nearby_count: t.editorNearbyCount,
        nearby_sort: t.editorNearbySort,
        chargers: t.editorChargers,
        charger_count: t.editorChargerCount,
        charger_min_power: t.editorChargerMinPower,
        charger_types: t.editorChargerTypes,
        stations_collapsed: t.editorStationsCollapsed,
        nearby_collapsed: t.editorNearbyCollapsed,
        chargers_collapsed: t.editorChargersCollapsed,
        style: t.editorStyle,
        show_average: t.editorShowAverage,
        show_address: t.editorShowAddress,
        show_map_link: t.editorShowMap,
        show_navigation: t.editorShowNav,
        show_hours: t.editorShowHours,
        show_trend: t.editorShowTrend,
        navigation_provider: t.editorNavProvider,
        map_label: t.editorMapLabel,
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
    const found = sensorGroups(this._hass);
    this._signature = JSON.stringify(found);
    const picker = (ids) => ({
      entity: {
        multiple: true,
        domain: "sensor",
        integration: "tankebilliger",
        ...(ids.length ? { include_entities: ids } : {}),
      },
    });
    this._form.schema = [
      { name: "title", selector: { text: {} } },
      { name: "entities", selector: picker(found.entities) },
      { name: "stations", selector: picker(found.stations) },
      { name: "nearby", selector: picker(found.nearby) },
      { name: "nearby_count", selector: { number: { min: 1, max: 5, step: 1, mode: "box" } } },
      {
        name: "nearby_sort",
        selector: {
          select: {
            mode: "dropdown",
            options: [
              { value: "price", label: t.sortPrice },
              { value: "distance", label: t.sortDistance },
            ],
          },
        },
      },
      { name: "chargers", selector: picker(found.chargers) },
      { name: "charger_count", selector: { number: { min: 1, max: 10, step: 1, mode: "box" } } },
      { name: "charger_min_power", selector: { number: { min: 0, max: 350, step: 1, mode: "box", unit_of_measurement: "kW" } } },
      {
        name: "charger_types",
        selector: {
          select: {
            multiple: true,
            custom_value: true,
            mode: "dropdown",
            options: ["CCS", "Type 2", "CHAdeMO", "Type 1", "Tesla", "Schuko"],
          },
        },
      },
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
          { name: "show_navigation", selector: { boolean: {} } },
          { name: "show_hours", selector: { boolean: {} } },
          { name: "show_trend", selector: { boolean: {} } },
          { name: "stations_collapsed", selector: { boolean: {} } },
          { name: "nearby_collapsed", selector: { boolean: {} } },
          { name: "chargers_collapsed", selector: { boolean: {} } },
        ],
      },
      {
        name: "navigation_provider",
        selector: {
          select: {
            mode: "dropdown",
            options: [
              { value: "auto", label: t.providerAuto },
              { value: "google", label: t.providerGoogle },
              { value: "apple", label: t.providerApple },
            ],
          },
        },
      },
      {
        name: "map_label",
        selector: {
          select: {
            mode: "dropdown",
            options: [
              { value: "state", label: t.labelState },
              { value: "icon", label: t.labelIcon },
            ],
          },
        },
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
