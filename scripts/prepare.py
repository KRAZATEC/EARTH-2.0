"""Run from repository root after downloading public inputs. Produces offline release files."""

import csv
import datetime as dt
import gzip
import hashlib
import json
import shutil
import zipfile
from importlib.metadata import version
from pathlib import Path

import numpy as np
import pyogrio
import rasterio
import searoute
import shapely
from rasterio.transform import from_bounds
from scipy.io import netcdf_file

raw = Path("raw")
out = Path("catalog")
public = Path("apps/web/public")
for path in [out, public]:
    path.mkdir(parents=True, exist_ok=True)


def read(file):
    return json.loads((raw / file).read_bytes())


def save(key, data):
    (out / key).write_text(
        json.dumps(data, allow_nan=False, ensure_ascii=False, separators=(",", ":")),
        encoding="utf8",
    )


def countries():
    indicators = {}
    for name, unit in [
        ("SP.POP.TOTL", "people"),
        ("income", "current US$"),
        ("health", "years"),
    ]:
        meta, rows = read(name + ".json")
        assert meta["pages"] == 1 and len(rows) == meta["total"]
        for r in sorted(rows, key=lambda row: row["date"], reverse=True):
            if r["value"] is None:
                continue
            indicators.setdefault(r["countryiso3code"], {}).setdefault(
                r["indicator"]["id"],
                {"value": r["value"], "year": int(r["date"]), "unit": unit},
            )
    cols = [
        "NAME_LONG",
        "ISO_A3_EH",
        "ISO_A2_EH",
        "ADM0_A3",
        "WB_A3",
        "LABEL_X",
        "LABEL_Y",
        "REGION_UN",
        "ISO_N3_EH",
    ]
    meta, _, wkb, arr = pyogrio.raw.read(str(raw / "ne.zip"), columns=cols)
    places = {}
    shapes = {}
    codes = {}
    for i, b in enumerate(wkb):
        a = dict(zip(meta["fields"], [x[i] for x in arr]))
        code = a["ISO_A3_EH"] if a["ISO_A3_EH"] != "-99" else a["ADM0_A3"]
        if code in places:
            code = a["ADM0_A3"]
        assert code not in places
        wb = a["WB_A3"] if a["WB_A3"] != "-99" else code
        if code == "KOS":
            wb = "XKX"
        shape = shapely.from_wkb(b)
        coords = [round(a["LABEL_X"], 3), round(a["LABEL_Y"], 3)]
        places[code] = {
            "id": code,
            "name": a["NAME_LONG"],
            "flag": a["ISO_A2_EH"],
            "wb": wb,
            "region": a["REGION_UN"],
            "center": coords,
            "extent": shape.bounds,
            "indicators": indicators.get(wb, {}),
        }
        shapes[code] = json.loads(
            shapely.to_geojson(shapely.set_precision(shape.simplify(0.035), 0.001))
        )
        if a["ISO_N3_EH"] != "-99" and a["ISO_A3_EH"] != "-99":
            codes[int(a["ISO_N3_EH"])] = code
    save("countries.json", places)
    save("boundaries.json", shapes)
    print(len(places), "countries", places["IDN"], flush=True)
    codes.update(
        {
            36: "AUS",
            699: "IND",
            842: "USA",
            251: "FRA",
            381: "ITA",
            757: "CHE",
            579: "NOR",
            826: "GBR",
        }
    )
    trade = {}
    unknown = {}
    for country in ["IDN", "JPN", "BRA", "IND"]:
        if not (raw / (country + ".json")).exists():
            continue
        rows = read(country + ".json")["data"]
        exports = {}
        for r in rows:
            assert (
                r["flowCode"] == "X"
                and r["cmdCode"] == "TOTAL"
                and r["refYear"] == 2020
                and r["partner2Code"] == 0
            )
            partner = codes.get(r["partnerCode"])
            if partner and partner != country:
                assert partner not in exports
                exports[partner] = r["primaryValue"]
            elif r["partnerCode"]:
                unknown[str(r["partnerCode"])] = True
        trade[country] = [
            {"partner": k, "usd": v}
            for k, v in sorted(exports.items(), key=lambda p: -p[1])[:10]
        ]
    save(
        "unmatched.json",
        {
            "partnerCodes": list(unknown),
            "noIndicators": [k for k, v in places.items() if not v["indicators"]],
        },
    )
    save("trade.json", trade)
    with zipfile.ZipFile(raw / "ucdp.zip") as z:
        rows = csv.DictReader(z.read(z.namelist()[0]).decode("utf-8-sig").splitlines())
        conflicts = []
        for r in rows:
            if r["type_of_conflict"] != "2" or int(r["year"]) < 2019:
                continue
            sides = []
            for side in ["side_a", "side_b"]:
                names = [
                    s.removeprefix("Government of ").split(" (")[0]
                    for s in r[side].split(", ")
                ]
                sides.append(
                    [
                        {
                            "Russia": "RUS",
                            "United States of America": "USA",
                            "Iran": "IRN",
                            "United Kingdom": "GBR",
                        }.get(name)
                        or next(k for k, v in places.items() if v["name"] == name)
                        for name in names
                    ]
                )
            conflicts.append(
                {"year": int(r["year"]), "id": r["conflict_id"], "sides": sides}
            )
    save("conflicts.json", conflicts)


def raster(name, data, bounds, nodata):
    h, w = data.shape
    with rasterio.open(
        out / (name + ".tif"),
        "w",
        driver="COG",
        width=w,
        height=h,
        crs="EPSG:4326",
        count=1,
        compress="DEFLATE",
        transform=from_bounds(*bounds, w, h),
        dtype=data.dtype,
        nodata=nodata,
        overviews="NONE",
    ) as dst:
        dst.write(data, 1)


def grids():
    with rasterio.open(raw / "indonesia.tif") as src:
        raster("population-2020", src.read(1), src.bounds, src.nodata)
    with rasterio.open(raw / "change.tif") as src:
        window = rasterio.windows.Window(16000, 8000, 6000, 6000)
        data = src.read(1, window=window)
        # JRC occurrence change intensity uses a 100 point offset and special mask values.
        raster(
            "water-1984-2021",
            np.where(data > 200, -128, data.astype("int16") - 100).astype("int8"),
            src.window_bounds(window),
            -128,
        )
    with (
        gzip.open(raw / "gistemp.nc.gz") as stream,
        netcdf_file(stream, mmap=False) as f,
    ):
        v = f.variables["tempanomaly"]
        dates = [
            dt.date(1800, 1, 1) + dt.timedelta(days=int(t))
            for t in f.variables["time"][:]
        ]
        for year in [1961, 1991]:
            a = v[[i for i, t in enumerate(dates) if year <= t.year < year + 30]]
            assert len(a) == 360
            valid = (a != v._FillValue).all(axis=0)
            mean = np.where(valid, a.mean(axis=0) * v.scale_factor, -9999)
            raster(
                f"temperature-{year}-{year + 29}",
                mean[::-1].astype("float32"),
                (-180, -90, 180, 90),
                -9999,
            )


def lines():
    pairs = {
        "Singapore–Shanghai": ([103.85, 1.21], [122, 31.2]),
        "Jakarta–Singapore": ([106.86, -6.05], [103.85, 1.21]),
        "Singapore–Mumbai": ([103.85, 1.21], [72.83, 18.9]),
    }
    routes = {}
    for name, (a, b) in pairs.items():
        route = searoute.searoute(a, b, append_orig_dest=True)
        assert (
            route.geometry.coordinates[0] == a and route.geometry.coordinates[-1] == b
        )
        route.properties.update(
            model="SeaRoute Python " + version("searoute"), label="Modelled route"
        )
        routes[name] = route
    save("routes.json", routes)


def snapshots():
    shutil.copyfile(raw / "earth.jpg", public / "earth.jpg")
    save("usgs.json", read("quakes.json"))
    points = []
    for r in read("eonet.json")["events"]:
        for g in r["geometry"]:
            if g["type"] == "Point":
                points.append(
                    {
                        "id": r["id"],
                        "kind": r["categories"][0]["id"],
                        "place": r["title"],
                        "time": g["date"],
                        "url": r["link"],
                        "point": g["coordinates"],
                    }
                )
    save("eonet.json", points)
    save(
        "inputs.json",
        {
            p.name: {
                "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
                "retrieved": dt.datetime.fromtimestamp(
                    p.stat().st_mtime, dt.UTC
                ).isoformat(),
            }
            for p in raw.iterdir()
            if p.is_file() and not p.name.endswith(".part")
        },
    )


if __name__ == "__main__":
    snapshots()
    countries()
    lines()
    grids()
