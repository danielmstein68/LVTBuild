"""A city's recent apartment building, measured from its own parcels.

One definition used everywhere: the backtest, the assessed-to-cost ratio, the
project-size limit and the units-per-year headline.

Two sources, chosen by the columns the parcels carry:

- Permits (preferred): parcels tagged by `lvtbuild.permits.tag_parcels` with the
  Met Council's new 5+ unit permits. A recent project is a parcel (merged with
  the other parcels of its `project_id`) with a permit issued in the last
  `window_years`; its units are the units permitted.
- Assessor (fallback): a building of `min_units`+ units finished in the last
  `window_years`, merged across parcels by `project_id`.

A project is market-rate unless it is exempt (often public housing),
income-restricted, or not housing at all (`property_category` matching
`parcels.NOT_HOUSING`: hotels, nursing homes; or a permit that is mostly assisted
living or memory care units). Income-restricted: its permit reports public funds,
or, where parcels carry `affordable_share`, at least
`Assumptions.subsidized_affordable_share` of it is on the affordable tax class
(otherwise the city's `is_subsidized` flag). Buildings in TIF districts and
market-rate buildings with a few affordable units count as market-rate.
"""

from dataclasses import dataclass
from typing import Optional

import numpy as np
import pandas as pd

from .assumptions import DEFAULT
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


def affordable_share_from_rate(rate, full_rate: float, affordable_rate: float):
    """Share of a building's value on the affordable class, from its tax rate.

    A building with share s of its value on the affordable class pays
    (1 - s) x full + s x affordable, so s = (full - rate) / (full - affordable),
    clipped to [0, 1]. `rate` may be a class rate (tax capacity / market value) or an
    observed bill per $1,000 of market value, with the two reference rates in the same
    units: e.g. Minnesota class 4a 1.25% and 4d 0.25%, or a city's measured apartment
    and affordable-rental bills (`config.class_millage`)."""
    r = pd.to_numeric(pd.Series(rate), errors="coerce").to_numpy(dtype="float64")
    return np.clip((full_rate - r) / (full_rate - affordable_rate), 0.0, 1.0)


def _share_weights(rows: pd.DataFrame) -> pd.DataFrame:
    """Adds `_aw` (share x weight) and `_w` (weight) so a project's affordable share is
    sum(_aw) / sum(_w): its parcels' shares weighted by building value (land value
    where no building is assessed). Parcels with no share carry no weight."""
    share = pd.to_numeric(rows["affordable_share"], errors="coerce")
    imp = pd.to_numeric(rows.get("improvement_value"), errors="coerce").fillna(0)
    land = pd.to_numeric(rows.get("land_value"), errors="coerce").fillna(0)
    w = imp.where(imp > 0, land).clip(lower=1.0).where(share.notna(), 0.0)
    return rows.assign(_aw=share.fillna(0) * w, _w=w)


def _merged_share(g) -> pd.Series:
    w = g["_w"].sum()
    return (g["_aw"].sum() / w).where(w > 0)


def merge_projects(parcels: pd.DataFrame) -> pd.DataFrame:
    """One row per project: values and lot areas summed; units counted once when
    every parcel repeats the building total, summed otherwise."""
    pid = parcels["project_id"].astype("string").fillna(parcels["parcel_id"].astype("string"))
    rows = parcels.assign(_pid=pid)
    if "affordable_share" in rows:
        rows = _share_weights(rows)
    g = rows.groupby("_pid", sort=False)
    merged = g.first()
    if "affordable_share" in rows:
        merged["affordable_share"] = _merged_share(g)
    for col in ("land_value", "improvement_value", "lot_area_sqft"):
        if col in parcels:
            merged[col] = g[col].sum(min_count=1)
    merged["existing_units"] = g["existing_units"].agg(_project_units)
    merged["zone_code"] = g["zone_code"].agg(
        lambda s: s.mode().iloc[0] if s.notna().any() else pd.NA)
    for col in ("is_exempt", "is_subsidized", "is_condo"):
        if col in parcels:
            merged[col] = g[col].agg(lambda s: bool(s.astype("boolean").fillna(False).any()))
    merged = merged.reset_index(drop=True).drop(columns=["geometry", "_aw", "_w"], errors="ignore")
    return pd.DataFrame(merged)


def uses_permits(parcels: pd.DataFrame) -> bool:
    """True when the parcels carry permit tags (`lvtbuild.permits.tag_parcels`)."""
    return "permit_units" in parcels and "permit_year" in parcels


def _permit_projects(parcels: pd.DataFrame, year: int, window_years: int) -> pd.DataFrame:
    """One row per project with a new 5+ unit permit issued in [year - window, year).
    A project is a permitted parcel plus the other parcels sharing its `project_id`;
    `existing_units` is the units permitted, `permit_year` the first permit year.
    `year_built` stays the assessor's, so callers can tell a finished building
    (`year_built >= permit_year`) from one still under way or not yet assessed."""
    py = pd.to_numeric(parcels["permit_year"], errors="coerce")
    hit = ((py >= year - window_years) & (py < year)).fillna(False)
    key = parcels["parcel_id"].astype("string")
    if "project_id" in parcels:
        key = parcels["project_id"].astype("string").fillna(key)
    rows = parcels[key.isin(set(key[hit]))].copy()
    rows["_pid"] = key[rows.index]
    # Permits outside the window don't count toward this window's projects.
    rows.loc[~hit[rows.index], ["permit_units", "permit_care_units"]] = pd.NA
    rows.loc[~hit[rows.index], "permit_year"] = pd.NA
    if "affordable_share" in rows:
        rows = _share_weights(rows)
    g = rows.groupby("_pid", sort=False)
    merged = g.first()
    if "affordable_share" in rows:
        merged["affordable_share"] = _merged_share(g)
    for col in ("land_value", "improvement_value", "lot_area_sqft"):
        if col in rows:
            merged[col] = g[col].sum(min_count=1)
    merged["existing_units"] = g["permit_units"].sum(min_count=1).astype("float64")
    merged["permit_care_units"] = g["permit_care_units"].sum(min_count=1).astype("float64")
    merged["permit_year"] = g["permit_year"].min()
    if "year_built" in rows:
        merged["year_built"] = g["year_built"].max()
    if "zone_code" in rows:
        merged["zone_code"] = g["zone_code"].agg(
            lambda s: s.mode().iloc[0] if s.notna().any() else pd.NA)
    for col in ("is_exempt", "is_subsidized", "is_condo", "permit_public_funds"):
        if col in rows:
            merged[col] = g[col].agg(lambda s: bool(s.astype("boolean").fillna(False).any()))
    merged = merged.reset_index(drop=True).drop(columns=["geometry", "_aw", "_w"], errors="ignore")
    return pd.DataFrame(merged)


def built_in_window(parcels: pd.DataFrame, year: int,
                    window_years: int = WINDOW_YEARS) -> pd.DataFrame:
    """Projects started (permits) or finished (assessor) in [year - window, year),
    merged across parcels. No unit filter yet."""
    if uses_permits(parcels):
        return _permit_projects(parcels, year, window_years)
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
    not_housing = cat.str.contains("|".join(NOT_HOUSING), na=False).astype(bool)
    if "permit_care_units" in projects:
        care = pd.to_numeric(projects["permit_care_units"], errors="coerce").fillna(0)
        units = pd.to_numeric(projects.get("existing_units"), errors="coerce")
        not_housing |= (care >= 0.5 * units).fillna(False) & (care > 0)
    if "affordable_share" in projects:
        share = pd.to_numeric(projects["affordable_share"], errors="coerce")
        restricted = (share >= DEFAULT.subsidized_affordable_share).fillna(False).astype(bool)
    else:
        restricted = _flag(projects, "is_subsidized")
    return {
        "not_housing": not_housing,
        "exempt": _flag(projects, "is_exempt"),
        "subsidized": restricted | _flag(projects, "permit_public_funds"),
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
    source: str = "assessor"
    """Where the project list comes from: "permits" (Met Council survey) or "assessor"."""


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
        source="permits" if uses_permits(parcels) else "assessor",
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
