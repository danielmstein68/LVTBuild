"""Cap the headline by the split-rate evidence.

The uncapped extra units per year come from the conversion curve (conversion.py,
applied in run.run_city). The result is capped by the split-rate evidence:

    effect   = effect at 4:1 x (ratio - 1) / (4 - 1)        percentage points per decade
    cap      = effect / 100 x existing housing units / 10
    annual   = min(uncapped, cap)

When the city has no record of recent building, the curve's level can't be set and
the headline is not computed (annual is NaN).
"""

import math
from dataclasses import dataclass
from typing import Optional

from .assumptions import DEFAULT, Assumptions


@dataclass(frozen=True)
class UnitsPerYear:
    stock: float                # newly feasible units (descriptive; not the headline)
    uncapped: float
    cap: Optional[float]
    annual: float
    method: str = "conversion curve"   # conversion curve / no pace

    @property
    def cap_binds(self) -> Optional[bool]:
        if self.cap is None or math.isnan(self.uncapped):
            return None
        return self.uncapped > self.cap


def effect_pp_per_decade(ratio: float, a: Assumptions = DEFAULT) -> Optional[float]:
    """Evidence ceiling on extra housing growth for a given land:building ratio."""
    if a.split_rate_effect_pp_per_decade is None:
        return None
    scale = max(0.0, ratio - 1) / (a.split_rate_reference_ratio - 1)
    return a.split_rate_effect_pp_per_decade * scale


def units_per_year(uncapped: Optional[float], stock: float, housing_units: float,
                   ratio: float, a: Assumptions = DEFAULT) -> UnitsPerYear:
    if uncapped is None:
        nan = float("nan")
        return UnitsPerYear(stock, nan, None, nan, "no pace")
    effect = effect_pp_per_decade(ratio, a)
    if effect is None:
        return UnitsPerYear(stock, uncapped, None, uncapped)
    cap = effect / 100.0 * housing_units / 10.0
    return UnitsPerYear(stock, uncapped, cap, min(uncapped, cap))
