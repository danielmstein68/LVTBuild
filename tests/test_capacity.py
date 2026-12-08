"""Developable capacity, hand-checked on a small screened table.

  A candidate, vacant lot: zoned 30, existing none        -> additional 30
  B candidate, 2 homes:     zoned 12, existing 2           -> additional 10
  C built near the limit, 20 units known: zoned 24         -> additional 4
  D built near the limit, units unknown (office): zoned 50 -> additional not counted
  E too small for any model building                       -> zoned 0
  F exempt (not developable); G in a zone without by-right apartments
Funnel: additional 44; on candidates 40; feasible today (A, 30 net); newly feasible (B, 10).
"""

import pandas as pd
import pytest

from lvtbuild.capacity import capacity_by_zone, parcel_capacity, summarize_capacity


def table():
    return pd.DataFrame({
        "parcel_id": list("ABCDEFG"),
        "exclude_reason": [pd.NA, pd.NA, "not_underbuilt", "not_underbuilt", "no_fit", "exempt",
                           "no_by_right_multifamily"],
        "capacity_units": [30, 12, 24, 50, pd.NA, pd.NA, pd.NA],
        "existing_units": [pd.NA, 2, 20, pd.NA, 1, pd.NA, 1],
        "zone_code": ["MF", "MF", "MF", "CX", "MF", "MF", "SF"],
        "feasible_baseline": [True, False, pd.NA, pd.NA, pd.NA, pd.NA, pd.NA],
        "units_baseline_net": [30, 10, pd.NA, pd.NA, pd.NA, pd.NA, pd.NA],
        "newly_feasible": [False, True, pd.NA, pd.NA, pd.NA, pd.NA, pd.NA],
        "units_net": [30, 10, pd.NA, pd.NA, pd.NA, pd.NA, pd.NA],
    })


def test_parcel_capacity():
    c = parcel_capacity(table()).set_index(table()["parcel_id"])
    assert list(c["capacity_group"]) == ["candidate", "candidate", "built_near_limit",
                                         "built_near_limit", "too_small", "not_developable",
                                         "outside_apartment_zones"]
    assert list(c["additional_units"]) == [30, 10, 4, 0, 0, 0, 0]
    assert c.loc["D", "units_unknown"] and not c.loc["C", "units_unknown"]


def test_summary_and_funnel():
    s = summarize_capacity(table())
    assert s["additional_units"] == 44
    assert s["groups"]["candidate"] == {"parcels": 2, "zoned_units": 42, "existing_units": 2,
                                        "additional_units": 40}
    assert s["near_limit_units_unknown"] == {"parcels": 1, "zoned_units": 50}
    assert s["funnel"] == pytest.approx({"additional capacity": 44,
                                         "on candidate (underbuilt) parcels": 40,
                                         "feasible today": 30,
                                         "newly feasible under the reform": 10})
    assert s["not_developable_parcels"] == {"exempt": 1}
    assert s["outside_apartment_zones_parcels"] == 1 and s["outside_top_zones"] == {"SF": 1}


def test_by_zone():
    z = capacity_by_zone(table()).set_index("zone_code")
    assert z.loc["MF", "parcels"] == 4 and z.loc["MF", "candidate_parcels"] == 2
    assert z.loc["MF", "additional_units"] == 44 and z.loc["CX", "additional_units"] == 0
    assert list(z.index) == ["MF", "CX"]


def test_small_homes_in_zones_without_apartments():
    """Zone LOW allows 3 homes a lot, no apartment buildings.
      H: house (1 home)                -> 2 more
      I: duplex (2 homes)              -> 1 more
      J: vacant lot (no building)      -> 3 more
      K: exempt church                 -> left out
      L: condo unit                    -> left out
      M: shop, homes unknown           -> left out (building, units unknown)
      N: triplex in zone SF (no limit) -> not counted
      O: house in apartment zone MF, lot too small for apartments (no_fit) -> 2 more
      P: house in MF that fits apartments (a candidate)                  -> not counted
    Total 8 more homes on 4 lots."""
    from lvtbuild.capacity import small_homes
    p = pd.DataFrame({
        "exclude_reason": ["no_by_right_multifamily"] * 7 + ["no_fit", pd.NA],
        "zone_code": ["LOW"] * 6 + ["SF", "MF", "MF"],
        "existing_units": [1, 2, pd.NA, pd.NA, 1, pd.NA, 3, 1, 1],
        "improvement_value": [200_000, 300_000, 0, 900_000, 150_000, 400_000, 350_000,
                              200_000, 200_000],
        "is_exempt": [False, False, False, True, False, False, False, False, False],
        "is_condo": [False, False, False, False, True, False, False, False, False],
    })
    rules = pd.DataFrame({"zone_code": ["LOW", "SF", "MF"],
                          "multifamily_allowed": ["no", "no", "by-right"],
                          "homes_per_lot_by_right": [3, None, 3]})
    s = small_homes(p, rules)
    assert (s["parcels"], s["additional_homes"]) == (4, 8.0)
    assert small_homes(p, rules.drop(columns="homes_per_lot_by_right"))["additional_homes"] == 0
