"""Keep the interactive README tied to the replayable seed data."""

import json
import re
from urllib.parse import parse_qs, urlsplit
from xml.etree import ElementTree

from earth.db import ROOT

README = (ROOT / "README.md").read_text(encoding="utf-8")
LINKS = re.findall(r'(?:\]\(|(?:href|src)=")([^)"\s]+)', README)


def test_readme_links_and_previews():
    for link in LINKS:
        url = urlsplit(link)
        if url.scheme:
            continue
        if url.path:
            assert (ROOT / url.path).is_file(), link
        elif url.fragment:
            assert f"## {url.fragment.replace('-', ' ')}" in README.lower(), link
    assert README.count("<details>") == README.count("</details>")
    ElementTree.parse(ROOT / "docs/media/earth.svg")


def test_embedded_map(client):
    inline = json.loads(README.split("```geojson\n")[1].split("\n```")[0])
    regional = next(urlsplit(link) for link in LINKS if "/v1/events?" in link)
    result = client.get(regional.path + "?" + regional.query)
    assert result.status_code == 200
    expected = {item["id"]: item for item in result.json()["features"]}
    assert len(expected) == len(inline["features"]) == 19
    assert sum(p["properties"]["Magnitude"] >= 5 for p in inline["features"]) == 6
    for point in inline["features"]:
        props = point["properties"]
        row = expected[props["USGS"]]
        assert row["geometry"] == point["geometry"]
        assert row["properties"]["magnitude"] == props["Magnitude"]
        assert round(row["properties"]["depth_km"], 2) == props["Depth (km)"]
    for filename, count in [("routes", 3), ("earthquakes", 105)]:
        data = json.loads((ROOT / f"docs/maps/{filename}.geojson").read_bytes())
        assert len(data["features"]) == count


def test_local_presets(client):
    layers = {layer["id"]: layer for layer in client.get("/v1/layers").json()}
    for link in LINKS:
        url = urlsplit(link)
        if url.hostname != "127.0.0.1":
            continue
        if url.path.startswith("/v1/"):
            assert client.get(url.path + "?" + url.query).status_code == 200
            continue
        if not url.query:
            continue
        query = {k: v[0] for k, v in parse_qs(url.query).items()}
        if "country" in query:
            assert client.get("/v1/countries/" + query["country"]).status_code == 200
        if "overlay" in query:
            layer = layers[query["overlay"]]
            for key in ("temp", "year"):
                if key in query:
                    assert query[key] in layer["periods"]
            if "pair" in query:
                assert query["pair"] in layer["pairs"]
        if "snapshot" in query:
            assert query["snapshot"] == layers["earthquake"]["release_id"]
            if "selected" in query:
                result = client.get(
                    "/v1/events", params={"snapshot": query["snapshot"], "min_mag": query.get("mag", 4.5)}
                )
                assert query["selected"] in {q["id"] for q in result.json()["features"]}
