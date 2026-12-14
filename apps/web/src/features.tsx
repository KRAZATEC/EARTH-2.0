import { useState, useRef, useEffect } from "react";
import {
  CalendarDays,
  ChevronDown,
  Search,
  Pause,
  Play,
  UsersRound,
  HeartPulse,
  ChartNoAxesCombined,
  ArrowUpRight,
  X,
  Globe2,
  ChevronsUpDown,
  ArrowLeft,
  MapPin,
  ChevronRight,
} from "lucide-react";
import {
  coord,
  useData,
  date,
  time,
  level,
  type Place,
  type Country,
  type Quake,
  type Layer,
} from "./api";
import type { State } from "./view";
export function SearchBox({
  places,
  select,
}: {
  places: Place[];
  select: (p: Place) => void;
}) {
  const [query, set] = useState(""),
    [open, show] = useState(false),
    [index, highlight] = useState(0);
  const input = useRef<HTMLInputElement>(null);
  const term = query.toLowerCase().trim();
  const results = places
    .filter(
      (p) =>
        p.name.toLowerCase().includes(term) ||
        [p.id, p.flag].includes(term.toUpperCase()),
    )
    .sort(
      (a, b) =>
        Number(b.name.toLowerCase().startsWith(term)) -
        Number(a.name.toLowerCase().startsWith(term)),
    )
    .slice(0, 7);
  useEffect(() => {
    const slash = (e: KeyboardEvent) => {
      if (e.key === "/" && e.target !== input.current) {
        e.preventDefault();
        input.current?.focus();
      }
    };
    window.addEventListener("keydown", slash);
    return () => window.removeEventListener("keydown", slash);
  }, []);
  const choose = (p: Place) => {
    select(p);
    show(false);
    set("");
    highlight(0);
    input.current?.blur();
  };
  return (
    <div
      className="search"
      onBlur={(e) => {
        if (!e.currentTarget.contains(e.relatedTarget)) show(false);
      }}
    >
      <Search size={17} />
      <input
        aria-label="Search countries"
        placeholder="Search country or code…"
        ref={input}
        value={query}
        role="combobox"
        aria-controls="countries"
        aria-expanded={open}
        aria-activedescendant={open ? "result" + index : undefined}
        onFocus={() => show(true)}
        onChange={(e) => {
          set(e.target.value);
          show(true);
          highlight(0);
        }}
        onKeyDown={(e) => {
          if (e.key === "Escape") {
            show(false);
            set("");
            input.current?.blur();
          }
          if (e.key === "Enter" && results[index]) choose(results[index]);
          if (e.key === "ArrowDown" || e.key === "ArrowUp") {
            e.preventDefault();
            highlight(
              Math.max(
                0,
                Math.min(
                  results.length - 1,
                  index + (e.key === "ArrowDown" ? 1 : -1),
                ),
              ),
            );
          }
        }}
      />
      <kbd>/</kbd>
      {open && (
        <div className="dropdown panel" id="countries" role="listbox">
          {results.map((p, i) => (
            <button
              key={p.id}
              role="option"
              id={"result" + i}
              aria-selected={i === index}
              onMouseDown={(e) => e.preventDefault()}
              onClick={() => choose(p)}
            >
              <Globe2 size={15} />
              {p.name}
              <small>{p.id}</small>
            </button>
          ))}
          {!results.length && <p>No matching countries</p>}
        </div>
      )}
    </div>
  );
}
const metrics = [
  ["SP.POP.TOTL", "Population", UsersRound],
  ["NY.GDP.MKTP.CD", "GDP", ChartNoAxesCombined],
  ["SP.DYN.LE00.IN", "Life expectancy", HeartPulse],
] as const;
export function human(n: number) {
  return new Intl.NumberFormat("en-US", {
    notation: "compact",
    maximumFractionDigits: n >= 1e12 ? 2 : 1,
  }).format(n);
}
export function Profile({ code, close }: { code: string; close: () => void }) {
  const { data: c, isError } = useData<Country>("countries/" + code);
  if (!c)
    return (
      <section className="panel pad">
        {isError ? "Country unavailable" : "Loading profile…"}
      </section>
    );
  return (
    <section className="panel profile">
      <div className="row">
        <span className={"flag " + c.flag}>
          {c.flag === "ID" ? "" : c.flag}
        </span>
        <h2>{c.name}</h2>
        <button
          aria-label="Close country profile"
          className="icon end"
          onClick={close}
        >
          <X size={17} />
        </button>
      </div>
      <div className="stats">
        {metrics.map(([code, title, Icon]) => {
          const m = c.indicators[code];
          return (
            <a
              key={code}
              target="_blank"
              rel="noreferrer"
              className="row"
              title={
                m
                  ? m.value.toLocaleString("en-US") +
                    " " +
                    m.unit +
                    " · World Bank"
                  : "No observation"
              }
              href={
                "https://data.worldbank.org/indicator/" +
                code +
                "?locations=" +
                c.flag
              }
            >
              <Icon size={16} />
              {title}
              <strong className="end">
                {m
                  ? (title === "GDP" ? "$" : "") +
                    (title === "Life expectancy"
                      ? m.value.toFixed(1) + " yrs"
                      : human(m.value))
                  : "—"}
              </strong>
              <small>{m?.year}</small>
            </a>
          );
        })}
      </div>
      <a
        className="source"
        target="_blank"
        rel="noreferrer"
        href={"https://data.worldbank.org/country/" + c.wb}
      >
        World Bank <ArrowUpRight size={13} />
      </a>
    </section>
  );
}
export function Events({
  items,
  source,
  selected,
  select,
  kind,
  error,
  loading,
}: {
  items: Quake[];
  source: Layer;
  selected?: Quake;
  select: (id: string) => void;
  kind: string;
  error: boolean;
  loading: boolean;
}) {
  const [sort, set] = useState(false);
  const list = sort
    ? [...items].sort(
        (a, b) => (b.properties.magnitude ?? 0) - (a.properties.magnitude ?? 0),
      )
    : items;
  const q = selected?.properties;
  const title =
    kind === "earthquake"
      ? "Earthquakes"
      : kind === "wildfires"
        ? "Wildfires"
        : "Storms";
  return (
    <section className="panel events">
      {selected && q ? (
        <div className="detail pad">
          <button className="row link" onClick={() => select("")}>
            <ArrowLeft size={15} />
            Back to events
          </button>
          <h2>
            {q.magnitude && (
              <span className={level(q.magnitude)}>
                M{q.magnitude.toFixed(1)}{" "}
              </span>
            )}
            {q.place}
          </h2>
          <p>
            {date(q.observed_at)} {new Date(q.observed_at).getUTCFullYear()} ·{" "}
            {time(q.observed_at)} UTC
          </p>
          <p>
            <MapPin size={14} /> {coord(selected.geometry.coordinates)}
          </p>
          {q.depth_km != null && (
            <p>
              Depth <b>{q.depth_km.toFixed(1)} km</b>
            </p>
          )}
          <p>
            Status <b style={{ textTransform: "capitalize" }}>{q.status}</b>
          </p>
          <a href={q.url} target="_blank" rel="noreferrer" className="link">
            Open {q.source} record <ArrowUpRight size={15} />
          </a>
        </div>
      ) : (
        <>
          <div className="row event-head">
            <h3>{title} in view</h3>
            <span className="count">{items.length}</span>
            {kind === "earthquake" && (
              <button
                title={sort ? "Sort by time" : "Sort by magnitude"}
                aria-label="Sort events by magnitude"
                aria-pressed={sort}
                onClick={() => set(!sort)}
                className="end icon"
              >
                <ChevronsUpDown size={16} />
              </button>
            )}
          </div>
          <div className="event-list">
            {error ? (
              <p>Event request failed.</p>
            ) : loading ? (
              <p>Loading events…</p>
            ) : !items.length ? (
              <p>No events match this view and time range.</p>
            ) : (
              list.map(({ id, properties: q }) => (
                <button
                  className="event row"
                  key={id}
                  onClick={() => select(id)}
                  title={q.place}
                >
                  <b className={"badge " + level(q.magnitude)}>
                    {q.magnitude
                      ? "M " + q.magnitude.toFixed(1)
                      : kind === "wildfires"
                        ? "Fire"
                        : "Storm"}
                  </b>
                  <span>
                    <strong>{q.place.replace(/^.*? km [A-Z]+ of /, "")}</strong>
                    <small>
                      {date(q.observed_at)} · {time(q.observed_at)} UTC
                    </small>
                  </span>
                  <ChevronRight size={15} className="end" />
                </button>
              ))
            )}
          </div>
          <div
            className="fresh"
            title={
              source.checked
                ? "Last check " + new Date(source.checked).toUTCString()
                : source.coverage
            }
          >
            <i className={source.stale ? "stale" : ""} />
            {source.source} ·{" "}
            {source.checked
              ? (source.stale ? "Stale · " : "Checked ") +
                date(source.checked) +
                " " +
                time(source.checked) +
                " UTC"
              : "Snapshot"}
          </div>
        </>
      )}
    </section>
  );
}
export function Timeline({
  state: s,
  update,
  end,
  items,
}: {
  state: State;
  update: (v: Partial<State>) => void;
  end: number;
  items: Quake[];
}) {
  const [playing, play] = useState(false);
  const start = end - s.days * 86400000;
  const bars = Array.from({ length: 70 }, () => 0);
  for (const q of items) {
    const i = Math.floor(
      (70 * (q.properties.observed_at - start)) / (end - start),
    );
    if (i >= 0 && i < 70) bars[i]++;
  }
  const max = Math.max(...bars, 1);
  useEffect(() => {
    if (!playing) return;
    const id = setTimeout(() => {
      if (s.progress >= 100) play(false);
      else update({ progress: Math.min(100, s.progress + 1) });
    }, 110);
    return () => clearTimeout(id);
  }, [playing, s.progress]);
  const at = (i: number) => start + ((end - start) * i) / 100;
  return (
    <footer className="panel timeline">
      <div className="period">
        <CalendarDays size={17} />
        <select
          aria-label="Event time window"
          value={s.days}
          onChange={(e) => {
            play(false);
            update({ days: +e.target.value, progress: 100, selected: "" });
          }}
        >
          <option value="7">Past 7 days</option>
          <option value="1">Past 24 hours</option>
        </select>
        <ChevronDown size={14} />
      </div>
      <button
        className="play"
        aria-label={playing ? "Pause timeline" : "Play timeline"}
        onClick={() => {
          if (!playing && s.progress >= 100)
            update({ progress: 0, selected: "" });
          play(!playing);
        }}
      >
        {playing ? (
          <Pause size={16} fill="currentColor" />
        ) : (
          <Play size={15} fill="currentColor" />
        )}
      </button>
      <div className="rail">
        <div className="bins" aria-hidden>
          {bars.map((n, i) => (
            <i
              key={i}
              className={(i / 70) * 100 < s.progress ? "filled" : ""}
              style={{ height: n ? 5 + (15 * n) / max : 3 }}
            />
          ))}
        </div>
        <input
          aria-label="Time playback"
          type="range"
          value={s.progress}
          min={0}
          max={100}
          onChange={(e) => {
            play(false);
            update({ progress: +e.target.value, selected: "" });
          }}
          style={{
            background:
              "linear-gradient(to right,var(--mint) " +
              s.progress +
              "%,#334554 0)",
          }}
        />
        <div className="ticks">
          {Array.from({ length: s.days === 7 ? 8 : 5 }, (_, i) => (
            <small key={i}>
              {s.days === 7 ? date(at((i * 100) / 7)) : time(at(i * 25))}
            </small>
          ))}
        </div>
      </div>
      <div className="current">
        {date(at(s.progress))} {new Date(at(s.progress)).getUTCFullYear()}
        <small>{time(at(s.progress))} UTC</small>
      </div>
    </footer>
  );
}
