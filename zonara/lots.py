"""Finds the tax lot under an address, and prepares its real outline for drawing.

A tax lot is not a surveyed boundary and not the area where someone may build. Nothing here checks a
zoning rule.
"""

import math
import re
from concurrent.futures import ThreadPoolExecutor

from pydantic import BaseModel
from shapely import Polygon, box, union_all
from shapely.geometry.base import BaseGeometry

from .city_map import (
    ADDRESSES,
    CITY_AREA,
    CITY_SITES,
    COUNTY_LOTS,
    FEET,
    LOTS,
    CityMapError,
    ask,
)

AROUND = 60  # feet of the surroundings in the drawing, or more for a large lot
SNAP = 0.01  # feet. Pieces of one lot are joined when their edges are this close
SAME_SHAPE = 0.98  # how much of two outlines must overlap to call them the same
MOVED = 2  # feet. The county and the city draw the edges of an unchanged lot closer than this
LOT_NUMBER = re.compile(r"\d{10}")  # roads and water have other codes, or none

Ring = list[tuple[float, float]]


class NoLot(Exception):
    """The city's data has no usable lot here. Nothing is drawn. The message is for the user."""


class Choice(BaseModel):
    pin: str
    listed_as: str | None


class Lot(BaseModel):
    pin: str
    address: str  # the one that the user picked
    listed_as: str | None  # King County's address for the lot, which can be another one
    # Each part is an outline followed by its holes, in feet from the lower left of the drawing.
    parts: list[list[Ring]]
    neighbors: list[list[Ring]]
    size: tuple[float, float]  # of the drawing, in feet
    place: tuple[float, float]  # of the address, in the drawing
    area_sqft: int  # measured from the outline
    recorded_sqft: int | None  # in King County's records
    # Does the city's building department use the same outline? None if that is not known.
    same_as_city_site: bool | None
    # Does King County's newer map still draw this lot like this? None if that is not known.
    same_as_county: bool | None
    latitude: float
    longitude: float


class LotAnswer(BaseModel):
    lot: Lot | None = None
    choices: list[Choice] = []  # the address is on more than one lot, so the user picks


def find_lot(address_id: int, pin: str | None = None) -> LotAnswer:
    found = ask(ADDRESSES, where=f"MAF_ID={address_id:d}", outFields="MAF_ADDRESS")
    if len(found) != 1 or not found[0].get("geometry"):
        raise NoLot("The city's list has no place on the map for this address.")
    x, y = found[0]["geometry"]["x"], found[0]["geometry"]["y"]
    here = {
        "geometry": f"{x},{y}",
        "geometryType": "esriGeometryPoint",
        "inSR": FEET,
        "spatialRel": "esriSpatialRelIntersects",
        "returnGeometry": "false",
    }
    under = [row["attributes"] for row in ask(LOTS, outFields="PIN,ADDRESS", **here)]
    lots = {
        row["PIN"]: Choice(pin=row["PIN"], listed_as=_tidy(row["ADDRESS"]))
        for row in under
        if LOT_NUMBER.fullmatch(row["PIN"] or "")
    }
    if not lots:
        raise NoLot(_why_no_lot(here))
    if pin is None and len(lots) > 1:
        return LotAnswer(choices=sorted(lots.values(), key=lambda lot: lot.pin))
    chosen = lots.get(pin) if pin else next(iter(lots.values()))
    if chosen is None:
        raise NoLot("This lot is not at the address that you picked.")

    # One lot can come in pieces, because the city cuts its map where zones and other layers meet.
    pieces = ask(LOTS, where=f"PIN='{chosen.pin}'", outFields="LOT_SQFT")
    shape = union_all([outline(piece) for piece in pieces], grid_size=SNAP)
    if shape.is_empty or not shape.area:
        raise NoLot("The city's map has no outline for this lot.")

    left, bottom, right, top = shape.bounds
    margin = max(AROUND, 0.15 * max(right - left, top - bottom))
    view = box(left - margin, bottom - margin, right + margin, top + margin)
    with ThreadPoolExecutor(3) as pool:
        neighbors = pool.submit(_neighbors, chosen.pin, view)
        same = pool.submit(_same_as_city_site, shape, here)
        current = pool.submit(_same_as_county, chosen.pin, shape)
    recorded = {piece["attributes"]["LOT_SQFT"] for piece in pieces}
    origin = view.bounds[:2]
    latitude, longitude = to_degrees(x, y)
    return LotAnswer(
        lot=Lot(
            pin=chosen.pin,
            address=found[0]["attributes"]["MAF_ADDRESS"],
            listed_as=chosen.listed_as,
            parts=_rings(shape, origin),
            neighbors=neighbors.result(),
            size=(round(right - left + 2 * margin, 1), round(top - bottom + 2 * margin, 1)),
            place=(round(x - origin[0], 1), round(y - origin[1], 1)),
            area_sqft=round(shape.area),
            recorded_sqft=recorded.pop() or None if len(recorded) == 1 else None,
            same_as_city_site=same.result(),
            same_as_county=current.result(),
            latitude=round(latitude, 6),
            longitude=round(longitude, 6),
        )
    )


def _why_no_lot(here: dict) -> str:
    """The city's address list also has places outside Seattle whose mail says Seattle."""
    try:
        inside = bool(ask(CITY_AREA, outFields="FEATURE", **here))
    except CityMapError:
        return (
            "The city's map has no lot at this address. "
            "It may be on a road, on water or outside Seattle."
        )
    if not inside:
        return (
            "This address is outside Seattle's city limits, even if its mail says Seattle. "
            "Zonara only covers the City of Seattle."
        )
    return (
        "The city's map has no lot at this address. "
        "It may be on a road or on water, or the lot may be too new for the city's map."
    )


def outline(feature: dict) -> BaseGeometry:
    """The service lists all rings together. Outlines run clockwise, and holes the other way.

    A damaged outline is refused. Repairing it would invent a boundary.
    """
    try:
        rings = [
            [(float(p[0]), float(p[1])) for p in ring] for ring in feature["geometry"]["rings"]
        ]
        shapes = [Polygon(ring) for ring in rings]
    except (KeyError, TypeError, ValueError, IndexError):
        raise NoLot("The city's map has no usable outline for this lot.") from None
    outer = [s for s in shapes if not s.exterior.is_ccw]
    holes = [s for s in shapes if s.exterior.is_ccw]
    if not outer or not all(s.is_valid and s.area for s in shapes):
        raise NoLot("The city's outline for this lot is damaged, so it is not shown.")
    if not all(any(o.covers(hole) for o in outer) for hole in holes):
        raise NoLot("The city's outline for this lot is damaged, so it is not shown.")
    return union_all(outer).difference(union_all(holes)) if holes else union_all(outer)


def _neighbors(pin: str, view: Polygon) -> list[list[Ring]]:
    """Only for orientation. The drawing still works without them."""
    left, bottom, right, top = view.bounds
    try:
        around = ask(
            LOTS,
            where=f"PIN<>'{pin}' AND PIN<>''",
            geometry=f"{left},{bottom},{right},{top}",
            geometryType="esriGeometryEnvelope",
            inSR=FEET,
            spatialRel="esriSpatialRelIntersects",
            outFields="PIN",
        )
    except CityMapError:
        return []
    found = []
    for feature in around:
        if LOT_NUMBER.fullmatch(feature["attributes"]["PIN"] or ""):
            try:
                found += _rings(outline(feature).intersection(view), (left, bottom))
            except NoLot:
                continue
    return found


def _same_as_city_site(shape: BaseGeometry, here: dict) -> bool | None:
    try:
        sites = ask(CITY_SITES, outFields="PRCLID", **{**here, "returnGeometry": "true"})
        if len(sites) != 1:
            return None
        site = outline(sites[0])
    except (CityMapError, NoLot):
        return None
    return shape.intersection(site).area / shape.union(site).area >= SAME_SHAPE


def _same_as_county(pin: str, shape: BaseGeometry) -> bool | None:
    """The city copies its lots from the county every three months, so a split shows up late.

    Feet are compared, and not the share that overlaps. A small piece cut from a large lot hardly
    changes that share, and half a foot on a narrow townhouse lot changes it a lot.
    """
    try:
        found = ask(COUNTY_LOTS, where=f"PIN='{pin}'", outFields="PIN")
        if not found:
            return False  # the county no longer has a lot with this number
        current = union_all([outline(piece) for piece in found], grid_size=SNAP)
    except (CityMapError, NoLot):
        return None
    if current.is_empty:
        return None
    return shape.boundary.hausdorff_distance(current.boundary) <= MOVED


def _rings(shape: BaseGeometry, origin: tuple[float, ...]) -> list[list[Ring]]:
    def move(ring) -> Ring:
        return [(round(x - origin[0], 1), round(y - origin[1], 1)) for x, y in ring.coords]

    return [
        [move(part.exterior), *(move(hole) for hole in part.interiors)]
        for part in getattr(shape, "geoms", [shape])
        if isinstance(part, Polygon) and part.area
    ]


def _tidy(address: str | None) -> str | None:
    return " ".join((address or "").split()) or None


# From the city's grid to latitude and longitude: the Lambert conformal conic projection with
# two standard parallels and the numbers of EPSG:2926 (https://epsg.io/2926). The drawing itself
# stays in the grid, where feet are feet. tests/test_lots.py compares this with the city's answer.

_FOOT = 1200 / 3937  # a US survey foot in meters
_RADIUS, _FLATTENING = 6378137.0, 1 / 298.257222101  # GRS 1980
_ECC = math.sqrt(_FLATTENING * (2 - _FLATTENING))
_EAST = 500000.0  # false easting in meters
_LON0 = math.radians(-120 - 50 / 60)
_LAT0, _LAT1, _LAT2 = (math.radians(d) for d in (47, 47.5, 48 + 44 / 60))


def _t(latitude: float) -> float:
    e = _ECC * math.sin(latitude)
    return math.tan(math.pi / 4 - latitude / 2) / ((1 - e) / (1 + e)) ** (_ECC / 2)


def _m(latitude: float) -> float:
    return math.cos(latitude) / math.sqrt(1 - (_ECC * math.sin(latitude)) ** 2)


_N = math.log(_m(_LAT1) / _m(_LAT2)) / math.log(_t(_LAT1) / _t(_LAT2))
_F = _m(_LAT1) / (_N * _t(_LAT1) ** _N)
_R0 = _RADIUS * _F * _t(_LAT0) ** _N


def to_degrees(x: float, y: float) -> tuple[float, float]:
    """Latitude and longitude of a place in the city's grid."""
    east, north = x * _FOOT - _EAST, _R0 - y * _FOOT
    t = (math.hypot(east, north) / (_RADIUS * _F)) ** (1 / _N)
    latitude = math.pi / 2 - 2 * math.atan(t)
    for _ in range(6):
        e = _ECC * math.sin(latitude)
        latitude = math.pi / 2 - 2 * math.atan(t * ((1 - e) / (1 + e)) ** (_ECC / 2))
    return math.degrees(latitude), math.degrees(math.atan2(east, north) / _N + _LON0)
