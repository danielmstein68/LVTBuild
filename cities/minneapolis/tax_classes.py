"""Minnesota property tax classes for Minneapolis parcels (LVTBuild `tax_class`).

Classes come from the Hennepin County property type (PR_TYP_NM1) and the city assessor's
HOMESTEAD flag. Minnesota taxes market value x a class rate (Minn. Stat. 273.13), so the
effective rate on market value differs by class:
- residential_homestead (1a: 1.00% to $500k, 1.25% above, less the homestead exclusion)
- residential_single (4bb: non-homestead single-unit homes, condos, townhouses: 1.00% to $500k)
- apartment (4a/4b: 4+ units and non-homestead 2-3 units: 1.25%): the default class and the
  class of a new apartment building; no entry in `class_millage`, it uses `current_millage`
- commercial (3a commercial/industrial/utility/railroad: 1.50% first $150k, 2.00% above, plus the
  state general levy and fiscal disparities)
- low_income_rental (4d(1) affordable rental: 0.25%)
- cooperative (4b/4bb co-op housing)
"""

import numpy as np
import pandas as pd

RESIDENTIAL_SINGLE = {"RESIDENTIAL", "CONDOMINIUM", "CONDO GARAGE/MISCELLANEOUS", "TOWNHOUSE",
                      "RESIDENTIAL-ZERO LOT LINE"}
SMALL_MULTI = {"RESIDENTIAL-TWO UNIT", "TRIPLEX"}
COMMERCIAL_PREFIX = ("COMMERCIAL", "INDUSTRIAL", "LAND-COMMERCIAL", "LAND - INDUSTRIAL",
                     "LAND-INDUSTRIAL", "RAILROAD", "UTILITY")


def tax_class(county_type: pd.Series, homestead: pd.Series) -> pd.Series:
    t = county_type.fillna("").str.upper().str.strip()
    hs = homestead.fillna("N").str.upper().eq("Y")
    out = pd.Series("apartment", index=t.index, dtype="object")
    out[t.isin(RESIDENTIAL_SINGLE)] = "residential_single"
    out[(t.isin(RESIDENTIAL_SINGLE) | t.isin(SMALL_MULTI)) & hs] = "residential_homestead"
    out[t.str.startswith(COMMERCIAL_PREFIX)] = "commercial"
    out[t.eq("LOW INCOME RENTAL")] = "low_income_rental"
    out[t.eq("COOPERATIVE HOUSING")] = "cooperative"
    return out.astype("string")


def measured_rates(df: pd.DataFrame) -> pd.DataFrame:
    """Median observed TOT_NET_TAX / MKT_VAL_TOT per $1,000 by class (taxable, value > 0)."""
    ok = (df["MKT_VAL_TOT"] > 0) & (df["TOT_NET_TAX"] > 0)
    r = (df.loc[ok, "TOT_NET_TAX"] / df.loc[ok, "MKT_VAL_TOT"] * 1000)
    return r.groupby(df.loc[ok, "tax_class"]).agg(["count", "median",
                                                    lambda s: s.quantile(.25),
                                                    lambda s: s.quantile(.75)])
