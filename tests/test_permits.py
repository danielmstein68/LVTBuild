"""Met Council permits: matching to parcels and the permit-based project list.

Parcels in UTM 15N (metres), 100 m squares in a row along x:
  P1 x 0-100: a lot, plus C1, a condo unit drawn on the same footprint
  P2 x 100-200, P3 x 200-300 (P2 and P3 share project_id "PR")
  P4 x 300-400
Permits (points):
  a: inside P1/C1 (stacked) -> P1, the non-condo parcel; 2019, 60 units
  b: inside P2, 2020, 100 units; public funds "N"
  c: 10 m beyond P4's right edge -> nearest, P4; 2021, 40 units, 30 assisted
  d: 500 m away -> unmatched; 2021, 20 units
  e: inside P3, 2012 -> outside [2016, 2026)
  f: a remodel (RE) in P1 -> not new multifamily
  g: inside P4, "Saint Paul" -> another city
"""

import geopandas as gpd
import pandas as pd
import pytest
from shapely.geometry import Point, box

from lvtbuild.history import city_history, exclusions
from lvtbuild.permits import new_multifamily, tag_parcels


def parcels():
    rows = [
        ("P1", 0, False, pd.NA, 300_000, 0, 2023),
        ("C1", 0, True, pd.NA, 1_000, 200_000, 2023),
        ("P2", 100, False, "PR", 400_000, 9_000_000, 2022),
        ("P3", 200, False, "PR", 400_000, 9_000_000, 2022),
        ("P4", 300, False, pd.NA, 200_000, 50_000, 1950),
    ]
    df = gpd.GeoDataFrame(
        {"parcel_id": [r[0] for r in rows],
         "is_condo": pd.array([r[2] for r in rows], dtype="boolean"),
         "project_id": pd.array([r[3] for r in rows], dtype="string"),
         "land_value": [float(r[4]) for r in rows],
         "improvement_value": [float(r[5]) for r in rows],
         "year_built": [r[6] for r in rows],
         "existing_units": [pd.NA] * len(rows),
         "lot_area_sqft": [107_639.0, 107_639.0, 107_639.0, 107_639.0, 107_639.0],
         "zone_code": pd.array(["MF"] * len(rows), dtype="string"),
         "is_exempt": pd.array([False] * len(rows), dtype="boolean"),
         "is_subsidized": pd.array([False] * len(rows), dtype="boolean")},
        geometry=[box(r[1], 0, r[1] + 100, 100) for r in rows], crs=26915)
    return df


def permits():
    pts = [
        ("a", "Minneapolis", 2019, "MF5", "NU", 60, 0, "N", 50, 50),
        ("b", "Minneapolis", 2020, "MF5", "NU", 100, 0, "N", 150, 50),
        ("c", "Minneapolis", 2021, "MF5", "NU", 40, 30, None, 410, 50),
        ("d", "Minneapolis", 2021, "MF5", "NU", 20, 0, None, 900, 50),
        ("e", "Minneapolis", 2012, "MF5", "NU", 80, 0, None, 250, 50),
        ("f", "Minneapolis", 2020, "MF5", "RE", 0, 0, None, 50, 50),
        ("g", "St. Paul", 2020, "MF5", "NU", 30, 0, None, 350, 50),
    ]
    geo = gpd.GeoSeries([Point(p[8], p[9]) for p in pts], crs=26915).to_crs(4326)
    return pd.DataFrame({
        "NAME": [p[0] for p in pts], "CTU_NAME": [p[1] for p in pts],
        "YEAR": pd.array([p[2] for p in pts], dtype="Int64"),
        "HOUSING_TYPE": [p[3] for p in pts], "RES_PERMIT_TYPE": [p[4] for p in pts],
        "UNITS": [float(p[5]) for p in pts], "ASSISTED": [float(p[6]) for p in pts],
        "MEMORY_CARE": 0.0, "PUBLIC_FUNDS": [p[7] for p in pts],
        "ADDRESS": [p[0] + " St" for p in pts], "lon": geo.x.values, "lat": geo.y.values,
    })


@pytest.fixture(scope="module")
def tagged():
    return tag_parcels(parcels(), permits(), "Minneapolis", 2016, 2026)


def test_new_multifamily_filters_city_type_and_years():
    p = new_multifamily(permits(), "Minneapolis", 2016, 2026)
    assert sorted(p["NAME"]) == ["a", "b", "c", "d"]


def test_match_report(tagged):
    _, r = tagged
    assert r["permits"] == 4 and r["units"] == 220
    assert (r["matched_inside"], r["matched_nearest"], r["unmatched"]) == (2, 1, 1)
    assert r["unmatched_units"] == 20
    assert r["units_per_year"] == 22.0


def test_tags_go_to_the_right_parcels(tagged):
    t = tagged[0].set_index("parcel_id")
    assert t.loc["P1", "permit_units"] == 60      # not the stacked condo unit C1
    assert pd.isna(t.loc["C1", "permit_units"])
    assert t.loc["P2", "permit_units"] == 100 and t.loc["P2", "permit_year"] == 2020
    assert t.loc["P4", "permit_units"] == 40 and t.loc["P4", "permit_care_units"] == 30
    assert pd.isna(t.loc["P3", "permit_units"])   # e is outside the window


def test_permit_history(tagged):
    """Projects: P1 (60), PR = P2 + P3 (100, lot and values summed), P4 (40, 30
    assisted -> not housing). Market-rate: P1 + PR = 160 units -> 16 a year in a
    10-year window; largest 100."""
    h = city_history(tagged[0], 2026)
    assert h.source == "permits"
    assert h.left_out["not_housing"] == 1
    assert sorted(h.projects["existing_units"]) == [60, 100]
    assert h.built_per_year == 16.0
    assert h.max_project_units == 100
    pr = h.projects[h.projects["existing_units"] == 100].iloc[0]
    assert pr["lot_area_sqft"] == 2 * 107_639.0 and pr["land_value"] == 800_000


def test_window_limits_projects(tagged):
    """A 2026 run with a 6-year window (2020-2025) drops P1 (2019)."""
    h = city_history(tagged[0], 2026, window_years=6)
    assert sorted(h.projects["existing_units"]) == [100]


def test_public_funds_are_subsidized():
    p = permits()
    p.loc[p["NAME"] == "b", "PUBLIC_FUNDS"] = "Y"
    t, _ = tag_parcels(parcels(), p, "Minneapolis", 2016, 2026)
    h = city_history(t, 2026)
    assert h.left_out["subsidized"] == 1
    assert sorted(h.projects["existing_units"]) == [60]


def test_care_share_threshold():
    proj = pd.DataFrame({"existing_units": [40.0, 40.0], "permit_care_units": [19.0, 20.0]})
    assert list(exclusions(proj)["not_housing"]) == [False, True]


def test_assessed_to_cost_uses_only_finished_buildings(tagged):
    """P1 (assessor 2023 >= permit 2019) counts: 0 / 60 = 0 per unit is dropped by the
    improvement_value > 0 rule. PR (2022 >= 2020): 18,000,000 / 100 = 180,000 per unit.
    P4 is left out as assisted living, and its 1950 building would fail the finished
    check anyway. Cost per unit at the synthetic config: 800 / 0.82 x hard x 1.35."""
    from lvtbuild.run import assumptions_for, hard_cost, measure_assessed_to_cost
    from test_run_city import BASE, CONFIG, COSTS
    a = assumptions_for(CONFIG, BASE)
    h = city_history(tagged[0], 2026)
    ratio, n = measure_assessed_to_cost(h.projects, CONFIG, COSTS, a)
    cost = 800 / 0.82 * hard_cost(COSTS["wood frame"], "wood frame", CONFIG, a) * (1 + a.soft_cost_share)
    assert n == 1 and ratio == pytest.approx(180_000 / cost)


def test_assessed_to_cost_skips_old_building_on_permitted_lot():
    from lvtbuild.run import assumptions_for, measure_assessed_to_cost
    from test_run_city import BASE, CONFIG, COSTS
    proj = pd.DataFrame({"year_built": [1950], "permit_year": [2021],
                         "existing_units": [40.0], "improvement_value": [50_000.0]})
    assert measure_assessed_to_cost(proj, CONFIG, COSTS, assumptions_for(CONFIG, BASE)) == (None, 0)


def test_affordable_share_from_rate():
    """Class rates: 4a 1.25%, 4d 0.25%. All 4a -> 0; all 4d -> 1; 1.15% -> 10% 4d.
    Bills: full 20, affordable 4; 12 -> (20 - 12) / 16 = 0.5. Out-of-range rates clip."""
    from lvtbuild.history import affordable_share_from_rate
    got = affordable_share_from_rate([1.25, 0.25, 1.15, 1.40, 0.10], 1.25, 0.25)
    assert got == pytest.approx([0.0, 1.0, 0.1, 0.0, 1.0])
    assert affordable_share_from_rate([12.0], 20.0, 4.0) == pytest.approx([0.5])


def _with_shares(shares, subsidized=False):
    t, _ = tag_parcels(parcels(), permits(), "Minneapolis", 2016, 2026)
    t["affordable_share"] = [shares.get(pid) for pid in t["parcel_id"]]
    t["is_subsidized"] = pd.array([subsidized] * len(t), dtype="boolean")
    return t


def test_tif_flag_ignored_when_affordable_share_present():
    """Every parcel flagged is_subsidized (e.g. a TIF district), but none is 4d:
    P1 (60) and PR (100) still count as market-rate."""
    h = city_history(_with_shares({"P1": 0.0, "P2": 0.0, "P3": 0.0}, subsidized=True), 2026)
    assert sorted(h.projects["existing_units"]) == [60, 100]
    assert h.left_out["subsidized"] == 0


def test_mostly_affordable_project_is_subsidized():
    """P1 is 10% 4d -> market-rate. PR: P2 share 1.0, building value 9,000,000; P3 share
    0.0, 9,000,000 -> weighted share 0.5 -> at the 0.5 cut, income-restricted."""
    h = city_history(_with_shares({"P1": 0.1, "P2": 1.0, "P3": 0.0}), 2026)
    assert sorted(h.projects["existing_units"]) == [60]
    assert h.left_out["subsidized"] == 1


def test_value_weighting_of_project_share():
    """PR: P2 share 0.9, P3 share unknown -> only P2 weighs -> 0.9 -> restricted."""
    h = city_history(_with_shares({"P1": 0.0, "P2": 0.9}), 2026)
    assert sorted(h.projects["existing_units"]) == [60]
