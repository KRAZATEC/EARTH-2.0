import hashlib
from contextlib import asynccontextmanager
from datetime import datetime
from typing import Annotated, Literal

from fastapi import FastAPI, HTTPException, Query, Response
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import AwareDatetime
from sqlalchemy import and_, func, or_, select

from .db import DATA, ROOT, engine, events, load, members, now, published
from .geo import STYLES, sample, tile
from .ingest import seed


@asynccontextmanager
async def lifespan(app):
    seed()
    yield


app = FastAPI(title="EARTH 2.0", version="1.0", lifespan=lifespan)
app.add_middleware(GZipMiddleware, minimum_size=1024)
places = load("countries")
outlines = load("boundaries")
flows = load("trade")
routes = load("routes")
conflicts = load("conflicts")
observations = load("eonet")
sources = load("sources")
rasters = {}
for layer in sources:
    layer["release_id"] = layer["id"] + "-20261214"
    if layer["id"] in STYLES:
        assets = [layer["id"] + "-" + p for p in layer["periods"]]
        digest = hashlib.sha256()
        for asset in assets:
            digest.update((DATA / (asset + ".tif")).read_bytes())
        rid = layer["id"] + "-" + digest.hexdigest()[:12]
        rasters[rid] = layer
        layer.update(
            release_id=rid,
            tiles=f"/tiles/{rid}/{{period}}/{{z}}/{{x}}/{{y}}.png",
            legend=STYLES[layer["id"]],
            scheme="geographic-north-origin",
        )
    if layer["id"] == "routes":
        layer["pairs"] = list(routes)


def release(conn, rid):
    rel = published(conn, rid)
    if not rel:
        raise HTTPException(410 if rid else 503, "Snapshot unavailable")
    return {
        "release_id": rel.id,
        "generated": rel.generated,
        "checked": rel.checked,
        "stale": now() - min(rel.generated, rel.checked) > 900000,
    }


@app.get("/v1/layers")
def layers(snapshot: str | None = None):
    with engine.connect() as conn:
        return [dict(s, **release(conn, snapshot)) if s["id"] == "earthquake" else s for s in sources]


@app.get("/v1/countries")
def countries(q: str = Query("", max_length=100)):
    term = q.casefold().strip()
    return sorted(
        [
            {k: p[k] for k in ("id", "flag", "center", "name")}
            for p in places.values()
            if term in p["name"].casefold() or term in (p["id"].lower(), p["flag"].lower())
        ],
        key=lambda p: p["name"],
    )


@app.get("/v1/countries/{code}")
def profile(code: str):
    if code.upper() not in places:
        raise HTTPException(404, "Unknown country")
    return places[code.upper()]


@app.get("/v1/boundaries/ne-5.1.1")
def boundaries(response: Response):
    response.headers["Cache-Control"] = "public,max-age=86400"
    return outlines


def bbox_parts(value):
    try:
        west, south, east, north = map(float, value.split(","))
        if -180 <= west <= 180 and -180 <= east <= 180 and -90 <= south < north <= 90 and west != east:
            return (
                [(west, south, east, north)]
                if west < east
                else [(west, south, 180, north), (-180, south, east, north)]
            )
    except ValueError:
        pass
    raise HTTPException(422, "Invalid bounds")


@app.get("/v1/events")
def query_events(
    kind: Literal["earthquake", "wildfires", "severeStorms"] = "earthquake",
    bbox: str = "-180,-90,180,90",
    min_mag: float = Query(4.5, ge=4.5, le=10),
    start: Annotated[AwareDatetime | None, Query(alias="from")] = None,
    to: AwareDatetime | None = None,
    cursor: int = Query(0, ge=0, le=100000),
    snapshot: str | None = None,
):
    boxes = bbox_parts(bbox)
    with engine.connect() as conn:
        meta = release(conn, snapshot)
        end = round(to.timestamp() * 1000) if to else meta["generated"]
        begin = round(start.timestamp() * 1000) if start else end - 604800000
        if not 0 < end - begin <= 604800000:
            raise HTTPException(422, "Window must be positive and at most seven days")
        features = []
        if kind == "earthquake":
            c = events.c

            def intersects(w, s, e, n):
                if conn.dialect.name == "postgresql":
                    return func.ST_Intersects(
                        func.ST_SetSRID(func.ST_MakePoint(c.lon, c.lat), 4326),
                        func.ST_MakeEnvelope(w, s, e, n, 4326),
                    )
                return and_(c.lon.between(w, e), c.lat.between(s, n))

            stmt = (
                select(events)
                .join(members)
                .where(
                    members.c.release == meta["release_id"],
                    c.observed >= begin,
                    c.observed < end,
                    c.mag >= min_mag,
                    or_(*(intersects(*box) for box in boxes)),
                )
                .order_by(c.observed.desc(), c.external)
                .offset(cursor)
                .limit(501)
            )
            for q in conn.execute(stmt):
                features.append(
                    {
                        "type": "Feature",
                        "id": q.external,
                        "geometry": {"type": "Point", "coordinates": [q.lon, q.lat]},
                        "properties": {
                            "place": q.place,
                            "observed_at": q.observed,
                            "updated_at": q.updated,
                            "magnitude": q.mag,
                            "depth_km": q.depth,
                            "status": q.status,
                            "url": q.url,
                            "source": "USGS",
                        },
                    }
                )
        else:
            latest = {}
            for obs in observations:
                ts = int(datetime.fromisoformat(obs["time"]).timestamp() * 1000)
                if obs["kind"] == kind and begin <= ts < end and ts > latest.get(obs["id"], (0,))[0]:
                    latest[obs["id"]] = (ts, obs)
            for ts, item in sorted(latest.values(), key=lambda t: -t[0]):
                x, y = item["point"][:2]
                if any(w <= x <= e and s <= y <= n for w, s, e, n in boxes):
                    features.append(
                        {
                            "type": "Feature",
                            "id": item["id"],
                            "geometry": {"type": "Point", "coordinates": [x, y]},
                            "properties": {
                                "place": item["place"],
                                "observed_at": ts,
                                "url": item["url"],
                                "source": "NASA EONET",
                                "status": "observation",
                            },
                        }
                    )
            features = features[cursor : cursor + 501]
            meta = {"release_id": "eonet-20261214", "stale": False}
    return {
        "type": "FeatureCollection",
        "features": features[:500],
        "meta": dict(meta, next_cursor=cursor + 500 if len(features) > 500 else None),
    }


@app.get("/v1/layers/{name}/sample")
def inspect(name: str, period: str, lon: float = Query(ge=-180, le=180), lat: float = Query(ge=-90, le=90)):
    layer = next((v for v in rasters.values() if v["id"] == name and period in v["periods"]), None)
    if not layer:
        raise HTTPException(422, "Unsupported grid")
    value = sample(name + "-" + period, lon, lat)
    return {
        "value": value,
        "unit": layer["unit"],
        "period": period,
        "release_id": layer["release_id"],
        "nodata": value is None,
    }


@app.get("/tiles/{rid}/{period}/{z}/{x}/{y}.png")
def imagery(rid: str, period: str, z: int, x: int, y: int):
    layer = rasters.get(rid)
    if (
        not layer
        or period not in layer["periods"]
        or not (0 <= z <= layer["max_zoom"] and 0 <= x < 2 ** (z + 1) and 0 <= y < 2**z)
    ):
        raise HTTPException(404, "Unknown tile")
    return Response(
        tile(layer["id"] + "-" + period, z, x, y),
        media_type="image/png",
        headers={"Cache-Control": "public,max-age=31536000,immutable"},
    )


@app.get("/v1/trade")
def trade(origin: str, year: int = 2020):
    if year != 2020 or origin not in places:
        raise HTTPException(422, "Unsupported year or country")
    return {
        "year": year,
        "origin": origin,
        "partners": flows.get(origin, []),
        "coverage": list(flows),
        "unit": "US$",
    }


@app.get("/v1/conflicts")
def participation(year: int = Query(2024, ge=2019, le=2024), iso3: str | None = None):
    if iso3 and iso3 not in places:
        raise HTTPException(422, "Unknown country")
    rows = {
        r["id"]: r
        for r in conflicts
        if r["year"] == year and (not iso3 or any(iso3 in side for side in r["sides"]))
    }
    return {
        "year": year,
        "conflicts": list(rows.values()),
        "count": len(rows),
        "coverage": "Primary state parties, type 2",
    }


@app.get("/v1/routes")
def route(pair: str):
    if pair not in routes:
        raise HTTPException(422, "Unsupported port pair")
    return routes[pair]


dist = ROOT / "apps/web/dist"
if dist.exists():
    app.mount("/", StaticFiles(directory=dist, html=True), name="web")
