"""Run a whole city: screen parcels, price projects, count units, describe land release.

    result = run_city(parcels, rules, config, base_costs)

`parcels` is the standard table (`lvtbuild.parcels.standardize`) with zone codes
joined (`lvtbuild.zoning.join_zoning`). Same inputs always give the same numbers.

For each candidate parcel every fitting option (prototype x parking) is priced.
A parcel is feasible under a tax regime if any option clears the threshold; the
developer then builds the feasible option creating the most value (`best_option`).
A parcel is newly feasible if some option clears the threshold under the reform
and none does today; its units are those of the reform's chosen option.
"""

import dataclasses
from dataclasses import dataclass
from typing import Optional

import pandas as pd

from . import land_release
from .assumptions import DEFAULT, Assumptions
from .config import CityConfig
from .flow import UnitsPerYear, units_per_year
from .proforma import evaluate_project, hard_cost_per_sqft
from .rents import parcel_rents
from .screen import screen, summarize
from .taxes import TaxSystem, revenue_neutral_rates

COST_CASES = {"low": -1, "base": 0, "high": 1}
"""Hard cost multipliers: base x (1 + sign x cost_band). Low costs = more feasible."""


@dataclass
class CityResult:
    parcels: pd.DataFrame
    taxes: TaxSystem
    assessed_to_cost: float
    assumptions: Assumptions
    screen_counts: dict
    stock: dict
    units_per_year: dict[str, UnitsPerYear]
    land_release: dict


def assumptions_for(config: CityConfig, base: Assumptions = DEFAULT) -> Assumptions:
    """City assumptions: its cap rate, a threshold of cap rate + spread (unless the
    user set the threshold slider), and any other sliders."""
    sliders = dict(config.sliders)
    threshold = sliders.pop("roc_threshold", config.cap_rate.value + base.roc_spread)
    return dataclasses.replace(base, cap_rate=config.cap_rate.value,
                               roc_threshold=threshold, **sliders)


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


REFERENCE_CONSTRUCTION = "wood frame"
"""Assessed-to-cost is measured against a 5-story wood mid-rise at the city's costs."""


def measure_assessed_to_cost(parcels: pd.DataFrame, config: CityConfig,
                             base_costs: dict[str, float], a: Assumptions,
                             window_years: int = 10, min_units: int = 5):
    """Median assessed building value per unit of recent market-rate apartment
    buildings, divided by the model's development cost per unit for the reference
    building (unit size / efficiency x hard cost x (1 + soft costs)). Returns
    (ratio, buildings), or (None, 0) when year built or unit counts are missing."""
    from .parcels import NOT_HOUSING
    if "year_built" not in parcels or "existing_units" not in parcels:
        return None, 0
    yb = pd.to_numeric(parcels["year_built"], errors="coerce")
    units = pd.to_numeric(parcels["existing_units"], errors="coerce")
    sel = (yb >= config.year - window_years) & (yb < config.year) & (units >= min_units)
    sel &= parcels["improvement_value"] > 0
    for flag in ("is_exempt", "is_subsidized"):
        if flag in parcels:
            sel &= ~parcels[flag].astype("boolean").fillna(False).astype(bool)
    if "property_category" in parcels:
        cat = parcels["property_category"].astype("string").str.lower()
        sel &= ~cat.str.contains("|".join(NOT_HOUSING), na=False).astype(bool)
    sel = sel.fillna(False).astype(bool)
    if not sel.any():
        return None, 0
    per_unit = parcels.loc[sel, "improvement_value"] / units[sel]
    hard = hard_cost(base_costs[REFERENCE_CONSTRUCTION], REFERENCE_CONSTRUCTION, config, a)
    cost_per_unit = a.unit_size_sqft / a.efficiency * hard * (1 + a.soft_cost_share)
    return float(per_unit.median() / cost_per_unit), int(sel.sum())


def resolve_assessed_to_cost(parcels, config, base_costs, a) -> float:
    """The config's sourced value if set, else measured from the city's own recent
    buildings, else 1.0 (assessed at full cost)."""
    if config.assessed_to_cost is not None:
        return config.assessed_to_cost.value
    ratio, _ = measure_assessed_to_cost(parcels, config, base_costs, a)
    return ratio if ratio is not None else 1.0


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


def run_city(parcels: pd.DataFrame, rules: pd.DataFrame, config: CityConfig,
             base_costs: dict[str, float], bg_rents: Optional[pd.Series] = None,
             base: Assumptions = DEFAULT, taxes: Optional[TaxSystem] = None,
             assessed_to_cost: Optional[float] = None) -> CityResult:
    """`bg_rents`: ACS median gross rent by block group (`lvtbuild.rents`). Without it,
    or for parcels with no block group, every parcel gets the city rent.
    `taxes`: the city's tax system; computed from `parcels` when not given (pass it
    when `parcels` is a subset of the city, so reform rates stay citywide).
    `assessed_to_cost`: overrides the config or measured ratio (same reason)."""
    a = assumptions_for(config, base)
    if taxes is None:
        taxes = tax_system(parcels, config)
    ratio = (assessed_to_cost if assessed_to_cost is not None
             else resolve_assessed_to_cost(parcels, config, base_costs, a))
    out = screen(parcels, rules, config.year, a)

    city_rent = config.rent_per_unit_month.value
    if bg_rents is not None and "block_group" in out:
        out["rent_per_unit_month"], out["rent_source"] = parcel_rents(
            out["block_group"], bg_rents, city_rent, a=a)
    else:
        out["rent_per_unit_month"] = city_rent
        out["rent_source"] = pd.Series("city", index=out.index, dtype="string")

    cands = out.index[out["candidate"]]
    for case, sign in COST_CASES.items():
        mult = 1 + sign * a.cost_band
        rows = {}
        for i in cands:
            p = out.loc[i]
            priced = [(fit, _price(p, fit, mult, config, base_costs, taxes, a, ratio))
                      for fit in p["fits"]]
            fb, rb = best_option(priced, "baseline", a.roc_threshold)
            fp, rp = best_option(priced, "policy", a.roc_threshold)
            newly = rp.roc_policy >= a.roc_threshold and rb.roc_baseline < a.roc_threshold
            rows[i] = dict(roc_baseline=rb.roc_baseline, roc_policy=rp.roc_policy,
                           newly_feasible=newly, units=fp.units, units_baseline=fb.units,
                           prototype=fp.prototype.name, construction=fp.prototype.construction,
                           gross_sqft=fp.gross_sqft, parking_type=fp.parking_type,
                           parking_spaces=fp.parking_spaces,
                           prototype_baseline=fb.prototype.name)
        res = pd.DataFrame.from_dict(rows, orient="index")
        cols = (["roc_baseline", "roc_policy", "newly_feasible", "units"] if case != "base"
                else list(res.columns) or ["roc_baseline", "roc_policy", "newly_feasible", "units",
                                           "units_baseline", "prototype", "construction",
                                           "gross_sqft", "parking_type", "parking_spaces",
                                           "prototype_baseline"])
        suffix = "" if case == "base" else f"_{case}_cost"
        for c in cols:
            out[f"{c}{suffix}"] = res[c] if c in res else pd.NA
        out[f"newly_feasible{suffix}"] = (out[f"newly_feasible{suffix}"]
                                          .astype("boolean").fillna(False))
        out[f"units{suffix}"] = pd.to_numeric(out[f"units{suffix}"], errors="coerce").astype("Int64")
        for c in ("roc_baseline", "roc_policy"):
            out[f"{c}{suffix}"] = pd.to_numeric(out[f"{c}{suffix}"], errors="coerce").astype("float64")

    stock = {}
    for case in COST_CASES:
        sfx = "" if case == "base" else f"_{case}_cost"
        stock[case] = float(out.loc[out[f"newly_feasible{sfx}"].astype(bool), f"units{sfx}"].sum())
    upy = {case: units_per_year(stock[case], config.housing_units.value, taxes.ratio, a)
           for case in stock}

    return CityResult(
        parcels=out,
        taxes=taxes,
        assessed_to_cost=ratio,
        assumptions=a,
        screen_counts=summarize(out),
        stock=stock,
        units_per_year=upy,
        land_release=land_release.describe(parcels, rules, taxes, a),
    )
