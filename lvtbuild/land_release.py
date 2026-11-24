"""Land release channel, v1: descriptive facts only, no unit count.

A higher land tax raises the cost of holding vacant or underused land. There
is no empirical anchor for how fast squeezed owners sell or build, so v1
reports who is squeezed and by how much, separately from the cost channel.
"""

import pandas as pd

from .assumptions import DEFAULT, Assumptions
from .taxes import TaxSystem, taxes_by_class

HOUSING_VALUES = {"by-right", "conditional"}


def describe(parcels: pd.DataFrame, rules: pd.DataFrame, taxes: TaxSystem,
             a: Assumptions = DEFAULT) -> dict:
    """Vacant or underused, non-exempt parcels in zones that allow housing."""
    housing_zones = set(
        rules.loc[rules["multifamily_allowed"].str.lower().isin(HOUSING_VALUES), "zone_code"]
        .astype(str).str.strip()
    )
    if "is_exempt" in parcels:
        exempt = parcels["is_exempt"].fillna(False).astype(bool)
    else:
        exempt = pd.Series(False, index=parcels.index)
    land = parcels["land_value"]
    impr = parcels["improvement_value"]
    in_zone = parcels["zone_code"].astype("string").isin(housing_zones).fillna(False)
    underused = (land > 0) & (impr < a.max_improvement_to_land * land)
    sel = parcels[in_zone & underused & ~exempt]

    before, after = taxes_by_class(sel["land_value"], sel["improvement_value"], taxes,
                                   sel["tax_class"] if "tax_class" in sel else None)
    change = pd.Series(after - before, index=sel.index)
    pct_of_land = (change / sel["land_value"] * 100).where(sel["land_value"] > 0)
    rising = change > 0
    vacant = sel["improvement_value"] <= 0

    return {
        "parcels": int(len(sel)),
        "vacant": int(vacant.sum()),
        "tax_rises": int(rising.sum()),
        "median_tax_change": float(change.median()) if len(sel) else 0.0,
        "median_change_pct_of_land_value": float(pct_of_land[rising].median()) if rising.any() else 0.0,
        "lot_acres": float(sel["lot_area_sqft"].sum() / 43_560) if "lot_area_sqft" in sel else None,
    }
