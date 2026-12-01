"""Backtest over time on a hand-built city.

Earlier roll (2019), rent 3,200 (otherwise the test_run_city city):
  A, B: vacant 10,000 sq ft MF lots, land 300,000. Mid-rise, 30 units:
        NOI 222.3 x 3,200 = 711,360; tax 20 x 8,400,000 / 1000 = 168,000;
        ROC 543,360 / 8,400,000 = 6.469% -> feasible, 0.47 pt over 6%: "barely".
  F:    same lot, land 1,000,000: tax 182,000, TDC 9,100,000,
        ROC 529,360 / 9,100,000 = 5.817% -> infeasible.
  C:    MF lot with a 1-unit, 400,000 building: underbuilt (1 < 0.5 x 30).
        Acquisition 700,000 (TDC 8,800,000); the old building is torn down, so tax
        is 168,000 as on A: ROC 543,360 / 8,800,000 = 6.175% -> "barely"; 29 net units.
  E:    SF zone -> not a candidate.
Today's roll: A built 2022 with 30 units; F built 2023 with 20 units; C rebuilt
  2024 as a 50-unit exempt project (left out); B unchanged.

  Q1: 2 market-rate projects, 50 units; 1 of 2 on a feasible parcel (30 of 50 units).
  Q2: candidates A, B, C, F; feasible A, B, C: built 1/3 (C's exempt rebuild is not
      market-rate, so C counts as not built); infeasible F: 1/1. Ratio 1/3.
  Q3: 7 years (2019-2025); feasible model units 30 + 30 + 29 = 89, built 30:
      100 x 30 / 89 / 7 = 4.815 units a year per 100 feasible units; all "barely".
"""

import pandas as pd
import pytest

from lvtbuild.config import parse_config
from lvtbuild.timetest import match_to_earlier, time_backtest

from test_run_city import BASE, COSTS, RAW_CONFIG, RULES

CONFIG = parse_config({**RAW_CONFIG, "market": {
    **RAW_CONFIG["market"], "rent_per_unit_month": {"value": 3_200, "source": "test"}}})


def roll(rows):
    df = pd.DataFrame(rows, columns=["parcel_id", "land_value", "improvement_value", "zone_code",
                                     "year_built", "existing_units", "is_exempt"])
    df["lot_area_sqft"] = 10_000.0
    df["is_condo"] = False
    df["is_exempt"] = df["is_exempt"].astype("boolean")
    df["zone_code"] = df["zone_code"].astype("string")
    df["existing_units"] = pd.array(df["existing_units"], dtype="Int64")
    return df


THEN = roll([
    ("A", 300_000, 0, "MF", pd.NA, pd.NA, False),
    ("B", 300_000, 0, "MF", pd.NA, pd.NA, False),
    ("C", 300_000, 400_000, "MF", 1950, 1, False),
    ("E", 300_000, 0, "SF", pd.NA, pd.NA, False),
    ("F", 1_000_000, 0, "MF", pd.NA, pd.NA, False),
])
NOW = roll([
    ("A", 300_000, 8_000_000, "MF", 2022, 30, False),
    ("B", 300_000, 0, "MF", pd.NA, pd.NA, False),
    ("C", 300_000, 9_000_000, "MF", 2024, 50, True),
    ("E", 300_000, 0, "SF", pd.NA, pd.NA, False),
    ("F", 1_000_000, 5_000_000, "MF", 2023, 20, False),
])


@pytest.fixture(scope="module")
def tt():
    return time_backtest(THEN, NOW, RULES, CONFIG, COSTS, start_year=2019, end_year=2025, base=BASE)


def test_earlier_run_is_as_hand_checked(tt):
    p = tt.parcels.set_index("parcel_id")
    assert p.loc["A", "roc_baseline"] == pytest.approx(543_360 / 8_400_000)
    assert p.loc["F", "roc_baseline"] == pytest.approx(529_360 / 9_100_000)
    assert p.loc["C", "roc_baseline"] == pytest.approx(543_360 / 8_800_000)
    assert list(p.loc[["A", "B", "C", "F"], "margin_band"]) == ["barely (0-1 pt)"] * 3 + ["infeasible"]
    assert tt.run.calibration.rent_source == "none"  # nothing built before 2019


def test_q1_where_building_came_from(tt):
    q = tt.q1
    assert (q["projects"], q["units"], q["matched"]) == (2, 50, 2)  # exempt C left out
    assert q["share_on_feasible"] == 0.5
    assert q["units_share_on_feasible"] == pytest.approx(0.6)
    assert q["share_on_candidates"] == 1.0


def test_q2_build_rates(tt):
    q = tt.q2
    assert (q["candidates"], q["feasible"]) == (4, 3)
    assert q["share_built_feasible"] == pytest.approx(1 / 3)
    assert q["share_built_infeasible"] == 1.0 and q["ratio"] == pytest.approx(1 / 3)


def test_q3_conversion_rates(tt):
    q = tt.q3
    assert q["all_feasible"]["units_per_year_per_100"] == pytest.approx(100 * 30 / 89 / 7)
    assert q["by_margin"]["barely (0-1 pt)"]["built"] == 1
    assert q["by_margin"]["infeasible"]["share_built"] == 1.0
    assert q["barely_vs_all"] == pytest.approx(1.0)
    assert q["by_site"]["vacant"]["parcels"] == 2
    assert (q["by_site"]["has a building"]["parcels"], q["by_site"]["has a building"]["built"]) == (1, 0)


def test_spatial_match_for_new_parcel_ids():
    import geopandas as gpd
    from shapely.geometry import box
    then = gpd.GeoDataFrame({"parcel_id": ["P1", "P2", "P3"]},
                            geometry=[box(0, 0, 10, 10), box(10, 0, 20, 10), box(30, 0, 40, 10)],
                            crs="EPSG:32616")
    # P1 and P2 merged into new parcel N1; P3 kept its ID.
    built = gpd.GeoDataFrame({"parcel_id": ["N1", "P3"], "project": ["N1", "P3"]},
                             geometry=[box(0, 0, 20, 10), box(30, 0, 40, 10)], crs="EPSG:32616")
    pairs = match_to_earlier(built, then).sort_values("then_index")
    assert list(pairs["then_index"]) == [0, 1, 2]
    assert list(pairs["matched_by"]) == ["spatial", "spatial", "parcel_id"]
    assert list(pairs["project"]) == ["N1", "N1", "P3"]


def test_too_few_projects_for_a_city_slope(tt):
    # 2 built projects on candidates (A, F) < 10: no slope reported
    assert tt.q3["built_projects_on_candidates"] == 2 and tt.q3["slope_fit"] is None
    assert tt.q1["under_construction_at_start"] == 0


def test_project_under_construction_at_start_is_set_aside():
    # A already carries 5,000,000 of its finished 8,000,000 building in 2019 (62.5% >= 50%)
    then = THEN.copy()
    then.loc[then["parcel_id"] == "A", "improvement_value"] = 5_000_000
    tt = time_backtest(then, NOW, RULES, CONFIG, COSTS, start_year=2019, end_year=2025, base=BASE)
    assert tt.q1["under_construction_at_start"] == 1
    assert (tt.q1["projects"], tt.q1["units"]) == (1, 20)          # only F counts
    assert "A" not in set(tt.parcels["parcel_id"])                 # A left out of the rates


def test_roll_from_earlier_values():
    from lvtbuild.timetest import roll_from_earlier_values
    vals = pd.DataFrame({"parcel_id": ["A", "B", "Z"], "land_value": [250_000, 280_000, 100],
                         "improvement_value": [0, 50_000, 0]})
    then, rep = roll_from_earlier_values(NOW, vals, start_year=2021)
    t = then.set_index("parcel_id")
    assert list(t.index) == ["A", "B"]                         # Z no longer exists
    assert (t.loc["A", "land_value"], t.loc["A", "improvement_value"]) == (250_000, 0)
    assert pd.isna(t.loc["A", "year_built"]) and pd.isna(t.loc["A", "existing_units"])  # built 2022
    assert t.loc["B", "improvement_value"] == 50_000
    assert rep == {"earlier_parcels": 3, "matched_today": 2, "earlier_ids_gone": 1,
                   "built_since_start": 1}


def test_start_year_zoning_cuts_window_at_rule_change():
    # Rules replaced in 2021: window 2019-2023 (2 years' construction lag). A (2022) and
    # F (2023) still count; 5 years: 100 x 30 / 89 / 5 = 6.742 per 100 feasible units.
    t = time_backtest(THEN, NOW, RULES, CONFIG, COSTS, start_year=2019, end_year=2025,
                      base=BASE, zoning_as_of=2019, rules_until=2021)
    assert t.end_year == 2023 and t.end_year_requested == 2025
    assert t.q1["projects"] == 2
    assert t.q3["all_feasible"]["units_per_year_per_100"] == pytest.approx(100 * 30 / 89 / 5)
    # A change in 2024 leaves the window as asked.
    t2 = time_backtest(THEN, NOW, RULES, CONFIG, COSTS, start_year=2019, end_year=2025,
                       base=BASE, zoning_as_of=2019, rules_until=2024)
    assert t2.end_year == 2025 and t2.end_year_requested is None


def test_start_year_zones_unknown_and_inferred_share():
    # F's zone (MF) rules "unknown": all MF parcels and projects leave the test.
    t = time_backtest(THEN, NOW, RULES, CONFIG, COSTS, start_year=2019, end_year=2025,
                      base=BASE, zoning_as_of=2019, zones_unknown=["MF"])
    assert t.q1["in_zones_unknown"] == 2 and t.q1["projects"] == 0
    # MF rules marked inferred: both matched projects (A 30, F 20 units) are in MF -> 100%.
    rules = RULES.assign(confidence=RULES["zone_code"].map({"MF": "inferred"}).astype("string"))
    t2 = time_backtest(THEN, NOW, rules, CONFIG, COSTS, start_year=2019, end_year=2025,
                       base=BASE, zoning_as_of=2019)
    assert t2.q1["units_share_in_inferred_rules"] == pytest.approx(1.0)
    with pytest.raises(ValueError):
        time_backtest(THEN, NOW, RULES, CONFIG, COSTS, start_year=2019, end_year=2025,
                      base=BASE, zones_unknown=["MF"])


def test_start_year_zoning_rejects_mixed_flags():
    with pytest.raises(ValueError):
        time_backtest(THEN, NOW, RULES, CONFIG, COSTS, start_year=2019, end_year=2025,
                      base=BASE, zoning_as_of=2019, zones_changed=["M*"])
    with pytest.raises(ValueError):
        time_backtest(THEN, NOW, RULES, CONFIG, COSTS, start_year=2019, end_year=2025,
                      base=BASE, zoning_as_of=2020)


def test_rezoned_zones_are_left_out():
    # Pretend MF was rezoned after 2019: A, B, C, F (all MF) and projects A, F leave the test
    tt = time_backtest(THEN, NOW, RULES, CONFIG, COSTS, start_year=2019, end_year=2025,
                       base=BASE, zones_changed=["M*"])
    assert tt.q1["in_rezoned_zones"] == 2 and tt.q1["projects"] == 0
    assert not tt.parcels["zone_code"].astype(str).str.startswith("M").any()
    assert tt.q2["candidates"] == 0
