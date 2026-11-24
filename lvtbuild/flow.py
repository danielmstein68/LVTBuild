"""Turn the newly feasible stock into the headline: units per year.

    uncapped = newly feasible units / build-out years
    effect   = effect at 4:1 x (ratio - 1) / (4 - 1)        percentage points per decade
    cap      = effect / 100 x existing housing units / 10
    annual   = min(uncapped, cap)

The cap keeps any city from showing more extra building than split-rate cities
have seen (Banzhaf & Lavery; see `assumptions.py`). A ratio of 1:1 is no reform,
so its cap is zero.
"""

from dataclasses import dataclass
from typing import Optional

from .assumptions import DEFAULT, Assumptions


@dataclass(frozen=True)
class UnitsPerYear:
    stock: float
    uncapped: float
    cap: Optional[float]
    annual: float

    @property
    def cap_binds(self) -> Optional[bool]:
        return None if self.cap is None else self.uncapped > self.cap


def effect_pp_per_decade(ratio: float, a: Assumptions = DEFAULT) -> Optional[float]:
    """Evidence ceiling on extra housing growth for a given land:building ratio."""
    if a.split_rate_effect_pp_per_decade is None:
        return None
    scale = max(0.0, ratio - 1) / (a.split_rate_reference_ratio - 1)
    return a.split_rate_effect_pp_per_decade * scale


def units_per_year(stock: float, housing_units: float, ratio: float,
                   a: Assumptions = DEFAULT) -> UnitsPerYear:
    if a.build_out_years <= 0:
        raise ValueError("build_out_years must be positive")
    uncapped = stock / a.build_out_years
    effect = effect_pp_per_decade(ratio, a)
    if effect is None:
        return UnitsPerYear(stock, uncapped, None, uncapped)
    cap = effect / 100.0 * housing_units / 10.0
    return UnitsPerYear(stock, uncapped, cap, min(uncapped, cap))
