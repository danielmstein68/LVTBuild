"""Building prototypes and fitting them to a parcel's zoning envelope.

A prototype is tested on a parcel only if the zone allows multifamily and the
height, FAR, lot coverage, setback, density and units-per-lot limits leave room
for it. `fit_options` returns every prototype that fits, each with every way to
meet the zone's parking minimum, so the run can pick the most profitable project
rather than the biggest one (a developer builds the best return, not the
zoning maximum).

Parking: buildings of `max_surface_stories` or fewer may park on the surface if
the lot has room beside the building; otherwise, or for taller buildings,
required spaces are structured.

Exit stairs: a building of up to 3 stories with at most 4 units per story may
have one stair (Minnesota building code); it gets the second stair's floor area
back as rentable space, so it is more efficient than the usual two-stair
building (`Assumptions.second_stair_sqft`).

Simplifications:
- Lots without width/depth are treated as squares when applying setbacks.
- The single-stair rule's travel-distance limit (125 ft) is not checked; small
  buildings that meet the unit limit usually meet it.
- Story heights are typical values, not code-specific.
- Surface parking ignores setbacks and landscaping rules.
"""

import math
from dataclasses import dataclass
from typing import Mapping, Optional

from .assumptions import DEFAULT


@dataclass(frozen=True)
class Prototype:
    name: str
    stories: int
    construction: str
    height_ft: float
    """Typical total height, used against the zone's height limit."""


PROTOTYPES: tuple[Prototype, ...] = (
    Prototype("low-rise", 2, "wood walk-up", 25.0),
    Prototype("walk-up", 3, "wood walk-up", 32.0),
    Prototype("mid-rise", 5, "wood frame", 55.0),
    Prototype("podium", 7, "wood over concrete podium", 80.0),
    Prototype("high-rise", 12, "concrete", 135.0),
)

MAX_SURFACE_STORIES = 3


@dataclass(frozen=True)
class Fit:
    prototype: Prototype
    footprint_sqft: float
    gross_sqft: float
    units: int
    parking_spaces: int = 0
    parking_type: str = "none"  # none / surface / structured
    stairs: int = 2
    efficiency: float = DEFAULT.efficiency
    """Rentable / gross floor area of this building (higher with a single stair)."""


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
    """Fewest units allowed by density (units per acre, lot area per unit) and units
    per lot. With `density_applies_above_sqft`, the two density limits apply only
    on lots larger than that (some codes exempt small sites from density)."""
    caps = []
    above = _num(rules, "density_applies_above_sqft")
    density_applies = above is None or lot_area_sqft > above
    du_acre = _num(rules, "max_density_du_per_acre")
    if du_acre and density_applies:
        caps.append(math.floor(du_acre * lot_area_sqft / 43_560))
    per_unit = _num(rules, "min_lot_area_per_unit_sqft")
    if per_unit and density_applies:
        caps.append(math.floor(lot_area_sqft / per_unit))
    per_lot = _num(rules, "max_units_per_lot")
    if per_lot:
        caps.append(math.floor(per_lot))
    return min(caps) if caps else None


def fit_prototype(
    proto: Prototype,
    rules: Mapping,
    lot_area_sqft: float,
    lot_width_ft: Optional[float] = None,
    lot_depth_ft: Optional[float] = None,
    efficiency: float = 0.82,
    unit_size_sqft: float = 800.0,
    max_units: Optional[int] = None,
    a=DEFAULT,
) -> Optional[Fit]:
    """Fit one prototype to one parcel within zoning, before parking, or None.

    `max_units`: no project larger than this (the city's largest recent project),
    since what the market absorbs, not only zoning, limits project size.

    Stairs: `efficiency` is the two-stair building's. If the prototype has at most
    `a.single_stair_max_stories` stories and the two-stair layout holds at most
    `a.single_stair_max_units_per_story` units per story, the building takes one
    stair instead: efficiency rises to efficiency + `a.second_stair_sqft` / floor
    plate (at most `a.single_stair_max_efficiency`), and units are counted at that
    efficiency but kept within the per-story limit.
    """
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
    footprint = gross / proto.stories

    cap = density_cap_units(rules, lot_area_sqft)
    if max_units is not None:
        cap = max_units if cap is None else min(cap, max_units)
    units = math.floor(gross * efficiency / unit_size_sqft)
    if cap is not None:
        units = min(units, cap)
    stairs, eff = 2, efficiency
    per_story_limit = a.single_stair_max_units_per_story * proto.stories
    if proto.stories <= a.single_stair_max_stories and units <= per_story_limit and footprint > 0:
        stairs = 1
        eff = min(efficiency + a.second_stair_sqft / footprint,
                  max(efficiency, a.single_stair_max_efficiency))
        units = min(math.floor(gross * eff / unit_size_sqft), per_story_limit)
        if cap is not None:
            units = min(units, cap)
    if units < 1:
        return None
    if units < math.floor(gross * eff / unit_size_sqft):
        # A limit binds: build only what it allows; a smaller building, not a
        # half-empty one.
        gross = units * unit_size_sqft / eff
        footprint = gross / proto.stories
    return Fit(proto, footprint, gross, units, stairs=stairs, efficiency=eff)


def with_parking(
    fit: Fit,
    lot_area_sqft: float,
    parking_per_unit: float,
    surface_sqft_per_space: float,
    efficiency: float = 0.82,
    unit_size_sqft: float = 800.0,
) -> list[Fit]:
    """Ways to meet the parking minimum: surface (low-rise, if it fits) and structured.

    Surface parking shares the lot with the building, so it may mean fewer units:
    units x (unit size / efficiency / stories + spaces per unit x sq ft per space)
    must fit within the lot.
    """
    if not parking_per_unit or parking_per_unit <= 0:
        return [fit]
    s = fit.prototype.stories
    eff = fit.efficiency  # the building's own (single-stair buildings are more efficient)
    structured = Fit(fit.prototype, fit.footprint_sqft, fit.gross_sqft, fit.units,
                     math.ceil(fit.units * parking_per_unit), "structured",
                     stairs=fit.stairs, efficiency=eff)
    options = [structured]
    if s <= MAX_SURFACE_STORIES:
        per_unit_land = unit_size_sqft / eff / s + parking_per_unit * surface_sqft_per_space
        units = min(fit.units, math.floor(lot_area_sqft / per_unit_land))
        if units >= 1:
            gross = units * unit_size_sqft / eff
            options.append(Fit(fit.prototype, gross / s, gross, units,
                               math.ceil(units * parking_per_unit), "surface",
                               stairs=fit.stairs, efficiency=eff))
    return options


def fit_options(
    rules: Mapping,
    lot_area_sqft: float,
    parking_per_unit: float = 0.0,
    surface_sqft_per_space: float = 350.0,
    efficiency: float = 0.82,
    unit_size_sqft: float = 800.0,
    lot_width_ft: Optional[float] = None,
    lot_depth_ft: Optional[float] = None,
    max_units: Optional[int] = None,
    a=DEFAULT,
) -> list[Fit]:
    """Every prototype that fits, with each way to park it."""
    out = []
    for proto in PROTOTYPES:
        fit = fit_prototype(proto, rules, lot_area_sqft, lot_width_ft, lot_depth_ft,
                            efficiency, unit_size_sqft, max_units, a)
        if fit is not None:
            out.extend(with_parking(fit, lot_area_sqft, parking_per_unit,
                                    surface_sqft_per_space, efficiency, unit_size_sqft))
    return out


def tallest_fit(rules: Mapping, lot_area_sqft: float, **kw) -> Optional[Fit]:
    """The tallest prototype the zone allows (before parking). Used for capacity."""
    for proto in sorted(PROTOTYPES, key=lambda p: p.stories, reverse=True):
        fit = fit_prototype(proto, rules, lot_area_sqft, **kw)
        if fit is not None:
            return fit
    return None
