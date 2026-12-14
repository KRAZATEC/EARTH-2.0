"""Draw the README map directly from the bundled country outlines and USGS points."""

import json
from functools import lru_cache

import shapely
from PIL import Image, ImageDraw, ImageFont

# Callout anchors for the December 2026 snapshot. Points stay at their actual
# coordinates, including the three nearly coincident events off Tobelo.
ANCHORS = {
    "us7000u60h": (868, 416),
    "us7000u5yi": (913, 359),
    "us7000u5wd": (1108, 267),
    "us7000u5vq": (773, 426),
    "us7000u5ua": (765, 229),
    "us7000u5u2": (738, 131),
    "us7000u5tm": (824, 262),
    "us7000u5sj": (326, 542),
    "us7000u5s0": (858, 208),
    "us7000u5m4": (837, 164),
    "us6000uhhj": (931, 513),
    "us6000uhb3": (450, 533),
    "us6000uh7f": (235, 454),
    "us6000uh77": (675, 171),
    "us6000uh70": (968, 444),
    "us6000uh1e": (701, 251),
    "us6000ugxw": (837, 511),
    "us6000ugww": (571, 530),
    "us6000ug9i": (871, 118),
}
SCALE = 2
OCEAN = "#0c2134"
TEAL = "#65e8ca"
ORANGE = "#ff9c53"
WHITE = "#f0f7ff"


def pixels(*values):
    return tuple(round(v * SCALE) for v in values)


def project(lon, lat):
    return pixels(48 + (lon - 95) * 24, 90 + (8 - lat) * 24)


@lru_cache
def font(size, bold):
    for name in (
        ("segoeuib.ttf", "DejaVuSans-Bold.ttf", "Arial Bold.ttf")
        if bold
        else ("segoeui.ttf", "DejaVuSans.ttf", "Arial.ttf")
    ):
        try:
            return ImageFont.truetype(name, size * SCALE)
        except OSError:
            continue
    raise OSError("Install Segoe UI, DejaVu Sans or Arial to regenerate the map.")


def render(points, outlines, target):
    image = Image.new("RGB", pixels(1200, 644), "#081421")
    draw = ImageDraw.Draw(image)

    def label(x, y, text, size=17, color=WHITE, anchor="mm", bold=False):
        draw.text(pixels(x, y), text, fill=color, font=font(size, bold), anchor=anchor)

    label(48, 38, "Indonesia and nearby waters", 29, anchor="lm", bold=True)
    label(1152, 38, "7–14 DEC 2026    /    USGS", 18, TEAL, "rm", True)
    draw.rectangle(pixels(48, 90, 1152, 570), fill=OCEAN)
    area = shapely.box(95, -12, 141, 8)
    for code, geometry in outlines.items():
        geom = shapely.from_geojson(json.dumps(geometry))
        if not geom.intersects(area):
            continue
        for part in shapely.get_parts(shapely.intersection(area, geom)):
            if part.geom_type != "Polygon":
                continue
            vertices = [project(*point) for point in part.exterior.coords]
            draw.polygon(
                vertices,
                fill="#245965" if code == "IDN" else "#203c50",
                outline="#51808c",
                width=2,
            )
            for hole in part.interiors:
                draw.polygon([project(*point) for point in hole.coords], fill=OCEAN)

    for lon in range(100, 141, 10):
        draw.line([project(lon, 8), project(lon, -12)], fill="#295060")
        label(48 + (lon - 95) * 24, 74, f"{lon}°E", 15, "#97b4ca")
    for lat in range(-10, 6, 5):
        draw.line(
            [project(95, lat), project(141, lat)],
            fill="#315d70" if not lat else "#295060",
        )
        suffix = "N" if lat > 0 else "S" if lat < 0 else ""
        label(42, 90 + (8 - lat) * 24, f"{abs(lat)}°{suffix}", 14, "#97b4ca", "rm")
    draw.rectangle(pixels(48, 90, 1152, 570), outline="#3b6479", width=2)
    for x, y, name in [
        (205, 295, "Sumatra"),
        (400, 448, "Java"),
        (514, 282, "Borneo"),
        (650, 351, "Sulawesi"),
        (1040, 377, "New Guinea"),
        (190, 509, "Indian Ocean"),
        (1027, 176, "Pacific Ocean"),
        (288, 216, "Malaysia"),
    ]:
        label(x, y, name, 19, "#8eb0c8" if "Ocean" in name else "#d1e8ee", bold=True)
    for number, event in enumerate(points, 1):
        props = event["properties"]
        x, y = ANCHORS[props["USGS"]]
        color = ORANGE if props["Magnitude"] >= 5 else TEAL
        point = project(*event["geometry"]["coordinates"])
        draw.line([point, pixels(x, y)], fill=color, width=3)
        draw.circle(point, 3 * SCALE, fill=color)
        draw.circle(pixels(x, y), 16 * SCALE, fill="#091b2b", outline=color, width=4)
        label(x, y - 1, str(number), 17, color, bold=True)
    for x, color, text in [(55, TEAL, "M4.5–4.9"), (222, ORANGE, "M5.0 and above")]:
        draw.circle(pixels(x, 606), 7 * SCALE, fill=color)
        label(x + 18, 605, text, 18, WHITE, "lm", True)
    label(
        1152, 605, f"{len(points)} earthquakes   /   Newest first", 18, "#bcd3e5", "rm"
    )
    image.save(target, optimize=True)
