export type Camera = [number, number, number, number, number];
export const overlays = [
  "",
  "population",
  "temperature",
  "water",
  "conflicts",
  "trade",
  "routes",
];
export const hazards = ["earthquake", "wildfires", "severeStorms", ""];
export function restore(query: string) {
  const p = new URLSearchParams(query);
  const value = (key: string, list: string[], fallback: string) =>
    list.includes(p.get(key) ?? "?") ? p.get(key)! : fallback;
  const number = (key: string, lo: number, hi: number, def: number) =>
    p.has(key) && Number(p.get(key)) >= lo && Number(p.get(key)) <= hi
      ? Number(p.get(key))
      : def;
  const cam = p.get("cam")?.split(",").map(Number);
  const to = Date.parse(p.get("to") || ""),
    from = Date.parse(p.get("from") || "");
  const days = p.get("days") === "1" ? 1 : 7;
  return {
    outline: p.get("outline") !== "false",
    country:
      p.get("country") === ""
        ? ""
        : /^[A-Z]{3}$/.test(p.get("country") || "")
          ? p.get("country")!
          : "IDN",
    kind: value("kind", hazards, "earthquake"),
    overlay: value("overlay", overlays, ""),
    opacity: number("opacity", 0, 100, 80),
    mag: number("mag", 4.5, 10, 4.5),
    temp: value("temp", ["1991-2020", "1961-1990"], "1991-2020"),
    year: number("year", 2019, 2024, 2024),
    pair: p.get("pair") || "Singapore–Shanghai",
    selected: p.get("selected") || "",
    days,
    end:
      Number.isFinite(to) &&
      Number.isFinite(from) &&
      to - from === days * 86400000
        ? to
        : 0,
    progress: number("progress", 0, 100, 100),
    snapshot: p.get("snapshot") || "",
    cam:
      cam &&
      cam.length === 5 &&
      cam.every(Number.isFinite) &&
      Math.abs(cam[0]) <= 180 &&
      Math.abs(cam[1]) <= 90 &&
      cam[2] >= 10000 &&
      cam[2] <= 60000000
        ? (cam as Camera)
        : undefined,
  };
}
export type State = ReturnType<typeof restore>;
export function encode(s: State) {
  const p = new URLSearchParams();
  for (const [key, val] of Object.entries(s))
    if (val !== undefined && key !== "end") p.set(key, String(val));
  if (s.end) {
    p.set("from", new Date(s.end - 86400000 * s.days).toISOString());
    p.set("to", new Date(s.end).toISOString());
  }
  return "?" + p.toString();
}
