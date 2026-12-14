import { useState, useEffect, useMemo, useRef } from "react";
import { createRoot } from "react-dom/client";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import {
  Activity,
  UsersRound,
  Thermometer,
  Layers3,
  Flame,
  Waves,
  Ship,
  Flag,
  Database,
  Share2,
  ChevronDown,
  Minus,
  Plus,
  LocateFixed,
  Maximize,
  Minimize,
  X,
  Copy,
  Check,
  ExternalLink,
  PanelRight,
  Globe2,
  ArrowUpRight,
} from "lucide-react";
import {
  useData,
  coord,
  HttpError,
  type XY,
  type Place,
  type Layer,
  type Quake,
  type Route,
  type Trade,
  type Wars,
} from "./api";
import { Globe, type Controls } from "./globe/Globe";
import { restore, encode, type State } from "./view";
import { Events, Timeline, Profile, SearchBox, human } from "./features";
import "@fontsource-variable/inter";
import "@fontsource/ibm-plex-mono/400.css";
import "./style.css";
const initial = restore(location.search);
const menu = [
  ["earthquake", "Earthquakes", Activity, "#ff944d"],
  ["population", "Population density", UsersRound, "#b49aff"],
  ["temperature", "Temperature", Thermometer, "#ff758c"],
  ["water", "Surface water", Waves, "#60bcff"],
  ["eonet", "Wildfires & storms", Flame, "#ffcb65"],
  ["conflicts", "Conflicts", Flag, "#f580ad"],
  ["trade", "Trade routes", Ship, "#51dace"],
] as const;
const empty: Quake[] = [];
function App() {
  const [s, set] = useState(initial);
  const update = (values: Partial<State>) =>
    set((prev) => ({ ...prev, ...values }));
  const [bbox, box] = useState("-180,-90,180,90"),
    [visible, show] = useState<string[] | null>(null);
  const [point, sample] = useState<XY>(),
    [choices, choose] = useState<string[]>([]);
  const [panel, view] = useState(""),
    [collapsed, fold] = useState(false);
  const [modal, open] = useState(""),
    [copied, copy] = useState(false),
    [full, expand] = useState(false);
  const dialog = useRef<HTMLDialogElement>(null),
    controls = useRef<Controls | null>(null);
  const catalogue = useData<Layer[]>(
    "layers" +
      (s.snapshot ? "?snapshot=" + encodeURIComponent(s.snapshot) : ""),
    true,
    60000,
  );
  const places = useData<Place[]>("countries").data ?? [];
  const place = (id: string) => places.find((c) => c.id === id);
  const country = place(s.country);
  const layer = (id: string) => catalogue.data?.find((l) => l.id === id);
  const eq = layer("earthquake"),
    end = s.end || eq?.generated || 0,
    start = end - s.days * 86400000;
  const snapshot = s.snapshot || eq?.release_id || "";
  const period =
    s.overlay === "temperature" ? s.temp : layer(s.overlay)?.periods[0] || "";
  const raster = layer(s.overlay)?.tiles ? layer(s.overlay) : undefined;
  const readings = useData<{ value: number | null; unit: string }>(
    "layers/" +
      s.overlay +
      "/sample?period=" +
      period +
      "&lon=" +
      point?.[0] +
      "&lat=" +
      point?.[1],
    !!point && !!raster,
  );
  const events = useData<{ features: Quake[] }>(
    "events?" +
      new URLSearchParams({
        kind: s.kind,
        bbox,
        min_mag: String(s.mag),
        from: new Date(start).toISOString(),
        to: new Date(end).toISOString(),
        snapshot,
      }),
    !!s.kind && !!end,
  );
  const data = events.data?.features ?? empty;
  const filtered = useMemo(
    () =>
      s.progress === 100
        ? data
        : data.filter(
            (e) =>
              e.properties.observed_at <=
              start + (s.progress / 100) * (end - start),
          ),
    [data, s.progress, start, end],
  );
  const inView = filtered.filter((q) => !visible || visible.includes(q.id));
  if (country?.id === "IDN") {
    const near = (q: Quake) => {
      const [x, y] = q.geometry.coordinates;
      return +(x >= 94 && x <= 142 && y >= -12 && y <= 7);
    };
    inView.sort((a, b) => near(b) - near(a));
  }
  const local = filtered.find((q) => q.id === s.selected);
  const lookup = useData<{ features: Quake[] }>(
    "events?" +
      new URLSearchParams({
        kind: s.kind,
        min_mag: String(s.mag),
        from: new Date(start).toISOString(),
        to: new Date(end).toISOString(),
        snapshot,
      }),
    !!s.selected && !local && !!end,
  );
  const selected =
    local || lookup.data?.features.find((q) => q.id === s.selected);
  const trade = useData<Trade>(
    "trade?origin=" + s.country,
    s.overlay === "trade" && !!s.country,
  );
  const conflicts = useData<Wars>(
    "conflicts?year=" + s.year,
    s.overlay === "conflicts",
  );
  const route = useData<Route>(
    "routes?pair=" + encodeURIComponent(s.pair),
    s.overlay === "routes",
  );
  const parties =
    s.overlay === "conflicts"
      ? Array.from(
          new Set(
            conflicts.data?.conflicts.flatMap((c) => c.sides.flat()) ?? [],
          ),
        )
      : [];
  const lines: XY[][] =
    s.overlay === "routes" && route.data
      ? [route.data.geometry.coordinates]
      : s.overlay === "trade" && country
        ? (trade.data?.partners.flatMap(({ partner }) =>
            place(partner) ? [[country.center, place(partner)!.center]] : [],
          ) ?? [])
        : [];
  const link = encode({ ...s, end, snapshot });
  useEffect(() => {
    if (end && s.cam) history.replaceState(null, "", link);
  }, [link, end]);
  useEffect(() => {
    if (modal) {
      copy(false);
      dialog.current?.showModal();
    } else dialog.current?.close();
  }, [modal]);
  useEffect(() => {
    const onFull = () => expand(!!document.fullscreenElement);
    document.addEventListener("fullscreenchange", onFull);
    return () => document.removeEventListener("fullscreenchange", onFull);
  }, []);
  const move = (id: string) => {
    const c = place(id);
    if (!c) return;
    choose([]);
    sample(undefined);
    update({ country: id, selected: "" });
    view("info");
    controls.current?.fly(
      id === "IDN" ? [118, 0] : c.center,
      id === "IDN" ? undefined : 6000000,
    );
  };
  const select = (id: string) => {
    update({ selected: id });
    view("info");
  };
  const toggle = (key: string, active: boolean) => {
    sample(undefined);
    if (key === "earthquake" || key === "eonet")
      update({
        kind: active ? "" : key === "earthquake" ? "earthquake" : "wildfires",
        selected: "",
      });
    else {
      update({ overlay: active ? "" : key });
      if (!active) {
        if (key === "water") controls.current?.fly([114.75, -2.75], 360000);
        if (key === "population" && !selected)
          controls.current?.fly([118, -3], 7700000);
        if (key === "conflicts") controls.current?.fly([54, 38]);
        if (key === "trade" && !country) move("IDN");
      }
    }
  };
  const setRoute = (pair: string) => {
    update({ overlay: "routes", pair });
    controls.current?.fly(
      pair.includes("Mumbai")
        ? [88, 10]
        : pair.includes("Shanghai")
          ? [114, 16]
          : [105, -2],
      pair.includes("Jakarta") ? 1700000 : 5400000,
    );
  };
  const active = (key: string) =>
    key === "earthquake"
      ? s.kind === "earthquake"
      : key === "eonet"
        ? !!s.kind && s.kind !== "earthquake"
        : s.overlay === key || (key === "trade" && s.overlay === "routes");
  const source = layer(s.kind === "earthquake" ? "earthquake" : "eonet");
  const overlay = layer(s.overlay);
  if (catalogue.isError && !catalogue.data)
    return (
      <main className="error">
        <h2>
          {catalogue.error instanceof HttpError &&
          catalogue.error.status === 410
            ? "Saved snapshot unavailable"
            : "Could not load the data catalogue"}
        </h2>
        <a href="/">Open current view</a>
      </main>
    );
  return (
    <>
      <header>
        <div className="brand">
          <img src="/orbit.svg" alt="" />
          EARTH <span>2.0</span>
        </div>
        <SearchBox places={places} select={(c) => move(c.id)} />
        <div className="actions">
          <button
            aria-label="Data sources"
            onClick={() => open("Data sources")}
          >
            <Database size={16} />
            <span>Sources</span>
          </button>
          <button
            className="primary"
            aria-label="Share view"
            onClick={() => open("Share view")}
          >
            <Share2 size={16} />
            <span>Share view</span>
          </button>
        </div>
      </header>
      <main>
        <Globe
          controls={controls}
          initial={initial.cam}
          country={country}
          outline={s.outline}
          events={filtered}
          selected={s.selected}
          raster={raster}
          period={period}
          opacity={s.opacity}
          parties={parties}
          isRoute={s.overlay === "routes"}
          lines={lines}
          onChange={(cam, b) => {
            update({ cam });
            box(b);
          }}
          onEvent={select}
          onVisible={show}
          onSample={(xy) => {
            sample(xy);
            view("layers");
          }}
          onPlace={(ids) => (ids.length === 1 ? move(ids[0]) : choose(ids))}
        />
        <nav className="mobile">
          <button onClick={() => view(panel === "layers" ? "" : "layers")}>
            <Layers3 size={16} />
            Layers
          </button>
          <button onClick={() => view(panel === "info" ? "" : "info")}>
            <PanelRight size={16} />
            {country?.name || "Events"}
          </button>
        </nav>
        <aside
          className={
            "left " +
            (overlay ? "has-extra " : "") +
            (panel === "layers" ? "shown" : "")
          }
        >
          <section className="panel layers">
            <button
              className="row heading"
              aria-expanded={!collapsed}
              onClick={() => fold(!collapsed)}
            >
              <Layers3 size={18} />
              Map layers
              <ChevronDown
                size={17}
                className={"end " + (collapsed ? "rotated" : "")}
              />
            </button>
            {!collapsed && (
              <>
                {menu.map(([key, title, Icon, color]) => (
                  <div
                    className={"option " + (active(key) ? "on" : "")}
                    key={key}
                  >
                    <button
                      className="row layer"
                      role="switch"
                      aria-checked={active(key)}
                      onClick={() => toggle(key, active(key))}
                    >
                      <Icon color={color} size={18} />
                      {title}
                      <i className="switch end" />
                    </button>
                    {active(key) && key === "earthquake" && (
                      <label className="sub row">
                        Min. magnitude
                        <select
                          className="end"
                          aria-label="Minimum magnitude"
                          value={s.mag}
                          onChange={(e) =>
                            update({ mag: +e.target.value, selected: "" })
                          }
                        >
                          {[4.5, 5, 5.5, 6, 6.5, 7].map((v) => (
                            <option key={v} value={v}>
                              M{v.toFixed(1)}+
                            </option>
                          ))}
                        </select>
                      </label>
                    )}
                    {active(key) && key === "eonet" && (
                      <select
                        className="wide"
                        aria-label="Hazard category"
                        value={s.kind}
                        onChange={(e) =>
                          update({ kind: e.target.value, selected: "" })
                        }
                      >
                        <option value="wildfires">Wildfires</option>
                        <option value="severeStorms">Severe storms</option>
                      </select>
                    )}
                    {active(key) && key === "temperature" && (
                      <select
                        className="wide"
                        aria-label="Climate period"
                        value={s.temp}
                        onChange={(e) => update({ temp: e.target.value })}
                      >
                        {overlay?.periods.map((y) => (
                          <option key={y}>{y}</option>
                        ))}
                      </select>
                    )}
                    {active(key) && key === "conflicts" && (
                      <select
                        className="wide"
                        aria-label="Conflict year"
                        value={s.year}
                        onChange={(e) => update({ year: +e.target.value })}
                      >
                        {overlay?.periods.map((y) => (
                          <option key={y}>{y}</option>
                        ))}
                      </select>
                    )}
                    {active(key) && key === "trade" && (
                      <select
                        className="wide"
                        aria-label="Trade display"
                        value={s.overlay === "trade" ? "exports" : s.pair}
                        onChange={(e) =>
                          e.target.value === "exports"
                            ? toggle("trade", false)
                            : setRoute(e.target.value)
                        }
                      >
                        <option value="exports">Exports · 2020</option>
                        {layer("routes")?.pairs?.map((pair) => (
                          <option key={pair}>{pair}</option>
                        ))}
                      </select>
                    )}
                  </div>
                ))}
                <button
                  className="row layer borders"
                  role="switch"
                  aria-checked={s.outline}
                  onClick={() => update({ outline: !s.outline })}
                >
                  <Globe2 size={17} />
                  Country highlight
                  <i className="switch end" />
                </button>
              </>
            )}
          </section>
          {overlay && (
            <section className="panel pad extra">
              <h3>
                {overlay.name} {raster && period}
              </h3>
              {((trade.isError && s.overlay === "trade") ||
                (conflicts.isError && s.overlay === "conflicts") ||
                (route.isError && s.overlay === "routes")) && (
                <p role="alert">The selected layer failed to load.</p>
              )}
              <p>{overlay.coverage}</p>
              {raster && (
                <>
                  <div
                    className="gradient"
                    style={{
                      background:
                        "linear-gradient(to right,#" +
                        raster.legend![1].join(",#") +
                        ")",
                    }}
                  />
                  <div className="scale">
                    {raster.legend![0].map((v) => (
                      <small key={v}>
                        {s.overlay === "population" ? 10 ** v : v}
                      </small>
                    ))}
                  </div>
                  <p>
                    {overlay.unit} ·{" "}
                    {s.overlay === "population" ? "Gray = 0 · " : ""}Clear = no
                    data
                  </p>
                  <label className="row">
                    Opacity{" "}
                    <input
                      type="range"
                      value={s.opacity}
                      onChange={(e) => update({ opacity: +e.target.value })}
                    />
                    {s.opacity}%
                  </label>
                  {s.overlay === "population" && (
                    <button
                      className="link"
                      onClick={() => controls.current?.fly([118, -3], 7700000)}
                    >
                      Focus Indonesia
                    </button>
                  )}
                  <p>
                    {point
                      ? coord(point) +
                        " · " +
                        (readings.isError
                          ? "Sample failed"
                          : !readings.data
                            ? "Reading…"
                            : readings.data.value === null
                              ? "No data"
                              : readings.data.value + " " + readings.data.unit)
                      : "Click the map to inspect a cell."}
                  </p>
                </>
              )}
              {s.overlay === "trade" && (
                <>
                  <p>Economic links · 2020 · US$</p>
                  {!trade.data?.partners.length ? (
                    <div>
                      {["IDN", "BRA", "JPN", "IND"].map((id) => (
                        <button
                          key={id}
                          className="link"
                          onClick={() => move(id)}
                        >
                          {id}{" "}
                        </button>
                      ))}
                    </div>
                  ) : (
                    trade.data.partners.map((r) => (
                      <div key={r.partner} className="row">
                        {place(r.partner)?.name}
                        <b className="end">${human(r.usd)}</b>
                      </div>
                    ))
                  )}
                </>
              )}
              {s.overlay === "routes" && route.data && (
                <p>
                  {route.data.properties.model} ·{" "}
                  {Math.round(route.data.properties.length)} km
                </p>
              )}
              {s.overlay === "conflicts" && (
                <>
                  <p>
                    {s.year} · {conflicts.data?.conflicts.length} worldwide ·{" "}
                    {
                      conflicts.data?.conflicts.filter((c) =>
                        c.sides.flat().includes(s.country),
                      ).length
                    }{" "}
                    for {country?.name || "selection"}
                  </p>
                  {conflicts.data?.conflicts.map((c) => (
                    <p key={c.id}>
                      {c.sides
                        .map((side) =>
                          side.map((id) => place(id)?.name).join(", "),
                        )
                        .join(" / ")}
                    </p>
                  ))}
                </>
              )}
              <a
                className="link"
                target="_blank"
                rel="noreferrer"
                href={overlay.url}
              >
                {overlay.source}
                <ArrowUpRight size={13} />
              </a>
            </section>
          )}
          {!overlay && s.kind === "earthquake" && (
            <section className="panel legend pad">
              <h4>Magnitude</h4>
              <div className="row">
                <span>
                  <i className="amber" />
                  4.5–4.9
                </span>
                <span>
                  <i className="orange" />
                  5.0–5.9
                </span>
                <span>
                  <i className="red" />
                  6.0+
                </span>
              </div>
            </section>
          )}
        </aside>
        <aside className={"right " + (panel === "info" ? "shown" : "")}>
          {country && (
            <Profile
              code={country.id}
              close={() => {
                update({ country: "" });
                document
                  .querySelector<HTMLInputElement>(".search input")
                  ?.focus();
              }}
            />
          )}
          {s.kind && source && (
            <Events
              items={inView}
              source={source}
              kind={s.kind}
              select={select}
              selected={selected}
              loading={events.isLoading}
              error={events.isError}
            />
          )}
        </aside>
        {choices.length > 0 && (
          <div className="choices panel pad">
            Choose country{" "}
            {choices.map((id) => (
              <button key={id} onClick={() => move(id)}>
                {place(id)?.name}
              </button>
            ))}
          </div>
        )}
        <div className="navigation panel">
          <button title="Zoom in" onClick={() => controls.current?.zoom(0.32)}>
            <Plus />
          </button>
          <button
            title="Zoom out"
            onClick={() => controls.current?.zoom(-0.45)}
          >
            <Minus />
          </button>
          <button title="Reset globe" onClick={() => controls.current?.home()}>
            <LocateFixed />
          </button>
          <button
            title="Toggle fullscreen"
            onClick={() =>
              full
                ? document.exitFullscreen()
                : document.documentElement.requestFullscreen()
            }
          >
            {full ? <Minimize /> : <Maximize />}
          </button>
        </div>
        {s.cam && (
          <span className="coords">
            {coord([s.cam[0], s.cam[1]])} <em>/</em>{" "}
            {Math.round(s.cam[2] / 1000).toLocaleString("en-US")} km
          </span>
        )}
      </main>
      {end > 0 && (
        <Timeline
          state={s}
          end={end}
          items={data.filter(
            (q) => !visible || s.progress !== 100 || visible.includes(q.id),
          )}
          update={update}
        />
      )}
      <dialog className="panel" ref={dialog} onClose={() => open("")}>
        <div className="row">
          <h2>{modal}</h2>
          <button
            className="icon end"
            aria-label="Close dialog"
            onClick={() => open("")}
          >
            <X size={18} />
          </button>
        </div>
        {modal === "Share view" ? (
          <>
            <p>
              Restore this camera, country, event, layers and UTC time range on
              this server.
            </p>
            <input
              readOnly
              value={location.origin + location.pathname + link}
              onClick={(e) => e.currentTarget.select()}
            />
            <button
              className="primary"
              onClick={async () => {
                const field = dialog.current!.querySelector("input")!;
                try {
                  await navigator.clipboard.writeText(field.value);
                  copy(true);
                } catch {
                  field.select();
                  copy(document.execCommand("copy"));
                }
              }}
            >
              {copied ? <Check size={16} /> : <Copy size={16} />}
              {copied ? "Link copied" : "Copy view link"}
            </button>
          </>
        ) : (
          <>
            {catalogue.data?.map((l) => (
              <a
                className="citation"
                key={l.id}
                href={l.url}
                target="_blank"
                rel="noreferrer"
              >
                <b>
                  {l.name} · {l.source} <ExternalLink size={13} />
                </b>
                <p>
                  {l.periods.join(" / ")} · {l.coverage}
                </p>
              </a>
            ))}
            <p>
              EC JRC/Google supplied the surface water layer. Pekel et al.
              (2016), Nature 540, 418–422.{" "}
              <a
                href="https://doi.org/10.1038/nature20584"
                target="_blank"
                rel="noreferrer"
                className="link"
              >
                Study
              </a>
            </p>
            <p>
              Epicentres show locations. Estimating population affected also
              requires a shaking footprint, an exposure model and uncertainty
              estimates.
            </p>
          </>
        )}
      </dialog>
    </>
  );
}
createRoot(document.getElementById("root")!).render(
  <QueryClientProvider client={new QueryClient()}>
    <App />
  </QueryClientProvider>,
);
