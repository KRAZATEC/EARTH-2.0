"""Regenerate the GitHub maps and banner from the bundled snapshot, offline."""

import json
import math
from datetime import UTC, datetime
from pathlib import Path
from xml.etree import ElementTree

import numpy as np
import shapely
from regional_map import render

ROOT = Path(__file__).resolve().parents[1]
MAPS = ROOT / "docs/maps"
MEDIA = ROOT / "docs/media"


def load(name):
    return json.loads((ROOT / "catalog" / f"{name}.json").read_bytes())


def quake_points():
    for item in load("usgs")["features"]:
        info = item["properties"]
        lon, lat, depth = item["geometry"]["coordinates"]
        if info["type"] != "earthquake" or info["mag"] < 4.5:
            continue
        stamp = datetime.fromtimestamp(info["time"] / 1000, UTC)
        yield {
            "type": "Feature",
            "geometry": {"type": "Point", "coordinates": [lon, lat]},
            "properties": {
                "Place": info["place"],
                "Magnitude": info["mag"],
                "Depth (km)": round(depth, 2),
                "UTC": stamp.strftime("%Y-%m-%d %H:%M"),
                "USGS": item["id"],
                "marker-color": "#e66a29" if info["mag"] >= 5 else "#218c86",
                "marker-size": "small",
            },
        }


def sea_routes():
    for (name, data), colour in zip(
        load("routes").items(), ["#1174b2", "#de6320", "#087674"], strict=True
    ):
        yield {
            "type": "Feature",
            "geometry": data["geometry"],
            "properties": {
                "Modelled route": name,
                "Length (km)": round(data["properties"]["length"]),
                "Model": data["properties"]["model"],
                "stroke": colour,
                "stroke-width": 4,
            },
        }


def regional(points):
    for feature in points:
        x, y = feature["geometry"]["coordinates"]
        if 95 <= x <= 141 and -12 <= y <= 8:
            yield feature


def collection(features):
    return {"type": "FeatureCollection", "features": list(features)}


def banner(events):
    """Orthographic projection centred on 118° E. Dots sample Natural Earth land."""
    cx, cy, radius = 912, 113, 252
    rows, cols = np.mgrid[2:234:4, 658:1167:4]
    x, y = (cols - cx) / radius, (cy - rows) / radius
    valid = x * x + y * y < 1
    lon = (
        118 + np.degrees(np.arctan2(x, np.sqrt(np.maximum(0, 1 - x * x - y * y)))) + 180
    ) % 360 - 180
    lat = np.degrees(np.arcsin(y))
    land = np.zeros_like(valid)
    for geom in load("boundaries").values():
        land |= shapely.contains_xy(shapely.from_geojson(json.dumps(geom)), lon, lat)
    dots = "".join(
        f"M{i} {j}h.1"
        for i, j in zip(cols[land & valid], rows[land & valid], strict=True)
    )
    grid = []
    for a in range(0, 90, 15):
        rx = radius * math.sin(math.radians(a))
        ry = radius * math.sin(math.radians(a))
        grid.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx:.2f}" ry="{radius}"/>')
        for sign in (-1, 1):
            grid.append(f'<path d="M650 {cy + sign * ry:.2f}h520"/>')
    pings = []
    for i, event in enumerate(events):
        if event["properties"]["Magnitude"] < 5:
            continue
        lon, lat = map(math.radians, event["geometry"]["coordinates"])
        px = cx + radius * math.sin(lon - math.radians(118)) * math.cos(lat)
        py = cy - radius * math.sin(lat)
        pings.append(
            f'<g transform="translate({px:.2f} {py:.2f})"><circle r="3.7" fill="#ffba6b"/><circle r="8" class="ping" style="animation-delay:-{i * 0.43:.2f}s"/></g>'
        )
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="234" viewBox="0 0 1200 234" role="img" aria-labelledby="title desc">
<title id="title">EARTH 2.0 · Planetary explorer</title>
<desc id="desc">A dotted globe centred on Indonesia. Orange rings mark M5+ earthquakes in the regional example.</desc>
<defs>
  <linearGradient id="bg"><stop stop-color="#070d18"/><stop offset="1" stop-color="#0b2234"/></linearGradient>
  <radialGradient id="ocean"><stop stop-color="#0b3042"/><stop offset=".91" stop-color="#081f33"/><stop offset="1" stop-color="#114059"/></radialGradient>
  <linearGradient id="land"><stop stop-color="#1e787e"/><stop offset=".55" stop-color="#6ffadd"/><stop offset="1" stop-color="#247785"/></linearGradient>
  <clipPath id="edge"><circle cx="{cx}" cy="{cy}" r="{radius}"/></clipPath>
  <style>
  .ping{{fill:none;stroke:#ffa950;stroke-width:1.5;animation:pulse 3.6s ease-out infinite}}
  @keyframes pulse{{0%,15%{{r:5px;opacity:1}} 85%,100%{{r:23px;opacity:0}}}}
  @media(prefers-reduced-motion:reduce){{.ping{{animation:none}}}}
  </style>
</defs>
<rect width="1200" height="234" fill="url(#bg)" rx="18"/>
<g font-family="Arial, Helvetica, sans-serif" transform="translate(54 0)">
  <path d="M0 45h36" stroke="#53ebcb" stroke-width="3"/>
  <text x="51" y="51" fill="#63ecd4" font-size="16" letter-spacing="4" font-weight="600">PLANETARY EXPLORER</text>
  <text x="-4" y="148" fill="#f4f8ff" font-size="95" letter-spacing="2" font-weight="bold">EARTH <tspan fill="#55e8cd">2.0</tspan></text>
  <text y="194" fill="#bdcfe0" font-size="22">Rotate the globe. Inspect an event. Share the view.</text>
</g>
<g stroke="#2a687e" fill="none"><circle cx="{cx}" cy="{cy}" r="266"/><circle cx="{cx}" cy="{cy}" r="275" stroke-width="7" stroke-dasharray="1 10"/></g>
<circle cx="{cx}" cy="{cy}" r="{radius}" fill="url(#ocean)" stroke="#55a3b5" stroke-width="1.3"/>
<g clip-path="url(#edge)" stroke="#4895a4" stroke-opacity=".4" stroke-width=".8" fill="none">{"".join(grid)}</g>
<path stroke="url(#land)" stroke-width="2.6" stroke-linecap="round" d="{dots}"/>
{"".join(pings)}
</svg>"""
    ElementTree.fromstring(svg)
    return svg + "\n"


def main():
    MAPS.mkdir(parents=True, exist_ok=True)
    MEDIA.mkdir(parents=True, exist_ok=True)
    points = list(quake_points())
    local = list(regional(points))
    for name, items in [
        ("earthquakes", points),
        ("indonesia", local),
        ("routes", sea_routes()),
    ]:
        (MAPS / f"{name}.geojson").write_text(
            json.dumps(collection(items), indent=2, ensure_ascii=False) + "\n",
            encoding="utf8",
        )
    (MEDIA / "earth.svg").write_text(banner(local), encoding="utf8")
    render(local, load("boundaries"), MEDIA / "indonesia.png")
    path = ROOT / "README.md"
    before, start, tail = path.read_text(encoding="utf8").partition(
        "<!-- regional-events -->"
    )
    _, end, after = tail.partition("<!-- /regional-events -->")
    if not start or not end:
        raise ValueError("README is missing the regional event table markers")
    rows = [
        "| Map | Location · USGS | Magnitude | Depth (km) | Date and time (UTC) |",
        "| ---: | --- | ---: | ---: | --- |",
    ]
    for number, event in enumerate(local, 1):
        props = event["properties"]
        url = "https://earthquake.usgs.gov/earthquakes/eventpage/" + props["USGS"]
        rows.append(
            f"| {number} | [{props['Place']}]({url}) | {props['Magnitude']:.1f} "
            f"| {props['Depth (km)']:.1f} | {props['UTC']} |"
        )
    path.write_text(
        before + start + "\n\n" + "\n".join(rows) + "\n\n" + end + after,
        encoding="utf8",
    )


if __name__ == "__main__":
    main()
