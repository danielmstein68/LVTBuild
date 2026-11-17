"""Building prototypes and fitting them to a parcel's zoning envelope.

A prototype is tested on a parcel only if the zone allows multifamily and the
height, FAR, lot coverage and setback limits leave room for it. Building size
comes from those limits; most cities in the zoning trial have no density cap.

Simplifications (v1):
- Lots without width/depth are treated as squares when applying setbacks.
- Parking is not yet deducted from the footprint.
- Story heights are typical values, not code-specific.
"""

import math
from dataclasses import dataclass
from typing import Mapping, Optional


@dataclass(frozen=True)
class Prototype:
    name: str
    stories: int
    construction: str
    height_ft: float
    """Typical total height, used against the zone's height limit."""


PROTOTYPES: tuple[Prototype, ...] = (
    Prototype("walk-up", 3, "wood frame", 35.0),
    Prototype("mid-rise", 5, "wood frame", 60.0),
    Prototype("podium", 7, "wood over concrete podium", 80.0),
    Prototype("high-rise", 12, "concrete", 135.0),
)


@dataclass(frozen=True)
class Fit:
    prototype: Prototype
    footprint_sqft: float
    gross_sqft: float
    units: int


def _num(rules: Mapping, key: str) -> Optional[float]:
    """A rule value as a float, or None when the code sets no such limit."""
    v = rules.get(key)
    if v is None:
        return None
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return None if math.isnan(f) else f


def allows_multifamily(rules: Mapping) -> bool:
    return str(rules.get("multifamily_allowed", "")).strip().lower() == "by-right"


def density_cap_units(rules: Mapping, lot_area_sqft: float) -> Optional[int]:
    caps = []
    du_acre = _num(rules, "max_density_du_per_acre")
    if du_acre:
        caps.append(math.floor(du_acre * lot_area_sqft / 43_560))
    per_unit = _num(rules, "min_lot_area_per_unit_sqft")
    if per_unit:
        caps.append(math.floor(lot_area_sqft / per_unit))
    return min(caps) if caps else None


def fit_prototype(
    proto: Prototype,
    rules: Mapping,
    lot_area_sqft: float,
    lot_width_ft: Optional[float] = None,
    lot_depth_ft: Optional[float] = None,
    efficiency: float = 0.82,
    unit_size_sqft: float = 800.0,
) -> Optional[Fit]:
    """Fit one prototype to one parcel, or None if zoning rules it out."""
    if not allows_multifamily(rules) or lot_area_sqft <= 0:
        return None

    min_lot = _num(rules, "min_lot_size_sqft")
    if min_lot and lot_area_sqft < min_lot:
        return None

    max_h = _num(rules, "max_height_ft")
    if max_h is not None and proto.height_ft > max_h:
        return None
    max_st = _num(rules, "max_stories")
    if max_st is not None and proto.stories > max_st:
        return None

    # Footprint: the tighter of lot coverage and the area inside setbacks.
    footprint = lot_area_sqft
    cov = _num(rules, "max_lot_coverage_pct")
    if cov is not None:
        footprint = min(footprint, lot_area_sqft * cov / 100.0)
    w = lot_width_ft or math.sqrt(lot_area_sqft)
    d = lot_depth_ft or lot_area_sqft / w
    front = _num(rules, "front_setback_ft") or 0.0
    side = _num(rules, "side_setback_ft") or 0.0
    rear = _num(rules, "rear_setback_ft") or 0.0
    inside = max(0.0, w - 2 * side) * max(0.0, d - front - rear)
    footprint = min(footprint, inside)

    gross = footprint * proto.stories
    far = _num(rules, "max_far")
    if far is not None:
        gross = min(gross, far * lot_area_sqft)

    units = math.floor(gross * efficiency / unit_size_sqft)
    cap = density_cap_units(rules, lot_area_sqft)
    if cap is not None:
        units = min(units, cap)
    if units < 1:
        return None
    return Fit(proto, footprint, gross, units)


def tallest_fit(rules: Mapping, lot_area_sqft: float, **kw) -> Optional[Fit]:
    """Cost channel first pass: the tallest prototype the zone allows."""
    for proto in sorted(PROTOTYPES, key=lambda p: p.stories, reverse=True):
        fit = fit_prototype(proto, rules, lot_area_sqft, **kw)
        if fit is not None:
            return fit
    return None
