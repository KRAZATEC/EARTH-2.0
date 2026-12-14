import json
from datetime import UTC, datetime

import numpy as np
import pytest
from sqlalchemy import func, select

from earth import api, db, geo, ingest


def test_seed_and_replay(client):
    original = (db.DATA / "usgs.json").read_bytes()
    ingest.seed()
    with db.engine.begin() as conn:
        first = db.published(conn)
        count = conn.scalar(select(func.count()).select_from(db.events))
        assert ingest.publish(conn, original) == first.id
        assert count == conn.scalar(select(func.count()).select_from(db.events))
        assert count == len(client.get("/v1/events").json()["features"])


def test_revision_membership_and_rollback(client):
    feed = db.load("usgs")
    feed["metadata"]["generated"] += 1
    f = feed["features"][0]
    f["properties"]["updated"] += 1
    f["geometry"]["coordinates"] = [-179.91, 1, 42]
    removed = feed["features"].pop()
    feed["metadata"]["count"] -= 1
    with db.engine.begin() as conn:
        first = db.published(conn)
        ingest.publish(conn, json.dumps(feed).encode())

    def ids(path):
        return [x["id"] for x in client.get("/v1/events?" + path).json()["features"]]

    assert ids("bbox=178,-5,-178,5").count(f["id"]) == 1
    assert f["id"] not in ids("bbox=127,27,129,29")
    assert removed["id"] not in ids("")
    assert removed["id"] in ids("snapshot=" + first.id)
    with db.engine.begin() as conn:
        ingest.switch(conn, first.id)
    assert f["id"] in ids("bbox=127,27,129,29")


def test_failed_refresh(client, monkeypatch, tmp_path):
    prev = client.get("/v1/layers").json()[0]
    feed = db.load("usgs")
    feed["features"][0]["geometry"]["coordinates"][0] = 400
    monkeypatch.setattr(ingest, "ROOT", tmp_path)
    monkeypatch.setattr(ingest, "download", lambda: json.dumps(feed).encode())
    with pytest.raises(ValueError):
        ingest.refresh()
    assert prev == client.get("/v1/layers").json()[0]
    monkeypatch.setattr(api, "now", lambda: prev["generated"] + 901000)
    assert client.get("/v1/layers").json()[0]["stale"]


def test_profiles_and_filters(client):
    assert client.get("/v1/countries?q=indo").json()[0]["id"] == "IDN"
    for iso, value in [("IDN", 285721236), ("JPN", 123366734), ("BRA", 212812405)]:
        metrics = client.get("/v1/countries/" + iso).json()["indicators"]
        assert metrics["SP.POP.TOTL"]["value"] == value
        assert len(metrics) == 3
        assert metrics["SP.DYN.LE00.IN"]["unit"] == "years"
    assert client.get("/v1/countries/ATC").json()["indicators"] == {}
    for query in ["bbox=1,2,3", "bbox=0,-91,10,4", "min_mag=-1", "from=2001-01-01T00:00:00Z"]:
        assert client.get("/v1/events?" + query).status_code == 422
    assert client.get("/v1/layers?snapshot=unknown").status_code == 410
    f = client.get("/v1/events").json()["features"][0]
    time = f["properties"]["observed_at"]

    def stamp(t):
        return datetime.fromtimestamp(t / 1000, UTC).isoformat()

    for shift, count in [(0, 1), (-1, 0)]:
        response = client.get(
            "/v1/events", params={"from": stamp(time + shift), "to": stamp(time + shift + 1)}
        )
        assert len(response.json()["features"]) == count


@pytest.mark.parametrize(
    "lon,lat,expected",
    [
        (106.84, -6.2, 19390.355),
        (107.6, -6.9, 30847.875),
        (112.75, -7.26, 13795.252),
        (98.67, 3.59, 12520.538),
        (110.37, -7.8, 12729.187),
    ],
)
def test_pixels(client, lon, lat, expected):
    response = client.get(
        "/v1/layers/population/sample", params={"period": 2020, "lon": lon, "lat": lat}
    ).json()
    assert response["value"] == pytest.approx(expected, abs=0.001)


def test_grids(client):
    assert geo.bounds(0, 0, 0) == (-180, -90, 0, 90)
    assert geo.bounds(0, 1, 0) == (0, -90, 180, 90)
    assert geo.sample("population-2020", 0, 0) is None
    grid = np.ma.array([[10.0, 30.0], [80.0, 0.0]], mask=[[False, False], [False, True]])
    totals = geo.weighted_parts(grid, np.array([0, 60])).sum(axis=(1, 2))
    assert totals[0] / totals[1] == pytest.approx((10 + 30 + 40) / 2.5)
    for layer in client.get("/v1/layers").json():
        if "tiles" not in layer:
            continue
        for period in layer["periods"]:
            z = min(4, layer["max_zoom"])
            invalid = layer["tiles"].format(period=period, z=layer["max_zoom"] + 1, x=0, y=0)
            assert client.get(invalid).status_code == 404
            path = layer["tiles"].format(period=period, z=z, x=26 >> (4 - z), y=8 >> (4 - z))
            response = client.get(path)
            assert response.content.startswith(b"\x89PNG")
            assert "immutable" in response.headers["cache-control"]
    assert geo.sample("water-1984-2021", 145, -10) is None


def test_pilot(client):
    assert client.get("/v1/conflicts?year=2024").json()["count"] == 4
    assert client.get("/v1/conflicts?year=2024&iso3=USA").json()["count"] == 1
    assert client.get("/v1/trade?origin=IDN&year=2021").status_code == 422
    assert client.get("/v1/trade?origin=IDN&year=2020").json()["partners"][0]["partner"] == "CHN"
    for pair in api.routes:
        assert (
            client.get("/v1/routes", params={"pair": pair}).json()["properties"]["label"] == "Modelled route"
        )
    assert client.get("/v1/events?kind=wildfires").json()["features"]
