"""Backtest the baseline: does the model find where apartments actually got built?

The reform hasn't happened, but today's market has. Two checks, both under
current taxes only:

1. Where (recall). Take every market-rate multifamily project built in the last
   `window_years`. Put each site back to a vacant lot and ask whether the model
   would have found a project there that pencils today. Report the share that
   (a) sits in a by-right multifamily zone, (b) fits a prototype, and
   (c) is feasible at baseline, plus model units vs actual units and how far
   below the threshold the sites' returns sit.

2. How much (calibration). Run the model on today's parcels. Compare the
   baseline feasible stock (units on candidates that pencil today) with the
   actual units built per year. The ratio is the share of feasible units that
   actually get built each year; its inverse is an implied build-out period.

Projects are merged by `project_id` when parcels carry one, so a building spread
over several parcels counts once. Hotels, nursing homes and similar (matched on
`property_category`), exempt projects (often public housing) and projects flagged
`is_subsidized` are left out of the recall test and counted separately.

Caveats, reported with results: land on a built site is assessed after
development and may be higher than before; rents and costs are today's, not
those when each project started.
"""

from dataclasses import dataclass

import numpy as np
import pandas as pd

from .assumptions import DEFAULT, Assumptions
from .config import CityConfig
from .run import assumptions_for, resolve_assessed_to_cost, run_city, tax_system

from .parcels import NOT_HOUSING  # noqa: E402


@dataclass
class BacktestResult:
    projects: pd.DataFrame
    recall: dict
    calibration: dict


def _flag(df, col):
    if col not in df:
        return pd.Series(False, index=df.index)
    return df[col].astype("boolean").fillna(False).astype(bool)


def recent_projects(parcels: pd.DataFrame, year: int, window_years: int = 10,
                    min_units: int = 5) -> pd.DataFrame:
    """Multifamily projects (>= min_units) built in [year - window, year), merged by
    `project_id` when present."""
    yb = pd.to_numeric(parcels["year_built"], errors="coerce")
    sel = (yb >= year - window_years) & (yb < year)
    recent = parcels[sel.fillna(False)].copy()
    if "project_id" in recent and recent["project_id"].notna().any():
        recent = merge_projects(recent)
    units = pd.to_numeric(recent["existing_units"], errors="coerce")
    return recent[(units >= min_units).fillna(False)]


def merge_projects(parcels: pd.DataFrame) -> pd.DataFrame:
    """One row per project: values and lot areas summed; units counted once when
    every parcel repeats the building total, summed otherwise."""
    pid = parcels["project_id"].astype("string").fillna(parcels["parcel_id"].astype("string"))
    g = parcels.assign(_pid=pid).groupby("_pid", sort=False)
    first = g.first()
    merged = first.copy()
    for col in ("land_value", "improvement_value", "lot_area_sqft"):
        if col in parcels:
            merged[col] = g[col].sum(min_count=1)
    merged["existing_units"] = g["existing_units"].agg(_project_units)
    merged["zone_code"] = g["zone_code"].agg(
        lambda s: s.mode().iloc[0] if s.notna().any() else pd.NA)
    for col in ("is_exempt", "is_subsidized", "is_condo"):
        if col in parcels:
            merged[col] = g[col].agg(lambda s: bool(s.astype("boolean").fillna(False).any()))
    merged = merged.reset_index(drop=True)
    if hasattr(parcels, "geometry"):
        merged = merged.drop(columns="geometry", errors="ignore")
    return pd.DataFrame(merged)


def _project_units(s: pd.Series):
    """A project's units from its parcels' counts. If every parcel repeats the same
    count, the assessor put the building total on each parcel: count it once.
    Otherwise each parcel holds its own units: add them up."""
    v = pd.to_numeric(s, errors="coerce").dropna()
    if not len(v):
        return pd.NA
    return v.iloc[0] if v.nunique() == 1 else v.sum()


def _pct(s: pd.Series) -> dict:
    s = s.dropna()
    if not len(s):
        return {}
    return {f"p{q}": float(np.percentile(s, q)) for q in (10, 50, 90)} | {"max": float(s.max())}


def backtest(parcels: pd.DataFrame, rules: pd.DataFrame, config: CityConfig,
             base_costs: dict[str, float], bg_rents=None, window_years: int = 10,
             min_units: int = 5, base: Assumptions = DEFAULT) -> BacktestResult:
    a = assumptions_for(config, base)
    recent = recent_projects(parcels, config.year, window_years, min_units)
    if not len(recent):
        raise ValueError(
            f"no multifamily projects of {min_units}+ units built in the last {window_years} "
            "years; check year_built and existing_units")

    cat = recent.get("property_category", pd.Series(pd.NA, index=recent.index)).astype("string").str.lower()
    not_housing = cat.str.contains("|".join(NOT_HOUSING), na=False)
    exempt = _flag(recent, "is_exempt")
    subsidized = _flag(recent, "is_subsidized")
    keep = ~not_housing & ~exempt & ~subsidized
    market = recent[keep]
    if not len(market):
        raise ValueError("no market-rate recent projects left after exclusions")

    # 1. Where: rerun the market-rate sites as vacant lots.
    sites = market.copy()
    sites["improvement_value"] = 0.0
    sites["existing_units"] = pd.NA
    sites["year_built"] = pd.NA
    sites["is_condo"] = pd.array([False] * len(sites), dtype="boolean")
    city_taxes = tax_system(parcels, config)  # reform rates from the whole city, not the sites
    city_ratio = resolve_assessed_to_cost(parcels, config, base_costs, a)
    site_run = run_city(sites, rules, config, base_costs, bg_rents=bg_rents, base=base,
                        taxes=city_taxes, assessed_to_cost=city_ratio).parcels

    threshold = a.roc_threshold
    actual = market["existing_units"].astype("float64")
    projects = pd.DataFrame({
        "parcel_id": site_run["parcel_id"].to_numpy(),
        "zone_code": site_run["zone_code"].to_numpy(),
        "year_built": market["year_built"].to_numpy(),
        "actual_units": actual.to_numpy(),
        "exclude_reason": site_run["exclude_reason"].to_numpy(),
        "model_units": site_run["units_baseline"].astype("Float64").to_numpy(),
        "model_prototype": site_run["prototype_baseline"].to_numpy(),
        "roc_baseline": site_run["roc_baseline"].to_numpy(),
        "roc_baseline_low_cost": site_run["roc_baseline_low_cost"].to_numpy(),
    })
    projects["feasible_baseline"] = projects["roc_baseline"] >= threshold
    projects["feasible_baseline_low_cost"] = projects["roc_baseline_low_cost"] >= threshold

    n = len(projects)
    reasons = projects["exclude_reason"]
    in_zone = ~reasons.isin(["no_zone", "zone_not_in_rules", "no_by_right_multifamily"])
    fits = projects["model_units"].notna()
    size = (projects.loc[fits, "model_units"] / projects.loc[fits, "actual_units"]).astype("float64")

    recall = {
        "projects": int(n),
        "units": float(actual.sum()),
        "left_out": {"not_housing": int(not_housing.sum()), "exempt": int(exempt.sum()),
                     "subsidized": int((subsidized & ~exempt).sum())},
        "share_in_by_right_zone": float(in_zone.mean()),
        "share_fit": float(fits.mean()),
        "share_feasible": float(projects["feasible_baseline"].fillna(False).astype(bool).mean()),
        "share_feasible_low_cost": float(projects["feasible_baseline_low_cost"].fillna(False).astype(bool).mean()),
        "median_model_to_actual_units": float(size.median()) if len(size) else None,
        "roc_baseline": _pct(projects["roc_baseline"].astype("float64")),
        "exclude_reasons": {str(k): int(v) for k, v in reasons.fillna("candidate").value_counts().items()},
    }

    # 2. How much: today's parcels, baseline feasibility only.
    today = run_city(parcels, rules, config, base_costs, bg_rents=bg_rents, base=base,
                     taxes=city_taxes, assessed_to_cost=city_ratio).parcels
    cands = today[today["candidate"]]
    feasible_today = cands["roc_baseline"] >= threshold
    feasible_stock = float(cands.loc[feasible_today, "units_baseline"].sum())
    built_per_year = float(actual.sum()) / window_years
    conversion = built_per_year / feasible_stock if feasible_stock else None
    calibration = {
        "candidates": int(len(cands)),
        "candidate_roc_baseline": _pct(cands["roc_baseline"]),
        "baseline_feasible_parcels": int(feasible_today.sum()),
        "baseline_feasible_units": feasible_stock,
        "actual_units_per_year": built_per_year,
        "annual_conversion": conversion,
        "implied_build_out_years": (1 / conversion) if conversion else None,
    }
    return BacktestResult(projects, recall, calibration)
