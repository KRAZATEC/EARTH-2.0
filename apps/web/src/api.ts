import { useQuery } from "@tanstack/react-query";
export type XY = [number, number];
export type Place = { id: string; name: string; center: XY; flag: string };
export type Country = Place & {
  wb: string;
  region: string;
  indicators: Record<string, { value: number; year: number; unit: string }>;
};
export type Layer = {
  id: string;
  name: string;
  unit: string;
  source: string;
  coverage: string;
  url: string;
  release_id: string;
  periods: string[];
  generated: number;
  checked: number;
  stale: boolean;
  tiles?: string;
  max_zoom: number;
  pairs?: string[];
  legend?: [number[], string[]];
};
export type Quake = {
  id: string;
  geometry: { coordinates: XY };
  properties: {
    observed_at: number;
    magnitude?: number;
    depth_km?: number;
    place: string;
    source: string;
    url: string;
    status: string;
  };
};
export type Route = {
  geometry: { coordinates: XY[] };
  properties: { model: string; length: number };
};
export type Trade = {
  partners: { partner: string; usd: number }[];
  coverage: string[];
};
export type Wars = { conflicts: { id: string; sides: string[][] }[] };
export type Shape =
  | { type: "Polygon"; coordinates: XY[][] }
  | { type: "MultiPolygon"; coordinates: XY[][][] };
export class HttpError extends Error {
  constructor(public status: number) {
    super(String(status));
  }
}
export function useData<T>(path: string, enabled = true, interval?: number) {
  return useQuery<T>({
    queryKey: [path],
    enabled,
    staleTime: 60000,
    refetchInterval: interval,
    retry: 1,
    queryFn: async ({ signal }) => {
      const response = await fetch("/v1/" + path, { signal });
      if (!response.ok) throw new HttpError(response.status);
      return response.json();
    },
  });
}
export const format = (ms: number, options: Intl.DateTimeFormatOptions) =>
  new Date(ms).toLocaleString("en-GB", { ...options, timeZone: "UTC" });
export const date = (ms: number) =>
  format(ms, { day: "numeric", month: "short" });
export const time = (ms: number) =>
  format(ms, { hour: "2-digit", minute: "2-digit" });
export const coord = ([x, y]: XY) =>
  Math.abs(y).toFixed(2) +
  "°" +
  (y < 0 ? "S" : "N") +
  "  " +
  Math.abs(x).toFixed(2) +
  "°" +
  (x < 0 ? "W" : "E");
export const level = (mag = 0) =>
  mag >= 6 ? "red" : mag >= 5 ? "orange" : mag ? "amber" : "violet";
