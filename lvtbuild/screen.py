"""Pick candidate parcels for the cost channel and record why the rest are out.

A candidate is a parcel where at least one by-right multifamily project fits
and the lot is underbuilt. Every other parcel gets the first reason it failed,
in this order. Candidates carry all their fitting options (`fits`); the run
prices each and keeps the most profitable.
"""

import pandas as pd

from .assumptions import DEFAULT, Assumptions
from .parcels import NOT_HOUSING
from .prototypes import fit_options

REASONS = (
    "no_zone",                  # no zone code found
    "zone_not_in_rules",        # zone code has no rules row
    "no_by_right_multifamily",  # zone doesn't allow multifamily by right
    "exempt",
    "subsidized",               # flagged is_subsidized (tax credit, public housing)
    "not_housing",              # hotels, nursing homes and similar (property_category)
    "condo",
    "recent_construction",
    "no_lot_area",
    "no_land_value",            # land assessed at 0 (shared or master parcels): can't price
    "no_fit",                   # lot too small or limits leave no room for a prototype
    "not_underbuilt",
)


def screen(parcels: pd.DataFrame, rules: pd.DataFrame, year: int,
           a: Assumptions = DEFAULT, max_project_units=None) -> pd.DataFrame:
    """Adds `exclude_reason` (NA for candidates), `candidate`, `fits` (list of
    `prototypes.Fit`), `capacity_units` (most units any option holds) and the
    zone's `parking_per_unit` (blank in the rules = no minimum = 0)."""
    rules_by_zone = {str(r["zone_code"]).strip(): r for _, r in rules.iterrows()}
    out = parcels.copy()
    reasons, fits, capacity, parking = [], [], [], []

    for _, p in out.iterrows():
        reason, options, ppu = _check(p, rules_by_zone, year, a, max_project_units)
        reasons.append(reason)
        fits.append(options if reason is pd.NA else [])
        capacity.append(max((f.units for f in options), default=pd.NA) if options else pd.NA)
        parking.append(ppu)

    out["exclude_reason"] = pd.array(reasons, dtype="string")
    out["candidate"] = out["exclude_reason"].isna()
    out["fits"] = pd.Series(fits, index=out.index, dtype="object")
    out["capacity_units"] = pd.to_numeric(pd.Series(capacity, index=out.index),
                                          errors="coerce").astype("Int64")
    out["parking_per_unit"] = pd.to_numeric(pd.Series(parking, index=out.index), errors="coerce")
    return out


def _parking(rules) -> float:
    v = pd.to_numeric(rules.get("parking_per_unit"), errors="coerce")
    return 0.0 if pd.isna(v) else float(v)


def _check(p, rules_by_zone, year, a, max_project_units=None):
    zone = p["zone_code"]
    if pd.isna(zone):
        return "no_zone", [], pd.NA
    rules = rules_by_zone.get(str(zone).strip())
    if rules is None:
        return "zone_not_in_rules", [], pd.NA
    if str(rules["multifamily_allowed"]).strip().lower() != "by-right":
        return "no_by_right_multifamily", [], pd.NA
    if _is_true(p.get("is_exempt")):
        return "exempt", [], pd.NA
    if _is_true(p.get("is_subsidized")):
        return "subsidized", [], pd.NA
    cat = p.get("property_category")
    if isinstance(cat, str) and any(w in cat.lower() for w in NOT_HOUSING):
        return "not_housing", [], pd.NA
    if _is_true(p.get("is_condo")):
        return "condo", [], pd.NA
    yb = p.get("year_built")
    if pd.notna(yb) and p["improvement_value"] > 0 and yb > year - a.recent_construction_years:
        return "recent_construction", [], pd.NA
    lot = p.get("lot_area_sqft")
    if pd.isna(lot) or lot <= 0:
        return "no_lot_area", [], pd.NA
    if not p["land_value"] > 0:
        return "no_land_value", [], pd.NA
    ppu = _parking(rules)
    options = fit_options(rules, float(lot), parking_per_unit=ppu,
                          surface_sqft_per_space=a.surface_parking_sqft_per_space,
                          efficiency=a.efficiency, unit_size_sqft=a.unit_size_sqft,
                          lot_width_ft=_dim(p.get("lot_width_ft")),
                          lot_depth_ft=_dim(p.get("lot_depth_ft")),
                          max_units=max_project_units, a=a)
    if not options:
        return "no_fit", [], ppu
    capacity = max(f.units for f in options)
    if not _underbuilt(p, capacity, a):
        return "not_underbuilt", options, ppu
    return pd.NA, options, ppu


def _dim(v):
    """A lot dimension in feet, or None (the fit then treats the lot as square)."""
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return f if f > 0 and f == f else None


def _is_true(v) -> bool:
    return v is not None and v is not pd.NA and pd.notna(v) and bool(v)


def _underbuilt(p, capacity_units, a) -> bool:
    existing = p.get("existing_units")
    if pd.notna(existing):
        return existing < a.underbuilt_share * capacity_units
    return p["improvement_value"] < a.max_improvement_to_land * p["land_value"]


def summarize(screened: pd.DataFrame) -> dict:
    counts = screened["exclude_reason"].fillna("candidate").value_counts()
    return {k: int(counts.get(k, 0)) for k in ("candidate",) + REASONS}
