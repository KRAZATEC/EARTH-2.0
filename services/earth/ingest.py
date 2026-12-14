import hashlib
import json
import sys
import time
import uuid
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime

import httpx
from pydantic import BaseModel, Field
from sqlalchemy import select

from .db import DATA, ROOT, current, engine, events, members, migrate, now, published, releases, runs

URL = "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/4.5_week.geojson"


class Point(BaseModel, allow_inf_nan=False):
    external: str = Field(min_length=1)
    updated: int = Field(gt=0)
    observed: int = Field(gt=0)
    lon: float = Field(ge=-180, le=180)
    lat: float = Field(ge=-90, le=90)
    depth: float = Field(ge=-100, le=1000)
    mag: float = Field(ge=-2, le=11)
    place: str
    url: str = Field(pattern=r"^https://earthquake\.usgs\.gov/")
    status: str


def parse(doc):
    meta = doc["metadata"]
    generated = int(meta["generated"])
    if (
        doc["type"] != "FeatureCollection"
        or meta["count"] != len(doc["features"])
        or generated > now() + 300000
    ):
        raise ValueError("Unexpected feed metadata")
    latest = {}
    for feature in doc["features"]:
        p, g = feature["properties"], feature["geometry"]
        if p["type"] != "earthquake":
            continue
        if g["type"] != "Point":
            raise ValueError("Invalid geometry")
        x, y, z = g["coordinates"]
        q = Point(
            external=feature["id"],
            observed=p["time"],
            updated=p["updated"],
            lon=x,
            lat=y,
            depth=z,
            mag=p["mag"],
            place=p["place"] or "Unnamed epicentre",
            url=p["url"],
            status=p["status"],
        )
        if q.observed > generated or q.updated < q.observed or q.updated > generated + 300000:
            raise ValueError("Invalid timestamp")
        if q.external not in latest or q.updated > latest[q.external].updated:
            latest[q.external] = q
    if not latest:
        raise ValueError("Empty weekly snapshot")
    return generated, latest


def log(conn, result, rid):
    conn.execute(runs.insert().values(id=uuid.uuid4().hex, at=now(), result=result, release=rid))


def publish(conn, raw, checked=None):
    digest = hashlib.sha256(raw).hexdigest()
    generated, latest = parse(json.loads(raw))
    rid = "usgs-" + digest[:16]
    previous = published(conn)
    if previous and generated < previous.generated:
        raise ValueError("Older feed")
    if previous and previous.id == rid:
        conn.execute(releases.update().where(releases.c.id == rid).values(checked=checked or now()))
        log(conn, "unchanged", rid)
        return rid
    if not published(conn, rid):
        conn.execute(
            releases.insert().values(id=rid, generated=generated, checked=checked or now(), checksum=digest)
        )
        prior = {}
        stmt = (
            select(events.c.external, events.c.updated, events.c.key)
            .where(events.c.external.in_(latest))
            .order_by(events.c.updated)
        )
        for row in conn.execute(stmt):
            prior[row.external] = row
        for code, q in latest.items():
            key = f"{code}:{q.updated}"
            if code in prior and prior[code].updated >= q.updated:
                key = prior[code].key
            else:
                conn.execute(events.insert().values(key=key, **q.model_dump()))
            conn.execute(members.insert().values(release=rid, event=key))
    switch(conn, rid)
    return rid


def switch(conn, rid):
    if not published(conn, rid):
        raise ValueError("Unknown release")
    conn.execute(current.delete().where(current.c.source == "usgs"))
    conn.execute(current.insert().values(source="usgs", release=rid))
    log(conn, "published", rid)


def seed():
    with engine.begin() as conn:
        migrate(conn)
        if not published(conn):
            raw = (DATA / "usgs.json").read_bytes()
            publish(conn, raw, json.loads(raw)["metadata"]["generated"])


def download():
    for attempt in range(4):
        try:
            response = httpx.get(URL, timeout=30, follow_redirects=True)
            response.raise_for_status()
            return response.content
        except httpx.HTTPError as e:
            if attempt == 3:
                raise
            retry = getattr(e, "response", None)
            wait = retry.headers.get("Retry-After") if retry is not None else None
            delay = 2**attempt
            if wait:
                delay = (
                    int(wait)
                    if wait.isdigit()
                    else max(delay, (parsedate_to_datetime(wait) - datetime.now(UTC)).total_seconds())
                )
            time.sleep(delay)


def refresh():
    try:
        raw = download()
        archive = ROOT / "raw" / "usgs"
        archive.mkdir(parents=True, exist_ok=True)
        (archive / (hashlib.sha256(raw).hexdigest() + ".json")).write_bytes(raw)
        with engine.begin() as conn:
            print(publish(conn, raw), flush=True)
    except Exception as error:
        with engine.begin() as conn:
            log(conn, "failed: " + str(error)[:500], None)
        raise


if __name__ == "__main__":
    seed()
    match sys.argv[1:]:
        case ["refresh"]:
            refresh()
        case ["schedule"]:
            while True:
                try:
                    refresh()
                except Exception as error:  # noqa: BLE001 - keep the worker alive after a failed refresh
                    print(error, flush=True)
                time.sleep(300)
        case ["rollback", rid]:
            with engine.begin() as conn:
                switch(conn, rid)
        case ["seed"]:
            pass
        case _:
            raise SystemExit("Use seed, refresh, schedule or rollback <id>")
