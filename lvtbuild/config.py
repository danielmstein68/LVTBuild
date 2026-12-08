"""Per-city configuration: `cities/<city>/config.yaml`.

Every input value carries a source. Example:

    city: southbend
    name: South Bend, IN
    lvtshift_city: southbend
    year: 2026
    taxes:
      current_millage: {value: 49.4, source: "Indiana DLGF pay-2026 budget order"}
      outside_cap_millage: {value: 3.3, source: "..."}      # optional
      cap_pct: {value: 2.0, source: "Indiana circuit breaker, rental"}  # optional
      reform_ratio: {value: 4, source: "LVTShift cities/southbend model"}
      land_millage: {value: ..., source: ...}               # optional override
      improvement_millage: {value: ..., source: ...}        # optional override
      assessed_to_cost: {value: 0.6, source: "..."}         # optional; default: measured
      abatement_share: {value: 0.0, source: "..."}          # optional, default 0
      new_building_class: apartment                         # optional
      class_millage: {commercial: {value: 23.0, source: ...}}   # optional
      class_cap_pct: {homestead: {value: 1.0, source: ...}}     # optional
    market:
      rent_per_unit_month: {value: 1470, source: "..."}
      wage_index: {value: 1.008, source: "..."}
      union_factor: {value: 1.0, source: "..."}
      cap_rate: {value: 0.059, source: "..."}
      cost_index: {value: 0.904, source: "HUD 2024 walkup HCC ..."}            # optional;
      cost_index_elevator: {value: 0.909, source: "HUD 2024 elevator HCC ..."} # replace wage scaling
      fees_per_unit: {value: 4400, source: "SAC + park dedication ..."}  # optional, default 0
    housing_units: {value: 47000, source: "ACS ..."}
    cost_file: data/<area>/base_costs.csv   # optional: local hard costs per gross sq ft
                                            # (same columns as data/defaults/base_costs.csv);
                                            # set cost_index to 1 when the costs are local
    sliders:            # optional; defaults from assumptions.py
      theta: 0.5
      roc_threshold: 0.06
"""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

import yaml

from .zoning import REPO_ROOT


@dataclass(frozen=True)
class Sourced:
    value: float
    source: str


@dataclass(frozen=True)
class CityConfig:
    city: str
    name: str
    lvtshift_city: str
    year: int
    current_millage: Sourced
    reform_ratio: Sourced
    rent_per_unit_month: Sourced
    wage_index: Sourced
    cap_rate: Sourced
    housing_units: Sourced
    union_factor: Sourced = Sourced(1.0, "default: no prevailing wage")
    outside_cap_millage: Optional[Sourced] = None
    cap_pct: Optional[Sourced] = None
    land_millage: Optional[Sourced] = None
    improvement_millage: Optional[Sourced] = None
    assessed_to_cost: Optional[Sourced] = None  # None = measured from recent buildings
    abatement_share: Sourced = Sourced(0.0, "default: no abatement")
    cost_index: Optional[Sourced] = None
    cost_index_elevator: Optional[Sourced] = None
    fees_per_unit: Sourced = Sourced(0.0, "default: no development fees")
    """Development fees charged on each new unit (e.g. sewer availability charge, park
    dedication), added to development cost in both runs."""
    max_project_units: Optional[Sourced] = None  # None = the largest recent project
    rent_factor: Optional[Sourced] = None  # None = calibrated from recent projects
    conversion_slope: Optional[Sourced] = None     # the city's own, from a backtest over time
    conversion_slope_se: Optional[Sourced] = None
    new_building_class: Optional[str] = None
    cost_file: Optional[str] = None
    """Hard costs file relative to the repo (None = the national defaults)."""
    class_millage: dict = field(default_factory=dict)
    class_cap_pct: dict = field(default_factory=dict)
    sliders: dict = field(default_factory=dict)


REQUIRED = {
    "taxes": ("current_millage", "reform_ratio"),
    "market": ("rent_per_unit_month", "wage_index", "cap_rate"),
}
OPTIONAL = {
    "taxes": ("outside_cap_millage", "cap_pct", "land_millage", "improvement_millage",
              "assessed_to_cost", "abatement_share"),
    "market": ("union_factor", "cost_index", "cost_index_elevator", "rent_factor",
               "fees_per_unit"),
}
CLASS_MAPS = ("class_millage", "class_cap_pct")
ALLOWED_SLIDERS = {"theta", "responsiveness"}


def _sourced(raw, where: str, problems: list) -> Optional[Sourced]:
    if not isinstance(raw, dict) or "value" not in raw:
        problems.append(f"{where}: expected {{value, source}}")
        return None
    if not str(raw.get("source", "")).strip():
        problems.append(f"{where}: missing source")
    try:
        v = float(raw["value"])
    except (TypeError, ValueError):
        problems.append(f"{where}: value is not a number")
        return None
    if v < 0:
        problems.append(f"{where}: negative value")
    return Sourced(v, str(raw.get("source", "")))


def parse_config(data: dict) -> CityConfig:
    problems: list[str] = []
    for key in ("city", "name", "lvtshift_city", "year"):
        if key not in data:
            problems.append(f"missing {key}")

    vals: dict = {}
    for section in ("taxes", "market"):
        block = data.get(section) or {}
        for key in REQUIRED[section]:
            if key not in block:
                problems.append(f"{section}.{key} is required")
            else:
                vals[key] = _sourced(block[key], f"{section}.{key}", problems)
        for key in OPTIONAL[section]:
            if key in block and block[key] is not None:
                vals[key] = _sourced(block[key], f"{section}.{key}", problems)

    for key in ("conversion_slope", "conversion_slope_se"):
        if data.get(key) is not None:
            vals[key] = _sourced(data[key], key, problems)
    if ("conversion_slope" in vals) != ("conversion_slope_se" in vals):
        problems.append("conversion_slope and conversion_slope_se go together")

    if data.get("max_project_units") is not None:
        vals["max_project_units"] = _sourced(data["max_project_units"], "max_project_units", problems)

    if "housing_units" not in data:
        problems.append("housing_units is required")
    else:
        vals["housing_units"] = _sourced(data["housing_units"], "housing_units", problems)

    taxes_block = data.get("taxes") or {}
    for key in CLASS_MAPS:
        raw = taxes_block.get(key) or {}
        if not isinstance(raw, dict):
            problems.append(f"taxes.{key}: expected a mapping of class -> {{value, source}}")
            raw = {}
        vals[key] = {}
        for cls, item in raw.items():
            sv = _sourced(item, f"taxes.{key}.{cls}", problems)
            if sv is not None:
                vals[key][str(cls)] = sv.value
    if data.get("cost_file") is not None:
        cf = str(data["cost_file"])
        if not (REPO_ROOT / cf).is_file():
            problems.append(f"cost_file not found: {cf}")
        vals["cost_file"] = cf
    if taxes_block.get("new_building_class") is not None:
        vals["new_building_class"] = str(taxes_block["new_building_class"])
    for key in ("assessed_to_cost",):
        if key in vals and vals[key] and not 0 < vals[key].value <= 1.5:
            problems.append(f"taxes.{key} should be a ratio, e.g. 0.6")
    if "abatement_share" in vals and vals["abatement_share"] and not 0 <= vals["abatement_share"].value <= 1:
        problems.append("taxes.abatement_share should be between 0 and 1")

    if ("land_millage" in vals) != ("improvement_millage" in vals):
        problems.append("set both taxes.land_millage and taxes.improvement_millage, or neither")
    cr = vals.get("cap_rate")
    if cr and not 0 < cr.value < 0.25:
        problems.append("market.cap_rate should be a fraction, e.g. 0.059")

    sliders = data.get("sliders") or {}
    unknown = set(sliders) - ALLOWED_SLIDERS
    if unknown:
        problems.append(f"unknown sliders: {sorted(unknown)} (allowed: {sorted(ALLOWED_SLIDERS)})")

    if problems:
        raise ValueError("config failed validation:\n- " + "\n- ".join(problems))
    return CityConfig(
        city=data["city"], name=data["name"], lvtshift_city=data["lvtshift_city"],
        year=int(data["year"]), sliders=dict(sliders), **vals,
    )


def load_config(city: str) -> CityConfig:
    path = REPO_ROOT / "cities" / city / "config.yaml"
    with open(path, encoding="utf-8") as f:
        return parse_config(yaml.safe_load(f))
