"""A city's recent apartment building, measured from its own parcels.

One definition used everywhere: the backtest, the assessed-to-cost ratio, the
project-size limit and the units-per-year headline.

A recent project is a building of `min_units`+ units finished in the last
`window_years`, merged across parcels by `project_id`. It is market-rate unless
it is exempt (often public housing), flagged `is_subsidized`, or not housing at
all (`property_category` matching `parcels.NOT_HOUSING`: hotels, nursing homes).
"""

from dataclasses import dataclass
from typing import Optional

import pandas as pd

from .parcels import NOT_HOUSING

WINDOW_YEARS = 10
MIN_UNITS = 5


def _flag(df: pd.DataFrame, col: str) -> pd.Series:
    if col not in df:
        return pd.Series(False, index=df.index)
    return df[col].astype("boolean").fillna(False).astype(bool)


def _project_units(s: pd.Series):
    """A project's units from its parcels' counts. If every parcel repeats the same
    count, the assessor put the building total on each parcel: count it once.
    Otherwise each parcel holds its own units: add them up. (Equal counts that
    really are separate can't be told apart from repeated totals.)"""
    v = pd.to_numeric(s, errors="coerce").dropna()
    if not len(v):
        return pd.NA
    return v.iloc[0] if v.nunique() == 1 else v.sum()


def merge_projects(parcels: pd.DataFrame) -> pd.DataFrame:
    """One row per project: values and lot areas summed; units counted once when
    every parcel repeats the building total, summed otherwise."""
    pid = parcels["project_id"].astype("string").fillna(parcels["parcel_id"].astype("string"))
    g = parcels.assign(_pid=pid).groupby("_pid", sort=False)
    merged = g.first()
    for col in ("land_value", "improvement_value", "lot_area_sqft"):
        if col in parcels:
            merged[col] = g[col].sum(min_count=1)
    merged["existing_units"] = g["existing_units"].agg(_project_units)
    merged["zone_code"] = g["zone_code"].agg(
        lambda s: s.mode().iloc[0] if s.notna().any() else pd.NA)
    for col in ("is_exempt", "is_subsidized", "is_condo"):
        if col in parcels:
            merged[col] = g[col].agg(lambda s: bool(s.astype("boolean").fillna(False).any()))
    merged = merged.reset_index(drop=True).drop(columns="geometry", errors="ignore")
    return pd.DataFrame(merged)


def built_in_window(parcels: pd.DataFrame, year: int,
                    window_years: int = WINDOW_YEARS) -> pd.DataFrame:
    """Parcels finished in [year - window, year), merged into projects when
    `project_id` is present. No unit filter yet."""
    if "year_built" not in parcels:
        return parcels.iloc[0:0]
    yb = pd.to_numeric(parcels["year_built"], errors="coerce")
    recent = parcels[((yb >= year - window_years) & (yb < year)).fillna(False)].copy()
    if "project_id" in recent and recent["project_id"].notna().any():
        recent = merge_projects(recent)
    return recent


def recent_projects(parcels: pd.DataFrame, year: int, window_years: int = WINDOW_YEARS,
                    min_units: int = MIN_UNITS) -> pd.DataFrame:
    """Recent projects of `min_units`+ units (all, market-rate or not)."""
    recent = built_in_window(parcels, year, window_years)
    units = pd.to_numeric(recent.get("existing_units"), errors="coerce")
    return recent[(units >= min_units).fillna(False)]


def exclusions(projects: pd.DataFrame) -> dict[str, pd.Series]:
    """Masks for projects that aren't market-rate housing."""
    cat = projects.get("property_category", pd.Series(pd.NA, index=projects.index))
    cat = cat.astype("string").str.lower()
    return {
        "not_housing": cat.str.contains("|".join(NOT_HOUSING), na=False).astype(bool),
        "exempt": _flag(projects, "is_exempt"),
        "subsidized": _flag(projects, "is_subsidized"),
    }


@dataclass
class CityHistory:
    projects: pd.DataFrame
    """Recent market-rate projects, one row each."""
    built_per_year: float
    """Market-rate units built per year over the window."""
    max_project_units: Optional[int]
    """Largest recent market-rate project (units)."""
    left_out: dict
    """Recent projects left out: not housing / exempt / subsidized."""
    estimated_unit_share: Optional[float] = None
    """Share of the recent market-rate units whose count is an estimate
    (`units_estimated`); None when the data has no such flag."""


def vacant_sites(projects: pd.DataFrame) -> pd.DataFrame:
    """Recent projects as the vacant lots they were before building."""
    sites = projects.copy()
    sites["improvement_value"] = 0.0
    sites["existing_units"] = pd.NA
    sites["year_built"] = pd.NA
    sites["is_condo"] = pd.array([False] * len(sites), dtype="boolean")
    return sites


def city_history(parcels: pd.DataFrame, year: int, window_years: int = WINDOW_YEARS,
                 min_units: int = MIN_UNITS) -> CityHistory:
    """Recent market-rate building in the city. Projects left out as not market-rate
    are counted on the same basis as the ones kept (`min_units`+ known units), so the
    two are comparable; those with no unit count are reported separately."""
    window = built_in_window(parcels, year, window_years)
    units = pd.to_numeric(window.get("existing_units", pd.Series(dtype="float64")), errors="coerce")
    big = (units >= min_units).fillna(False)
    ex = exclusions(window)
    not_market = ex["not_housing"] | ex["exempt"] | ex["subsidized"]
    left_out = {
        "not_housing": int((ex["not_housing"] & big).sum()),
        "exempt": int((ex["exempt"] & ~ex["not_housing"] & big).sum()),
        "subsidized": int((ex["subsidized"] & ~ex["exempt"] & ~ex["not_housing"] & big).sum()),
        "no_unit_count": int((not_market & units.isna()).sum()),
    }
    market = window[(units >= min_units).fillna(False) & ~not_market]
    mu = pd.to_numeric(market.get("existing_units"), errors="coerce")
    est = None
    if "units_estimated" in market and market["units_estimated"].notna().any() and mu.sum():
        flag = market["units_estimated"].astype("boolean").fillna(False).astype(bool)
        est = float(mu[flag].sum() / mu.sum())
    return CityHistory(
        projects=market,
        built_per_year=float(mu.sum()) / window_years,
        max_project_units=int(mu.max()) if len(mu) and mu.notna().any() else None,
        left_out=left_out,
        estimated_unit_share=est,
    )


COVERAGE_STATUSES = ("modeled", "site_specific", "not_by_right", "not_in_rules", "no_zone")


def coverage(projects: pd.DataFrame, rules: pd.DataFrame,
             window_years: int = WINDOW_YEARS) -> dict:
    """How much of the city's recent market-rate building the model can see.

    Each recent project's units go to one status by its zone: `modeled` (a by-right
    multifamily zone in the rules table: the only place the model puts projects),
    `site_specific` (planned developments), `not_by_right` (in the table, but
    multifamily only conditional or not allowed), `not_in_rules` (a zone code with no
    row), `no_zone`. Returns units and shares by status, the modeled units per year,
    and the zones holding the most unseen units."""
    units = pd.to_numeric(projects.get("existing_units"), errors="coerce").fillna(0)
    zone = projects.get("zone_code", pd.Series(pd.NA, index=projects.index)).astype("string")
    mf = rules.set_index(rules["zone_code"].astype("string"))["multifamily_allowed"] \
        .astype("string").str.strip().str.lower()
    allowed = zone.map(mf)
    status = pd.Series("not_in_rules", index=projects.index, dtype="object")
    status[zone.isna()] = "no_zone"
    status[allowed.eq("by-right").fillna(False).astype(bool)] = "modeled"
    status[allowed.eq("site-specific").fillna(False).astype(bool)] = "site_specific"
    status[allowed.isin(["conditional", "no"]).fillna(False).astype(bool)] = "not_by_right"
    total = float(units.sum())
    by = {s: float(units[status == s].sum()) for s in COVERAGE_STATUSES}
    unseen = units[status != "modeled"].groupby(zone[status != "modeled"].fillna("<none>")).sum()
    return {
        "units": total,
        "units_by_status": by,
        "share_by_status": {s: (v / total if total else None) for s, v in by.items()},
        "modeled_per_year": by["modeled"] / window_years,
        "top_unseen_zones": {str(k): float(v) for k, v in
                             unseen.sort_values(ascending=False).head(8).items()},
        "units_by_zone": {str(k): float(v) for k, v in
                          units.groupby(zone.fillna("<none>")).sum().items() if v > 0},
    }
