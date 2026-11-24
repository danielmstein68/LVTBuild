"""Property tax under the current system and the split-rate reform.

All rates are per $1,000 of market value. A city's tax has up to these parts:

- `current_millage`: today's rate for the default class (the levies the reform splits).
- `class_millage`: today's rate for other property classes, where a state taxes
  classes differently (e.g. Colorado: commercial about 4x residential).
- `cap_pct` / `class_cap_pct`: an optional cap on the split levies as a % of
  value, by class (e.g. Indiana: 1% homesteads, 2% rentals, 3% other).
- `outside_cap_millage`: levies charged on top of any cap, kept uniform under the
  reform (e.g. Indiana school referendum levies).

The reform taxes land at `ratio` x the building rate within every class, keeping
today's differences between classes. One factor scales all classes so total
revenue, after caps, is unchanged (`revenue_neutral_factor`).
"""

from dataclasses import dataclass, field
from typing import Optional

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class TaxSystem:
    current_millage: float
    land_millage: float
    improvement_millage: float
    cap_pct: Optional[float] = None
    outside_cap_millage: float = 0.0
    class_millage: dict = field(default_factory=dict)
    class_cap_pct: dict = field(default_factory=dict)

    @property
    def ratio(self) -> float:
        return self.land_millage / self.improvement_millage

    def rates(self, tax_class=None) -> tuple[float, float, float, Optional[float]]:
        """(current, reform land, reform building, cap %) for one class."""
        cur = self.class_millage.get(tax_class, self.current_millage)
        scale = cur / self.current_millage if self.current_millage else 1.0
        cap = self.class_cap_pct.get(tax_class, self.cap_pct)
        return cur, self.land_millage * scale, self.improvement_millage * scale, cap


def property_tax(
    land_value,
    building_value,
    land_millage,
    improvement_millage,
    cap_pct=None,
    outside_cap_millage: float = 0.0,
):
    """Annual tax. Works on scalars or arrays (rates and caps may be arrays too;
    a NaN cap means no cap)."""
    split = (land_value * land_millage + building_value * improvement_millage) / 1000.0
    gross = land_value + building_value
    if cap_pct is not None:
        cap = gross * np.asarray(cap_pct, dtype="float64") / 100.0
        split = np.where(np.isnan(cap), split, np.minimum(split, cap))
        if np.ndim(split) == 0:
            split = float(split)
    return split + gross * outside_cap_millage / 1000.0


def current_tax(land_value, building_value, t: TaxSystem, tax_class=None):
    cur, _, _, cap = t.rates(tax_class)
    return property_tax(land_value, building_value, cur, cur, cap, t.outside_cap_millage)


def reform_tax(land_value, building_value, t: TaxSystem, tax_class=None):
    _, land, impr, cap = t.rates(tax_class)
    return property_tax(land_value, building_value, land, impr, cap, t.outside_cap_millage)


def taxes_by_class(land, building, t: TaxSystem, classes: Optional[pd.Series] = None):
    """Current and reform tax for many parcels, each at its own class's rates and cap.
    Returns two numpy arrays."""
    land = np.asarray(land, dtype="float64")
    building = np.asarray(building, dtype="float64")
    if classes is None:
        classes = pd.Series([None] * len(land))
    m, cap = _class_arrays(pd.Series(classes).reset_index(drop=True), t.current_millage,
                           t.class_millage, t.cap_pct, t.class_cap_pct)
    scale = m / t.current_millage if t.current_millage else np.ones_like(m)
    before = property_tax(land, building, m, m, cap, t.outside_cap_millage)
    after = property_tax(land, building, t.land_millage * scale, t.improvement_millage * scale,
                         cap, t.outside_cap_millage)
    return before, after


def _class_arrays(classes: pd.Series, current_millage, class_millage, cap_pct, class_cap_pct):
    cls = classes if classes is not None else pd.Series(index=[], dtype="object")
    m = cls.map(class_millage).astype("float64").fillna(current_millage).to_numpy()
    default_cap = np.nan if cap_pct is None else cap_pct
    cap = cls.map(class_cap_pct).astype("float64").fillna(default_cap).to_numpy()
    return m, cap


def revenue_neutral_factor(
    land: pd.Series,
    improvement: pd.Series,
    ratio: float,
    current_millage: float,
    tax_class: Optional[pd.Series] = None,
    class_millage: Optional[dict] = None,
    cap_pct: Optional[float] = None,
    class_cap_pct: Optional[dict] = None,
) -> float:
    """Factor f so that, with building rate f x m and land rate ratio x f x m in
    every class, total revenue after caps equals today's. Solved by bisection."""
    land = land.to_numpy(dtype="float64")
    impr = improvement.to_numpy(dtype="float64")
    if tax_class is None:
        tax_class = pd.Series([None] * len(land))
    m, cap = _class_arrays(tax_class.reset_index(drop=True), current_millage,
                           class_millage or {}, cap_pct, class_cap_pct or {})
    target = property_tax(land, impr, m, m, cap).sum()

    def revenue(f):
        return property_tax(land, impr, ratio * f * m, f * m, cap).sum()

    lo, hi = 0.0, 1.0
    while revenue(hi) < target and hi < 1e6:
        hi *= 2
    if revenue(hi) < target:
        raise ValueError("caps prevent a revenue-neutral split rate")
    for _ in range(100):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if revenue(mid) < target else (lo, mid)
    return (lo + hi) / 2


def revenue_neutral_rates(
    taxable_land: pd.Series,
    taxable_improvement: pd.Series,
    current_millage: float,
    ratio: float,
    **classes,
) -> tuple[float, float]:
    """Default-class land and building millage that keep revenue unchanged."""
    f = revenue_neutral_factor(taxable_land, taxable_improvement, ratio, current_millage, **classes)
    return ratio * f * current_millage, f * current_millage
