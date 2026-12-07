"""Run a whole city: screen parcels, price projects, count units, describe land release.

    result = run_city(parcels, rules, config, base_costs)

`parcels` is the standard table (`lvtbuild.parcels.standardize`) with zone codes
joined (`lvtbuild.zoning.join_zoning`). Same inputs always give the same numbers.

For each candidate parcel every fitting option (prototype x parking) is priced.
A parcel is feasible under a tax regime if any option clears the threshold; the
developer then builds the feasible option creating the most value (`best_option`).
A parcel is newly feasible if some option clears the threshold under the reform
and none does today; its units are those of the reform's chosen option, net of
any homes already on the parcel.

Each city is first calibrated from its own recent building (`calibrate_city`): the
assessed-to-cost ratio of new buildings, the largest recent project (no model
project may be bigger), the units built per year, and the rent level: the
Zillow-based new-build rent is scaled so that the typical recent market-rate
project, re-run as a vacant lot under today's taxes, just pencils
(`measure_rent_factor`). Neighborhood rents vary around that level. The headline turns newly
feasible units into units per year in proportion to today's feasible stock and
the city's actual pace of building (`flow.units_per_year`).
"""

import dataclasses
import math
from dataclasses import dataclass
from typing import Optional

import pandas as pd

from . import land_release
from .assumptions import DEFAULT, Assumptions
from .config import CityConfig
from .conversion import (blend_slope, blended_se, level_for, margin_points, rate,
                         site_covariates, site_offset)
from .flow import UnitsPerYear, units_per_year
from .history import city_history, coverage, vacant_sites
from .proforma import evaluate_project, hard_cost_per_sqft
from .rents import ZipRents, parcel_rents
from .screen import screen, summarize
from .taxes import TaxSystem, revenue_neutral_rates

COST_CASES = {"low": -1, "base": 0, "high": 1}
SLOPE_CASES = {"slope_low": -1, "slope_high": 1}
"""Conversion slope -/+ one standard error, at base costs: the headline's main uncertainty."""
"""Hard cost multipliers: base x (1 + sign x cost_band). Low costs = more feasible."""

REFERENCE_CONSTRUCTION = "wood frame"
"""Assessed-to-cost is measured against a 5-story wood mid-rise at the city's costs."""


@dataclass
class CityCalibration:
    """What the city's own recent building says (see `lvtbuild.history`)."""
    assessed_to_cost: float
    assessed_source: str      # config / measured / default
    assessed_projects: int
    max_project_units: Optional[int]
    max_project_source: str   # config / measured / none
    built_per_year: Optional[float]
    left_out: dict
    rent_factor: Optional[float] = None  # None = not yet measured (see calibrate_city)
    rent_source: str = "none"            # config / measured / none (too few projects)
    rent_projects: int = 0
    rent_at_bound: bool = False
    conversion_slope: Optional[float] = None   # after blending and the responsiveness slider
    conversion_weight_own: float = 0.0         # weight on the city's own slope estimate
    conversion_level: Optional[float] = None   # set so today's rates match built_per_year
    conversion_slope_se: Optional[float] = None
    base_rent: Optional[float] = None    # the config (Zillow-based) city rent
    coverage: Optional[dict] = None      # recent building by zone status (history.coverage)
    estimated_unit_share: Optional[float] = None  # share of recent units that are estimates
    history_source: str = "assessor"     # permits (Met Council survey) or assessor (history.CityHistory)
    recent_modeled_per_year: Optional[float] = None  # pace in modeled zones, last a.recent_pace_years
    recent_projects: int = 0                          # market-rate projects behind that pace
    recent_years: Optional[tuple] = None              # (first, last) year of that pace

    @property
    def modeled_per_year(self) -> Optional[float]:
        """Units built per year in zones the model can place projects in: the pace the
        conversion curve is set to. Falls back to all building when coverage is unknown."""
        if self.coverage is None:
            return self.built_per_year
        return self.coverage["modeled_per_year"] or None


@dataclass
class CityResult:
    parcels: pd.DataFrame
    taxes: TaxSystem
    calibration: CityCalibration
    assumptions: Assumptions
    screen_counts: dict
    stock: dict
    baseline_stock: dict
    units_per_year: dict[str, UnitsPerYear]
    land_release: dict
    rules: Optional[pd.DataFrame] = None  # the zoning rules the run used (capacity report)

    @property
    def assessed_to_cost(self) -> float:
        return self.calibration.assessed_to_cost


def assumptions_for(config: CityConfig, base: Assumptions = DEFAULT) -> Assumptions:
    """City assumptions: its cap rate, a threshold of cap rate + spread, and the sliders
    (theta, responsiveness)."""
    return dataclasses.replace(base, cap_rate=config.cap_rate.value,
                               roc_threshold=config.cap_rate.value + base.roc_spread,
                               **config.sliders)


def tax_system(parcels: pd.DataFrame, config: CityConfig) -> TaxSystem:
    cap = config.cap_pct.value if config.cap_pct else None
    if config.land_millage is not None:
        land_m, impr_m = config.land_millage.value, config.improvement_millage.value
    else:
        taxable = ~parcels["is_exempt"].fillna(False).astype(bool)
        classes = parcels.loc[taxable, "tax_class"] if "tax_class" in parcels else None
        land_m, impr_m = revenue_neutral_rates(
            parcels.loc[taxable, "land_value"], parcels.loc[taxable, "improvement_value"],
            config.current_millage.value, config.reform_ratio.value,
            tax_class=classes, class_millage=config.class_millage,
            cap_pct=cap, class_cap_pct=config.class_cap_pct,
        )
    return TaxSystem(
        current_millage=config.current_millage.value,
        land_millage=land_m,
        improvement_millage=impr_m,
        cap_pct=cap,
        outside_cap_millage=config.outside_cap_millage.value if config.outside_cap_millage else 0.0,
        class_millage=dict(config.class_millage),
        class_cap_pct=dict(config.class_cap_pct),
    )


def hard_cost(base_psf: float, construction: str, config: CityConfig, a: Assumptions) -> float:
    """Local hard cost. With HUD cost indexes in the config, walk-ups (no elevator) use
    the walk-up index and every elevator building the elevator index (falling back to
    the walk-up index). Without them, the labor share is scaled by the wage index."""
    if config.cost_index is not None:
        idx = config.cost_index.value
        if construction != "wood walk-up" and config.cost_index_elevator is not None:
            idx = config.cost_index_elevator.value
        return base_psf * idx * config.union_factor.value
    return hard_cost_per_sqft(base_psf, config.wage_index.value, config.union_factor.value, a)


def measure_assessed_to_cost(projects: pd.DataFrame, config: CityConfig,
                             base_costs: dict[str, float], a: Assumptions):
    """Median assessed building value per unit of recent market-rate projects,
    divided by the model's development cost per unit for the reference building
    (unit size / efficiency x hard cost x (1 + soft costs)). Projects finished in
    the last year are skipped, since assessors often value them only partly; with
    permit-based projects, so are those the assessor doesn't yet show as finished.
    Returns (ratio, projects used), or (None, 0)."""
    if not len(projects):
        return None, 0
    yb = pd.to_numeric(projects["year_built"], errors="coerce")
    units = pd.to_numeric(projects["existing_units"], errors="coerce")
    sel = ((yb < config.year - 1) & (units > 0) & (projects["improvement_value"] > 0)).fillna(False)
    if "permit_year" in projects:
        # Permit-based projects: only buildings the assessor shows finished since the
        # permit, so an old building still standing isn't taken for the new one.
        sel &= (yb >= pd.to_numeric(projects["permit_year"], errors="coerce")).fillna(False)
    if not sel.any():
        return None, 0
    per_unit = projects.loc[sel, "improvement_value"] / units[sel]
    hard = hard_cost(base_costs[REFERENCE_CONSTRUCTION], REFERENCE_CONSTRUCTION, config, a)
    cost_per_unit = a.unit_size_sqft / a.efficiency * hard * (1 + a.soft_cost_share)
    return float(per_unit.median() / cost_per_unit), int(sel.sum())


def calibrate(parcels: pd.DataFrame, config: CityConfig, base_costs: dict[str, float],
              a: Assumptions) -> CityCalibration:
    """Calibrate a city from its own parcels; config values with sources override."""
    hist = city_history(parcels, config.year)
    if config.assessed_to_cost is not None:
        ratio, src, n = config.assessed_to_cost.value, "config", 0
    else:
        ratio, n = measure_assessed_to_cost(hist.projects, config, base_costs, a)
        src = "measured" if ratio is not None else "default"
        ratio = ratio if ratio is not None else 1.0
    if config.max_project_units is not None:
        cap, cap_src = int(config.max_project_units.value), "config"
    else:
        cap = hist.max_project_units
        cap_src = "measured" if cap is not None else "none"
    built = hist.built_per_year if len(hist.projects) else None
    cal = CityCalibration(ratio, src, n, cap, cap_src, built, hist.left_out,
                          base_rent=config.rent_per_unit_month.value,
                          estimated_unit_share=hist.estimated_unit_share,
                          history_source=hist.source)
    if config.rent_factor is not None:
        cal.rent_factor, cal.rent_source = config.rent_factor.value, "config"
    return cal


def calibrate_city(parcels: pd.DataFrame, rules: pd.DataFrame, config: CityConfig,
                   base_costs: dict[str, float], a: Assumptions, taxes: TaxSystem,
                   zip_rents: Optional[ZipRents] = None,
                   bg_rents: Optional[pd.Series] = None) -> CityCalibration:
    """`calibrate`, plus coverage and the rent level (need the zoning rules, taxes and rents)."""
    cal = calibrate(parcels, config, base_costs, a)
    cal.coverage = coverage(city_history(parcels, config.year).projects, rules)
    recent = city_history(parcels, config.year, window_years=a.recent_pace_years).projects
    cal.recent_modeled_per_year = coverage(recent, rules, window_years=a.recent_pace_years)[
        "modeled_per_year"]
    cal.recent_projects = int(len(recent))
    cal.recent_years = (config.year - a.recent_pace_years, config.year - 1)
    if cal.rent_factor is None:
        if zip_rents is not None and zip_rents.reference is None:
            zip_rents = zip_rents.for_city(parcels)
        f, n, at_bound = measure_rent_factor(parcels, rules, config, base_costs, a, taxes,
                                             cal, zip_rents, bg_rents)
        cal.rent_factor, cal.rent_projects, cal.rent_at_bound = f, n, at_bound
        cal.rent_source = "measured" if n else "none"
    return cal


def area_rents(out: pd.DataFrame, city_rent: float, a: Assumptions,
               zip_rents: Optional[ZipRents] = None,
               bg_rents: Optional[pd.Series] = None) -> tuple[pd.Series, pd.Series]:
    """Each parcel's rent before the rent-level factor, and its source."""
    if zip_rents is not None:
        zips = zip_rents.parcel_zips(out)
        return parcel_rents(zips, zip_rents.rents, city_rent, reference_rent=zip_rents.reference,
                            a=a, bounds=a.zip_rent_index_bounds, source_name="zip")
    if bg_rents is not None and "block_group" in out:
        return parcel_rents(out["block_group"], bg_rents, city_rent, a=a)
    return (pd.Series(city_rent, index=out.index, dtype="float64"),
            pd.Series("city", index=out.index, dtype="string"))


def rent_lines(projects, rules, config, base_costs, a, taxes, calibration,
               zip_rents=None, bg_rents=None) -> list:
    """For recent projects re-run as vacant lots at base cost under today's taxes: one
    list per project that fits the zoning rules, holding (ROC at factor 1, ROC gained per
    unit of factor) for each of its options. ROC is (k x rent - tax) / TDC, linear in
    rent, so pricing each option at rent 1x and 2x gives the line exactly."""
    sites = vacant_sites(projects)
    if not len(sites):
        return []
    s = screen(sites, rules, config.year, a, max_project_units=calibration.max_project_units)
    s = s[s["candidate"]].copy()
    if not len(s):
        return []
    s["rent_per_unit_month"], _ = area_rents(s, config.rent_per_unit_month.value, a,
                                             zip_rents, bg_rents)
    ratio = calibration.assessed_to_cost
    lines = []
    for _, p in s.iterrows():
        opts = []
        for fit in p["fits"]:
            p1 = p.copy()
            r1 = _price(p1, fit, 1.0, config, base_costs, taxes, a, ratio).roc_baseline
            p1["rent_per_unit_month"] = 2 * p["rent_per_unit_month"]
            r2 = _price(p1, fit, 1.0, config, base_costs, taxes, a, ratio).roc_baseline
            opts.append((r1, r2 - r1))  # ROC at factor f = r1 + (f - 1) x slope
        lines.append(opts)
    return lines


def pencil_share(lines: list, factor: float, threshold: float) -> float:
    """Share of projects (from `rent_lines`) with some option clearing the threshold at
    this rent factor."""
    if not lines:
        return float("nan")
    ok = [any(r1 + (factor - 1) * sl >= threshold for r1, sl in opts) for opts in lines]
    return sum(ok) / len(ok)


def factor_for_share(lines: list, a) -> tuple[float, bool]:
    """Smallest rent factor (to 0.001) at which `a.rent_calibration_share` of the projects
    pencil, within `a.rent_factor_bounds`; also whether a bound was hit. Each option's
    return rises with rent, so the share does too and bisection finds it."""
    lo, hi = a.rent_factor_bounds
    target = a.rent_calibration_share
    if pencil_share(lines, lo, a.roc_threshold) >= target:
        return lo, True
    if pencil_share(lines, hi, a.roc_threshold) < target:
        return hi, True
    while hi - lo > 1e-4:
        mid = (lo + hi) / 2
        if pencil_share(lines, mid, a.roc_threshold) >= target:
            hi = mid
        else:
            lo = mid
    return round(math.ceil(hi * 1000) / 1000, 3), False


def measure_rent_factor(parcels, rules, config, base_costs, a, taxes, calibration,
                        zip_rents=None, bg_rents=None) -> tuple[float, int, bool]:
    """Factor on the city rent at which `a.rent_calibration_share` of recent market-rate
    projects, re-run as vacant lots at base cost under today's taxes, clear the
    threshold. Returns (factor, projects used, hit a bound); (1.0, 0, False) when
    fewer than `a.rent_calibration_min_projects` projects fit the zoning rules."""
    lines = rent_lines(city_history(parcels, config.year).projects, rules, config, base_costs,
                       a, taxes, calibration, zip_rents, bg_rents)
    if len(lines) < a.rent_calibration_min_projects:
        return 1.0, 0, False
    f, at_bound = factor_for_share(lines, a)
    return f, len(lines), at_bound


def _price(p, fit, mult, config, base_costs, taxes, a, assessed_to_cost):
    parking_cost = (a.surface_parking_cost_per_space if fit.parking_type == "surface"
                    else a.parking_cost_per_space)
    return evaluate_project(
        land_value=float(p["land_value"]),
        existing_improvement_value=float(p["improvement_value"]),
        demolition=a.demolition_cost if p["improvement_value"] > 0 else 0.0,
        gross_sqft=fit.gross_sqft,
        units=fit.units,
        rent_per_unit_month=float(p["rent_per_unit_month"]),
        parking_spaces=fit.parking_spaces,
        cost_per_space=parking_cost,
        impact_fees=config.fees_per_unit.value * fit.units,
        hard_psf=hard_cost(base_costs[fit.prototype.construction] * mult,
                           fit.prototype.construction, config, a),
        taxes=taxes,
        assessed_to_cost=assessed_to_cost,
        abatement_share=config.abatement_share.value,
        new_building_class=config.new_building_class,
        parcel_class=p.get("tax_class") if pd.notna(p.get("tax_class", pd.NA)) else None,
        a=a,
    )


def best_option(priced, regime: str, threshold: float):
    """The project a developer would build under one tax regime.

    Among options that clear the threshold, the one creating the most value:
    NOI / threshold - development cost (what the finished building is worth at the
    required return, less what it costs). Developers maximize profit, not the
    percentage return, so on expensive land a denser building with a slightly lower
    return wins. If no option clears the threshold, the one with the best return
    (closest to building) is reported.
    """
    def roc(x):
        return getattr(x[1], f"roc_{regime}")

    def value(x):
        tdc = getattr(x[1], f"tdc_{regime}")
        return roc(x) * tdc / threshold - tdc

    feasible = [x for x in priced if roc(x) >= threshold]
    return max(feasible, key=value) if feasible else max(priced, key=roc)


def _net(units, existing) -> float:
    """New units net of homes already on the parcel (unknown = none)."""
    e = 0.0 if pd.isna(existing) else float(existing)
    return max(0.0, float(units) - e)


def run_city(parcels: pd.DataFrame, rules: pd.DataFrame, config: CityConfig,
             base_costs: dict[str, float], bg_rents: Optional[pd.Series] = None,
             base: Assumptions = DEFAULT, taxes: Optional[TaxSystem] = None,
             calibration: Optional[CityCalibration] = None,
             zip_rents: Optional[ZipRents] = None) -> CityResult:
    """`zip_rents`: Zillow ZORI by ZIP (`lvtbuild.rents.fetch_zip_rents`), the preferred
    neighborhood rent. `bg_rents`: ACS median gross rent by block group, used only
    when `zip_rents` is not given. Without either, or for parcels with no area
    estimate, every parcel gets the city rent.
    `taxes`, `calibration`: computed from `parcels` when not given. Pass them when
    `parcels` is a subset of the city, so rates and calibration stay citywide."""
    a = assumptions_for(config, base)
    if taxes is None:
        taxes = tax_system(parcels, config)
    if zip_rents is not None and zip_rents.reference is None:
        zip_rents = zip_rents.for_city(parcels)
    if calibration is None:
        calibration = calibrate_city(parcels, rules, config, base_costs, a, taxes,
                                     zip_rents=zip_rents, bg_rents=bg_rents)
    if calibration.coverage is None:
        calibration = dataclasses.replace(
            calibration, coverage=coverage(city_history(parcels, config.year).projects, rules))
    if calibration.rent_factor is None:
        calibration = dataclasses.replace(calibration)
        f, n, at_bound = measure_rent_factor(parcels, rules, config, base_costs, a, taxes,
                                             calibration, zip_rents, bg_rents)
        calibration.rent_factor, calibration.rent_projects = f, n
        calibration.rent_at_bound, calibration.rent_source = at_bound, ("measured" if n else "none")
    ratio = calibration.assessed_to_cost
    out = screen(parcels, rules, config.year, a, max_project_units=calibration.max_project_units)

    if zip_rents is not None:
        out["zip_code"] = zip_rents.parcel_zips(out)
    rent, out["rent_source"] = area_rents(out, config.rent_per_unit_month.value, a,
                                          zip_rents, bg_rents)
    out["rent_per_unit_month"] = rent * calibration.rent_factor

    existing = (out["existing_units"] if "existing_units" in out
                else pd.Series(pd.NA, index=out.index))
    cands = out.index[out["candidate"]]
    all_cols = ["roc_baseline", "roc_policy", "newly_feasible", "feasible_baseline", "units",
                "units_net", "units_baseline", "units_baseline_net", "prototype",
                "construction", "gross_sqft", "parking_type", "parking_spaces",
                "stairs", "prototype_baseline"]
    stock, baseline_stock, priced_cases = {}, {}, {}
    for case, sign in COST_CASES.items():
        mult = 1 + sign * a.cost_band
        rows = {}
        for i in cands:
            p = out.loc[i]
            priced = [(fit, _price(p, fit, mult, config, base_costs, taxes, a, ratio))
                      for fit in p["fits"]]
            fb, rb = best_option(priced, "baseline", a.roc_threshold)
            fp, rp = best_option(priced, "policy", a.roc_threshold)
            feasible_base = rb.roc_baseline >= a.roc_threshold
            rows[i] = dict(roc_baseline=rb.roc_baseline, roc_policy=rp.roc_policy,
                           newly_feasible=rp.roc_policy >= a.roc_threshold and not feasible_base,
                           feasible_baseline=feasible_base,
                           units=fp.units, units_net=_net(fp.units, existing[i]),
                           units_baseline=fb.units,
                           units_baseline_net=_net(fb.units, existing[i]),
                           prototype=fp.prototype.name, construction=fp.prototype.construction,
                           gross_sqft=fp.gross_sqft, parking_type=fp.parking_type,
                           parking_spaces=fp.parking_spaces, stairs=fp.stairs,
                           prototype_baseline=fb.prototype.name)
        res = pd.DataFrame.from_dict(rows, orient="index", columns=all_cols)
        priced_cases[case] = res
        cols = all_cols if case == "base" else ["roc_baseline", "roc_policy", "newly_feasible",
                                                "feasible_baseline", "units", "units_net"]
        suffix = "" if case == "base" else f"_{case}_cost"
        for c in cols:
            out[f"{c}{suffix}"] = res[c]
        for c in ("newly_feasible", "feasible_baseline"):
            out[f"{c}{suffix}"] = out[f"{c}{suffix}"].astype("boolean").fillna(False)
        out[f"units{suffix}"] = pd.to_numeric(out[f"units{suffix}"], errors="coerce").astype("Int64")
        for c in ("roc_baseline", "roc_policy", "units_net"):
            out[f"{c}{suffix}"] = pd.to_numeric(out[f"{c}{suffix}"], errors="coerce").astype("float64")
        newly = out[f"newly_feasible{suffix}"].astype(bool)
        stock[case] = float(out.loc[newly, f"units_net{suffix}"].sum())
        base_ok = res["feasible_baseline"].astype("boolean").fillna(False).astype(bool)
        baseline_stock[case] = float(pd.to_numeric(res.loc[base_ok, "units_baseline_net"]).sum())

    # Conversion curve: slope blended and scaled, level set at base costs so today's
    # rates add up to the city's actual pace; the same curve applies to every cost case.
    own = config.conversion_slope
    slope, w_own = blend_slope(a.conversion_slope, own.value if own else None,
                               config.conversion_slope_se.value if own else None,
                               a.conversion_slope_between_city_sd)
    slope_se = blended_se(a.conversion_slope_se, w_own, a.conversion_slope_between_city_sd)
    slope, slope_se = slope * a.responsiveness, slope_se * a.responsiveness
    base_res = priced_cases["base"]
    m_base = margin_points(base_res["roc_baseline"], a.roc_threshold, a)
    # Site terms (vacant lot, size of today's model project at base costs, today's land
    # value per square foot) are traits of the parcel: the same for every case and both
    # tax regimes.
    offset_all = pd.Series(site_offset(site_covariates(
        out.loc[base_res.index, "improvement_value"], base_res["units_baseline_net"],
        out.loc[base_res.index, "land_value"], out.loc[base_res.index, "lot_area_sqft"]), a),
        index=base_res.index)

    def curve(res, s, lvl):
        """(today, reform) units per year per parcel under slope s and level lvl."""
        off = offset_all.reindex(res.index).fillna(0).to_numpy("float64")
        mb = margin_points(res["roc_baseline"], a.roc_threshold, a)
        mp = margin_points(res["roc_policy"], a.roc_threshold, a)
        today = pd.to_numeric(res["units_baseline_net"]).to_numpy("float64") * rate(mb, lvl, s, off)
        reform = pd.to_numeric(res["units_net"]).to_numpy("float64") * rate(mp, lvl, s, off)
        return today, reform

    def headline_for(res, s, lvl):
        if lvl is None:
            return None
        if not len(res):
            return 0.0
        today, reform = curve(res, s, lvl)
        return float((reform - today).sum())

    level = level_for(base_res["units_baseline_net"], m_base, slope, calibration.modeled_per_year,
                      offset_all.to_numpy("float64"))
    calibration = dataclasses.replace(calibration, conversion_slope=slope, conversion_slope_se=slope_se,
                                      conversion_weight_own=w_own, conversion_level=level)
    upy = {}
    for case, res in priced_cases.items():
        suffix = "" if case == "base" else f"_{case}_cost"
        if level is not None and len(res):
            today, reform = curve(res, slope, level)
            out.loc[res.index, f"units_per_year_today{suffix}"] = today
            out.loc[res.index, f"extra_units_per_year{suffix}"] = reform - today
        upy[case] = units_per_year(headline_for(res, slope, level), stock[case],
                                   config.housing_units.value, taxes.ratio, a)
    # Slope -/+ 1 s.e. at base costs; the level is re-set so today's pace still holds.
    for case, sign in SLOPE_CASES.items():
        s = max(0.0, slope + sign * slope_se)
        lvl = level_for(base_res["units_baseline_net"], m_base, s, calibration.modeled_per_year,
                        offset_all.to_numpy("float64"))
        upy[case] = units_per_year(headline_for(base_res, s, lvl), stock["base"],
                                   config.housing_units.value, taxes.ratio, a)

    return CityResult(
        parcels=out,
        taxes=taxes,
        calibration=calibration,
        assumptions=a,
        screen_counts=summarize(out),
        stock=stock,
        baseline_stock=baseline_stock,
        units_per_year=upy,
        land_release=land_release.describe(parcels, rules, taxes, a),
        rules=rules,
    )
