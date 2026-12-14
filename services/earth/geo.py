from functools import lru_cache
from io import BytesIO

import numpy as np
import rasterio
from PIL import Image
from rasterio.transform import from_bounds
from rasterio.warp import Resampling, reproject

from .db import DATA

STYLES = {
    "population": ([0, 1, 2, 3, 4], ["292361", "713dc9", "d14fac", "ff8754", "fff07a"]),
    "temperature": ([-2, -1, 0, 1, 2], ["3369de", "5cc5ef", "e8ede7", "ff9770", "d93449"]),
    "water": ([-100, -50, 0, 50, 100], ["ff7738", "ffbd75", "dddfe8", "4cd9fc", "1261f8"]),
}


def sample(asset, x, y):
    with rasterio.open(DATA / f"{asset}.tif") as src:
        i, j = src.index(x, y)
        if 0 <= i < src.height and 0 <= j < src.width:
            point = next(src.sample([(x, y)], masked=True))[0]
            if not np.ma.is_masked(point):
                return round(float(point), 4)
    return None


def bounds(z, x, y):
    step = 180 / (2**z)
    return (-180 + step * x, 90 - step * (y + 1), -180 + step * (x + 1), 90 - step * y)


def weighted_parts(data, latitudes):
    valid = ~np.ma.getmaskarray(data)
    area = valid * np.cos(np.deg2rad(latitudes[:, None]))
    return np.stack([data.filled(0) * area, area]).astype("float32")


def grid(asset, box):
    dest = from_bounds(*box, 256, 256)
    with rasterio.open(DATA / f"{asset}.tif") as src:
        if rasterio.coords.disjoint_bounds(box, src.bounds):
            return np.full((256, 256), np.nan)
        clip = rasterio.windows.from_bounds(*box, src.transform)
        x0 = max(0, int(clip.col_off) - 1)
        y0 = max(0, int(clip.row_off) - 1)
        window = rasterio.windows.Window(
            x0,
            y0,
            min(src.width, int(clip.col_off + clip.width) + 2) - x0,
            min(src.height, int(clip.row_off + clip.height) + 2) - y0,
        )
        data = src.read(1, window=window, masked=True)
        transform = src.window_transform(window)
        args = {"src_transform": transform, "src_crs": src.crs, "dst_transform": dest, "dst_crs": src.crs}
        if asset.startswith("population"):
            lat = transform.f + (np.arange(data.shape[0]) + 0.5) * transform.e
            sums = np.zeros((2, 256, 256), "float32")
            reproject(weighted_parts(data, lat), sums, resampling=Resampling.average, **args)
            return np.divide(sums[0], sums[1], where=sums[1] > 0, out=np.full((256, 256), np.nan))
        out = np.full((256, 256), np.nan, "float32")
        reproject(
            data.data,
            out,
            src_nodata=src.nodata,
            dst_nodata=np.nan,
            resampling=Resampling.nearest if asset.startswith("temperature") else Resampling.average,
            **args,
        )
        return out


@lru_cache(maxsize=384)
def tile(asset, z, x, y):
    a = grid(asset, bounds(z, x, y))
    name = asset.split("-")[0]
    stops, colors = STYLES[name]
    rgb = np.array([list(bytes.fromhex(s)) for s in colors])
    values = np.log10(np.maximum(a, 1)) if name == "population" else a
    pixels = np.zeros((256, 256, 4), "uint8")
    valid = np.isfinite(a)
    for i in range(3):
        pixels[:, :, i][valid] = np.interp(values[valid], stops, rgb[:, i])
    pixels[:, :, 3][valid] = 255
    if name == "population":
        pixels[a == 0] = [116, 132, 159, 255]
    buf = BytesIO()
    Image.fromarray(pixels).save(buf, "PNG")
    return buf.getvalue()
