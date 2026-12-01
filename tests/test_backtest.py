"""Backtest on the synthetic city, worked by hand.

Recent projects (2016-2025, 5+ units):
  G: zone MF, built 2020, 40 units. As a vacant lot it is parcel A again:
     baseline ROC 5.41% (not feasible); at low costs 6.66% (feasible); model 30 units.
  H: zone SF, built 2018, 12 units -> no by-right multifamily.
  I: built 2010 -> outside the window.
Recall: 2 projects, 52 units; 1/2 in a by-right zone; 1/2 fit; 0 feasible at base,
  1/2 at low cost; model/actual units 30/40 = 0.75.

Calibration (today's parcels): J is a vacant MF lot in a block group with rent
  index 1.5, clipped to 1.25 -> rent 3,500; NOI before tax 222.3 x 3,500 = 778,050;
  ROC (778,050 - 168,000) / 8,400,000 = 7.3% -> feasible, 30 units.
  A (rent 2,800) is not feasible. Feasible stock 30; built 52 / 10 = 5.2 a year;
  conversion 5.2 / 30 = 0.1733; implied build-out 5.77 years.
"""

import pandas as pd
import pytest

from lvtbuild.backtest import backtest

from test_run_city import BASE, CONFIG, COSTS, RULES, parcels


def city():
    df = parcels()
    extra = pd.DataFrame([
        dict(parcel_id="G", land_value=300_000, improvement_value=5_000_000, zone_code="MF",
             is_exempt=False, year_built=2020, existing_units=40),
        dict(parcel_id="H", land_value=300_000, improvement_value=1_000_000, zone_code="SF",
             is_exempt=False, year_built=2018, existing_units=12),
        dict(parcel_id="I", land_value=300_000, improvement_value=5_000_000, zone_code="MF",
             is_exempt=False, year_built=2010, existing_units=50),
        dict(parcel_id="J", land_value=300_000, improvement_value=0, zone_code="MF",
             is_exempt=False, year_built=pd.NA, existing_units=pd.NA),
    ])
    extra["lot_area_sqft"] = 10_000.0
    extra["is_condo"] = False
    df = pd.concat([df, extra], ignore_index=True)
    df["is_exempt"] = df["is_exempt"].astype("boolean")
    df["is_condo"] = df["is_condo"].astype("boolean")
    df["zone_code"] = df["zone_code"].astype("string")
    df["block_group"] = ["HI" if pid == "J" else "MID" for pid in df["parcel_id"]]
    return df


BG_RENTS = pd.Series({"LO": 1000, "MID": 1000, "HI": 1500})


@pytest.fixture(scope="module")
def result():
    return backtest(city(), RULES, CONFIG, COSTS, bg_rents=BG_RENTS, base=BASE)


def test_recall(result):
    r = result.recall
    assert r["projects"] == 2 and r["units"] == 52
    assert r["share_in_by_right_zone"] == 0.5
    assert r["share_fit"] == 0.5
    assert r["share_feasible"] == 0.0
    assert r["share_feasible_low_cost"] == 0.5
    assert r["median_model_to_actual_units"] == pytest.approx(0.75)


def test_calibration(result):
    c = result.calibration
    assert c["baseline_feasible_parcels"] == 1
    assert c["baseline_feasible_units"] == 30
    assert c["actual_units_per_year"] == pytest.approx(5.2)
    assert c["annual_conversion"] == pytest.approx(5.2 / 30)
    assert c["implied_build_out_years"] == pytest.approx(30 / 5.2)


def test_no_recent_projects_is_an_error():
    with pytest.raises(ValueError, match="no multifamily projects"):
        backtest(parcels(), RULES, CONFIG, COSTS, base=BASE)


def test_merge_projects_counts_a_building_once():
    from lvtbuild.backtest import merge_projects
    df = pd.DataFrame({
        "parcel_id": ["p1", "p2", "p3"], "project_id": ["X", "X", None],
        "land_value": [100.0, 200.0, 50.0], "improvement_value": [1_000.0, 2_000.0, 0.0],
        "lot_area_sqft": [5_000.0, 5_000.0, 1_000.0], "existing_units": [40, 40, 6],
        "zone_code": ["MF", "MF", "SF"], "year_built": [2020, 2020, 2019],
    })
    m = merge_projects(df)
    x = m.iloc[0]
    assert len(m) == 2
    assert (x["land_value"], x["lot_area_sqft"], x["existing_units"]) == (300.0, 10_000.0, 40)


def test_merge_projects_adds_units_held_on_separate_parcels():
    from lvtbuild.backtest import merge_projects
    df = pd.DataFrame({
        "parcel_id": ["p1", "p2"], "project_id": ["Y", "Y"],
        "land_value": [100.0, 100.0], "improvement_value": [1.0, 1.0],
        "lot_area_sqft": [1.0, 1.0], "existing_units": [31, 23],
        "zone_code": ["MF", "MF"], "year_built": [2020, 2020],
    })
    assert merge_projects(df).iloc[0]["existing_units"] == 54


def test_hotels_and_exempt_projects_left_out():
    df = city()
    df["property_category"] = pd.NA
    df.loc[df["parcel_id"] == "H", "property_category"] = "Hotel/Motel"
    df.loc[df["parcel_id"] == "G", "is_exempt"] = True
    with pytest.raises(ValueError, match="no market-rate"):
        backtest(df, RULES, CONFIG, COSTS, bg_rents=BG_RENTS, base=BASE)


def test_left_out_counts_reported(result):
    assert result.recall["left_out"] == {"not_housing": 0, "exempt": 0, "subsidized": 0,
                                         "no_unit_count": 0}
    assert result.recall["roc_baseline"]["max"] == pytest.approx(454_440 / 8_400_000)


def test_assessed_to_cost_measured_from_recent_buildings():
    """Recent market-rate buildings: G (2020) 5,000,000 / 40 = 125,000 per unit and
    H (2018) 1,000,000 / 12 = 83,333; median 104,167. I (2010) is outside the window.
    Reference cost per unit: 800 / 0.82 x 200 x 1.35 = 263,415. Ratio 0.3955."""
    from lvtbuild.history import city_history
    from lvtbuild.run import measure_assessed_to_cost
    projects = city_history(city(), 2026).projects
    ratio, n = measure_assessed_to_cost(projects, CONFIG, COSTS, BASE)
    assert n == 2
    assert ratio == pytest.approx(((125_000 + 1_000_000 / 12) / 2) / (800 / 0.82 * 200 * 1.35))


def test_city_history_counts_and_largest_project():
    """Market-rate projects 2016-2025: G (40 units, 2020) and H (12, 2018); I (2010) is
    outside the window. Built per year (40 + 12) / 10 = 5.2; largest project 40."""
    from lvtbuild.history import city_history
    h = city_history(city(), 2026)
    assert h.built_per_year == pytest.approx(5.2)
    assert h.max_project_units == 40
    assert h.left_out == {"not_housing": 0, "exempt": 0, "subsidized": 0, "no_unit_count": 0}


def test_estimated_unit_share():
    """G's 40 units are estimates, H's 12 counted: 40 / 52 of recent units estimated."""
    from lvtbuild.history import city_history
    df = city()
    assert city_history(df, 2026).estimated_unit_share is None
    df["units_estimated"] = (df["parcel_id"] == "G").astype("boolean")
    assert city_history(df, 2026).estimated_unit_share == pytest.approx(40 / 52)


def test_units_from_floor_area():
    """Gross area per unit 800 / 0.82 = 975.6 sq ft: 30,000 -> 30 (30.75 rounded down);
    500 -> 1 (at least one); 0 or missing -> unknown."""
    from lvtbuild.parcels import units_from_floor_area
    u = units_from_floor_area([30_000, 500, 0, None])
    assert list(u[:2]) == [30, 1] and u[2:].isna().all()


def test_exempt_project_without_units_counted_separately():
    from lvtbuild.history import city_history
    df = city()
    extra = df[df["parcel_id"] == "G"].copy()
    extra["parcel_id"] = "K"
    extra["existing_units"] = pd.NA
    extra["is_exempt"] = True
    h = city_history(pd.concat([df, extra], ignore_index=True), 2026)
    assert h.left_out["exempt"] == 0 and h.left_out["no_unit_count"] == 1


def test_config_overrides_largest_project():
    import copy
    from lvtbuild.config import parse_config
    from lvtbuild.run import assumptions_for, calibrate
    import test_run_city as T
    d = copy.deepcopy(T.RAW_CONFIG)
    d["max_project_units"] = {"value": 25, "source": "test"}
    c = parse_config(d)
    cal = calibrate(city(), c, COSTS, assumptions_for(c, BASE))
    assert (cal.max_project_units, cal.max_project_source) == (25, "config")
    cal2 = calibrate(city(), CONFIG, COSTS, assumptions_for(CONFIG, BASE))
    assert (cal2.max_project_units, cal2.max_project_source) == (40, "measured")
