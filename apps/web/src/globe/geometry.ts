import type { Shape, XY } from "../api";
export function polygons(shape: Shape) {
  return shape.type === "Polygon" ? [shape.coordinates] : shape.coordinates;
}
function inside(ring: XY[], [x, y]: XY) {
  let hit = false;
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    const [a, b] = ring[i],
      [c, d] = ring[j];
    if (b > y !== d > y && x < ((c - a) * (y - b)) / (d - b) + a) hit = !hit;
  }
  return hit;
}
export function contains(shape: Shape, xy: XY) {
  return polygons(shape).some(
    ([ring, ...holes]) => inside(ring, xy) && !holes.some((h) => inside(h, xy)),
  );
}
export function borders(
  shapes: Record<string, Shape>,
  selected: string,
  participants: string[],
) {
  const canvas = document.createElement("canvas");
  canvas.width = 5400;
  canvas.height = 2700;
  const ctx = canvas.getContext("2d")!;
  ctx.lineJoin = "round";
  for (const [id, shape] of Object.entries(shapes)) {
    const active = id === selected,
      conflict = participants.includes(id);
    ctx.strokeStyle = conflict
      ? "#ff597a"
      : active
        ? "#6ef9d5"
        : "rgba(196,222,241,.45)";
    ctx.lineWidth = active || conflict ? 2.6 : 1;
    ctx.fillStyle = conflict ? "#ff3453aa" : "#19d8ac50";
    ctx.beginPath();
    for (const poly of polygons(shape))
      for (const ring of poly) {
        ring.forEach(([lon, lat], i) =>
          ctx[i ? "lineTo" : "moveTo"]((lon + 180) * 15, (90 - lat) * 15),
        );
        ctx.closePath();
      }
    if (active || conflict) ctx.fill("evenodd");
    ctx.stroke();
  }
  return canvas;
}
