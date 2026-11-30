"""Saint Paul (Ramsey County) parcel flags for LVTBuild: Minnesota tax class, subsidy flag,
project id and property category. Used by model.ipynb.

Minnesota taxes market value x a class rate (Minn. Stat. 273.13). The Ramsey layer has no
class field, so the class comes from the land use, the homestead flag and the parcel's
class rate (TaxCapacity / EMVTotal, assessment 2026):
- residential_homestead: homestead (Y or partial P) residential parcels (class 1a)
- residential_single: non-homestead single-unit homes, condos, townhomes (class 4bb, 1.00%)
- apartment: 2+ unit rental, apartments, residential vacant land (4a/4b, 1.25%), the default
  class and the class of a new apartment building (uses current_millage)
- low_income_rental: rental housing whose class rate is below 1.2%, i.e. some or all units
  are class 4d(1) affordable (0.25%)
- cooperative: residential co-ops
- mixed_use: 'MIXED RESID/COMMERCIAL' (split 4a / 3a)
- commercial: every other taxable land use (3a commercial/industrial, railroad, utility)
"""

import numpy as np
import pandas as pd

RESIDENTIAL = (r"DWELLING|FAMILY|RESIDENCES|TOWNHOME|TWIN HOME|APART|APT|CO-OP|SHORT TERM RENTAL|ASSISTED LIVING|"
               r"RESIDENTIAL|RESID/|^CONDO$|CONDO GARAGE|CONDO STORAGE")
SINGLE_UNIT = (r"SINGLE FAMILY DWELLING|^CONDO$|CONDO GARAGE|CONDO STORAGE|TOWNHOME-INNER|"
               r"TOWNHOME - OUTER|TOWNHOME - TICO|TOWNHOME - DETACHED|TOWNHOME - GARAGE|TWIN HOME|"
               r"RESIDENTIAL, OTHER|SHORT TERM RENTAL")
RENTAL = r"TWO FAMILY|THREE FAMILY|APARTMENT|APT OR COMPLEX|TWO RESIDENCES|ACCESSORY UNIT"


def class_rate_pct(raw: pd.DataFrame) -> pd.Series:
    tc = pd.to_numeric(raw["TaxCapacity"], errors="coerce")
    emv = pd.to_numeric(raw["EMVTotal"], errors="coerce")
    return (tc / emv.where(emv > 0) * 100).astype("float64")


def tax_class(raw: pd.DataFrame) -> pd.Series:
    lu = raw["LandUseCodeDescription"].fillna("").str.upper().str.strip()
    hs = raw["HomesteadYN"].fillna("N").isin(["Y", "P"])
    cr = class_rate_pct(raw)
    res = lu.str.contains(RESIDENTIAL) & ~lu.str.contains("OFFICE|RETAIL")
    out = pd.Series("commercial", index=raw.index, dtype="object")
    out[res] = "apartment"
    out[res & lu.str.contains(SINGLE_UNIT)] = "residential_single"
    out[lu.str.contains("CO-OP")] = "cooperative"
    out[res & hs & ~lu.str.contains("VACANT")] = "residential_homestead"
    out[lu.str.contains(RENTAL) & ~hs & (cr < 1.2)] = "low_income_rental"
    out[lu.eq("MIXED RESID/COMMERCIAL")] = "mixed_use"
    return out.astype("string")


def is_subsidized(raw: pd.DataFrame) -> pd.Series:
    """Rental housing with class 4d(1) affordable units (class rate below 1.2%), or any
    parcel in a tax increment financing district (TIFDistrict filled)."""
    lu = raw["LandUseCodeDescription"].fillna("").str.upper()
    hs = raw["HomesteadYN"].fillna("N").isin(["Y", "P"])
    cr = class_rate_pct(raw)
    affordable = lu.str.contains(RENTAL) & ~hs & (cr < 1.2)
    tif = raw["TIFDistrict"].fillna("").str.strip().ne("")
    return (affordable | tif).astype("boolean")


def project_ids(raw: pd.DataFrame, units: pd.Series, year_built: pd.Series,
                min_units: int = 20, max_dist_m: float = 300.0) -> pd.Series:
    """One id per building that the assessor spread over several parcels: parcels with the
    same owner, year built and (repeated) unit count of at least `min_units`, within
    `max_dist_m` of the group's first parcel. Everything else keeps its own parcel id."""
    pid = raw["ParcelID"].astype("string").copy()
    pts = raw.geometry.to_crs(26915).representative_point()
    key = (raw["OwnerName"].fillna("").str.upper().str.strip() + "|" +
           year_built.astype("string").fillna("") + "|" + units.astype("string").fillna(""))
    ok = (units >= min_units).fillna(False) & year_built.notna() & raw["OwnerName"].notna()
    for _, idx in key[ok].groupby(key[ok]).groups.items():
        if len(idx) < 2:
            continue
        first = idx[0]
        near = [i for i in idx if pts[i].distance(pts[first]) <= max_dist_m]
        if len(near) > 1:
            pid[near] = "P-" + str(raw.loc[first, "ParcelID"])
    return pid


def measured_rates(raw: pd.DataFrame, classes: pd.Series) -> pd.DataFrame:
    """Median pay-2026 bill (TotalTax1, excl. special assessments) / EMVTotal1 per $1,000 by
    class, for taxable parcels with value and tax."""
    emv = pd.to_numeric(raw["EMVTotal1"], errors="coerce")
    tax = pd.to_numeric(raw["TotalTax1"], errors="coerce")
    ok = (emv > 0) & (tax > 0) & raw["TaxExemptYN"].ne("Y")
    r = tax[ok] / emv[ok] * 1000
    return r.groupby(classes[ok]).agg(n="size", median="median",
                                      p25=lambda s: s.quantile(.25),
                                      p75=lambda s: s.quantile(.75))
