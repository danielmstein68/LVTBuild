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
