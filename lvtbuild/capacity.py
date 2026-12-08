"""Developable capacity: how many homes zoning allows, beyond what's built.

One of the three things LVTBuild reports for each city, alongside feasibility and
the change from the tax shift. Measured with the same zoning rules and building
prototypes the cost channel uses (`lvtbuild.screen`), so capacity, feasibility and
the reform's effect describe the same buildings:

- zoned capacity: the most units any prototype fits on the parcel within its zone's
  limits (`capacity_units`; 0 where the lot is too small for any of them);
- existing: units on the parcel today (unknown = none, e.g. commercial buildings);
- additional: zoned capacity less existing, never below zero. On parcels built close to
  the limit (the screen's "not underbuilt") whose units are unknown, usually commercial
  buildings worth more than their land, additional capacity isn't counted: they're
  reported by count and zoned units only, since zero homes there doesn't mean room to build.

Zones that allow apartment buildings by right are sized with the prototypes. Where a
zone allows a few homes per lot (rules column `homes_per_lot_by_right`, e.g.
Minneapolis's urban neighborhood districts: up to three), lots that can't take an
apartment building (the zone doesn't allow one, or none fits the lot) are sized
separately as small-home capacity: that many homes less those on the lot, on lots that
aren't exempt or condo units. Other zones are counted, not sized.

The funnel ties capacity to the other two outputs: additional capacity -> on
candidate (underbuilt) parcels -> feasible today -> newly feasible under the reform.
"""

from __future__ import annotations

import pandas as pd

NOT_DEVELOPABLE = ("exempt", "subsidized", "not_housing", "condo", "recent_construction",
                   "no_lot_area", "no_land_value")
"""Screen reasons that put a parcel in an apartment zone outside developable capacity:
public or exempt land, income-restricted housing, hotels and care homes, condo units,
buildings under 15 years old, and parcels the data can't size or price."""
OUTSIDE = ("no_zone", "zone_not_in_rules", "no_by_right_multifamily")


def _num(s) -> pd.Series:
    return pd.to_numeric(s, errors="coerce")


def parcel_capacity(parcels: pd.DataFrame) -> pd.DataFrame:
    """Per parcel: `capacity_group` (candidate / built_near_limit / too_small /
    not_developable / outside_apartment_zones), `zoned_units`, `existing`,
    `additional_units` (zeros outside developable parcels). `parcels` is a screened
    or run table (has `exclude_reason`, `capacity_units`)."""
    reason = parcels["exclude_reason"].astype("string")
    group = pd.Series("candidate", index=parcels.index, dtype="object")
    group[reason.eq("not_underbuilt").fillna(False).to_numpy()] = "built_near_limit"
    group[reason.eq("no_fit").fillna(False).to_numpy()] = "too_small"
    group[reason.isin(NOT_DEVELOPABLE).fillna(False).to_numpy()] = "not_developable"
    group[reason.isin(OUTSIDE).fillna(False).to_numpy()] = "outside_apartment_zones"
    developable = group.isin(["candidate", "built_near_limit", "too_small"])
    zoned = _num(parcels["capacity_units"]).fillna(0).where(developable, 0.0)
    units = _num(parcels.get("existing_units", pd.Series(pd.NA, index=parcels.index)))
    existing = units.fillna(0).where(developable, 0.0)
    additional = (zoned - existing).clip(lower=0)
    unknown_built = group.eq("built_near_limit") & units.isna()
    additional[unknown_built] = 0.0
    return pd.DataFrame({"capacity_group": group, "zoned_units": zoned, "existing": existing,
                         "additional_units": additional, "units_unknown": unknown_built},
                        index=parcels.index)


def small_homes(parcels: pd.DataFrame, rules: pd.DataFrame) -> dict:
    """Homes allowed by right on lots that can't take an apartment building (the zone
    doesn't allow one, or no prototype fits the lot), from the rules'
    `homes_per_lot_by_right`: per lot, that many less the homes on it today,
    never below zero. Exempt parcels, condo units and lots whose homes are unknown but
    hold a building (usually commercial) are left out."""
    if rules is None or "homes_per_lot_by_right" not in rules:
        return {"zones": 0, "parcels": 0, "additional_homes": 0.0}
    per = pd.to_numeric(rules.set_index(rules["zone_code"].astype(str).str.strip())
                        ["homes_per_lot_by_right"], errors="coerce").dropna()
    if per.empty:
        return {"zones": 0, "parcels": 0, "additional_homes": 0.0}
    reason = parcels["exclude_reason"].astype("string")
    zone = parcels["zone_code"].astype("string").str.strip()
    allowed = zone.map(per)
    flag = lambda c: (parcels[c].astype("boolean").fillna(False).astype(bool)
                      if c in parcels else pd.Series(False, index=parcels.index))
    units = _num(parcels.get("existing_units", pd.Series(pd.NA, index=parcels.index)))
    built = _num(parcels.get("improvement_value", pd.Series(0, index=parcels.index))).fillna(0) > 0
    ok = (reason.isin(["no_by_right_multifamily", "no_fit"]).fillna(False) & allowed.notna()
          & ~flag("is_exempt") & ~flag("is_condo") & ~(units.isna() & built))
    add = (allowed - units.fillna(0)).clip(lower=0).where(ok, 0.0)
    return {"zones": int(per.size), "parcels": int(ok.sum()),
            "additional_homes": float(add.sum()),
            "by_zone": {str(k): float(v) for k, v in add[ok].groupby(zone[ok]).sum()
                        .sort_values(ascending=False).head(5).items()}}


def summarize_capacity(parcels: pd.DataFrame) -> dict:
    """City totals and the funnel from additional capacity to the reform's newly feasible
    units. `parcels` is `CityResult.parcels` (the funnel's later steps need its
    feasibility columns; they are left out when absent)."""
    c = parcel_capacity(parcels)
    g = c["capacity_group"]
    groups = {k: {"parcels": int((g == k).sum()),
                  "zoned_units": float(c.loc[g == k, "zoned_units"].sum()),
                  "existing_units": float(c.loc[g == k, "existing"].sum()),
                  "additional_units": float(c.loc[g == k, "additional_units"].sum())}
              for k in ("candidate", "built_near_limit", "too_small")}
    out = {
        "groups": groups,
        "zoned_units": float(c["zoned_units"].sum()),
        "existing_units": float(c["existing"].sum()),
        "additional_units": float(c["additional_units"].sum()),
        "not_developable_parcels": {str(k): int(v) for k, v in parcels.loc[g == "not_developable",
                                    "exclude_reason"].value_counts().items()},
        "near_limit_units_unknown": {"parcels": int(c["units_unknown"].sum()),
                                     "zoned_units": float(c.loc[c["units_unknown"], "zoned_units"].sum())},
        "outside_apartment_zones_parcels": int((g == "outside_apartment_zones").sum()),
        "outside_top_zones": {str(k): int(v) for k, v in parcels.loc[
            g == "outside_apartment_zones", "zone_code"].astype("string").fillna("<none>")
            .value_counts().head(5).items()},
    }
    funnel = {"additional capacity": out["additional_units"],
              "on candidate (underbuilt) parcels": groups["candidate"]["additional_units"]}
    if "feasible_baseline" in parcels and "units_baseline_net" in parcels:
        f = parcels["feasible_baseline"].astype("boolean").fillna(False).astype(bool)
        funnel["feasible today"] = float(_num(parcels.loc[f, "units_baseline_net"]).sum())
    if "newly_feasible" in parcels and "units_net" in parcels:
        n = parcels["newly_feasible"].astype("boolean").fillna(False).astype(bool)
        funnel["newly feasible under the reform"] = float(_num(parcels.loc[n, "units_net"]).sum())
    out["funnel"] = funnel
    return out


def capacity_by_zone(parcels: pd.DataFrame) -> pd.DataFrame:
    """Developable parcels by zone: parcels, zoned, existing and additional units,
    largest additional capacity first."""
    c = parcel_capacity(parcels)
    dev = c["capacity_group"].isin(["candidate", "built_near_limit", "too_small"])
    t = c[dev].assign(zone_code=parcels.loc[dev, "zone_code"].astype("string"),
                      candidate=c.loc[dev, "capacity_group"].eq("candidate"))
    by = t.groupby("zone_code").agg(parcels=("zoned_units", "size"),
                                    candidate_parcels=("candidate", "sum"),
                                    zoned_units=("zoned_units", "sum"),
                                    existing_units=("existing", "sum"),
                                    additional_units=("additional_units", "sum"))
    return by.sort_values("additional_units", ascending=False).reset_index()
