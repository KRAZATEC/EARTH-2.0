"""Download source inputs for the local snapshot. Raw provider files stay private."""

import shutil
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

raw = Path("raw")
raw.mkdir(exist_ok=True)
urls = {
    "earth.jpg": "https://assets.science.nasa.gov/content/dam/science/esd/eo/images/bmng/bmng-topography-bathymetry/august/world.topo.bathy.200408.3x5400x2700.jpg",
    "ne.zip": "https://naturalearth.s3.amazonaws.com/50m_cultural/ne_50m_admin_0_countries.zip",
    "quakes.json": "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/4.5_week.geojson",
    "eonet.json": "https://eonet.gsfc.nasa.gov/api/v3/events?category=wildfires,severeStorms&days=30&status=all&limit=300",
    "indonesia.tif": "https://data.worldpop.org/GIS/Population_Density/Global_2000_2020_1km_UNadj/2020/IDN/idn_pd_2020_1km_UNadj.tif",
    "gistemp.nc.gz": "https://data.giss.nasa.gov/pub/gistemp/gistemp1200_GHCNv4_ERSSTv5.nc.gz",
    **{
        k
        + ".json": f"https://api.worldbank.org/v2/country/all/indicator/{k}?format=json&date=2019:2025&per_page=5000"
        for k in ["SP.POP.TOTL"]
    },
}


def download(key):
    path = raw / key
    if path.exists():
        return
    try:
        with (
            urllib.request.urlopen(urls[key], timeout=100) as f,
            path.with_suffix(path.suffix + ".part").open("wb") as out,
        ):
            shutil.copyfileobj(f, out)
        Path(out.name).replace(path)
        print(key, path.stat().st_size, flush=True)
    except Exception as e:
        raise RuntimeError(f"Cannot fetch {key}") from e


if __name__ == "__main__":
    with ThreadPoolExecutor(8) as pool:
        list(pool.map(download, sys.argv[1:] or urls))
