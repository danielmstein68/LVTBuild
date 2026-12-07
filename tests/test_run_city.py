"""End to end on a six-parcel synthetic city, with the answer worked out by hand.

Parcel A, a vacant 10,000 sq ft lot in zone MF (60 ft, 60% coverage):
  fit: mid-rise, footprint 6,000, gross 30,000, units 30
  hard 200/sf -> 6,000,000; soft 35% -> 2,100,000; building value 8,100,000
  NOI before tax = 2,800 x 30 x 12 x 0.95 x 0.65 = 622,440

  Baseline: tax 20 x (300,000 + 8,100,000) / 1000 = 168,000
            TDC 8,400,000 -> ROC 454,440 / 8,400,000 = 5.41% (below 6%)
  Reform:   tax 60 x 300,000/1000 + 10 x 8,100,000/1000 = 99,000
            lot's tax change 300,000 x (60 - 20)/1000 = +12,000
            price 300,000 - 0.5 x 12,000 / 0.06 = 200,000; TDC 8,300,000
            ROC 523,440 / 8,300,000 = 6.31% -> newly feasible

  Low cost (170/sf): baseline ROC 6.66%, already feasible -> not newly feasible.
  High cost (230/sf): reform ROC 5.37%, still below 6% -> not newly feasible.
"""

import pandas as pd
import pytest

from lvtbuild.assumptions import Assumptions
from lvtbuild.config import parse_config
from lvtbuild.run import run_city

RULES = pd.DataFrame([
    {"zone_code": "MF", "multifamily_allowed": "by-right", "max_height_ft": 60,
     "max_lot_coverage_pct": 60},
    {"zone_code": "SF", "multifamily_allowed": "no"},
])


def S(v):
    return {"value": v, "source": "hand-built test"}


RAW_CONFIG = {
    "city": "testville", "name": "Testville", "lvtshift_city": "testville", "year": 2026,
    "taxes": {"current_millage": S(20), "reform_ratio": S(4),
              "land_millage": S(60), "improvement_millage": S(10),
              "assessed_to_cost": S(1.0)},
    "market": {"rent_per_unit_month": S(2_800), "wage_index": S(1.0), "cap_rate": S(0.06)},
    "housing_units": S(1_000),
    "sliders": {"theta": 0.5},
}
CONFIG = parse_config(RAW_CONFIG)

COSTS = {"wood walk-up": 200, "wood frame": 200, "wood over concrete podium": 300, "concrete": 400}

# The worked numbers above use 35% operating costs and no other income; pin them
# so the arithmetic stays checkable as the shipped defaults change.
BASE = Assumptions(opex_share=0.35, other_income_share=0.0, roc_spread=0.0,
                   conversion_slope=0.31,  # threshold = cap rate 6% + 0 spread
                   max_improvement_to_land=1.0)  # hand checks: D (400k on 300k land) is built up


def parcels():
    rows = [
        ("A", 300_000, 0, "MF", False),        # vacant, candidate
        ("B", 300_000, 0, "SF", False),        # no multifamily
        ("C", 300_000, 0, "MF", True),         # exempt
        ("D", 300_000, 400_000, "MF", False),  # built up
        ("E", 300_000, 0, None, False),        # no zone
        ("F", 300_000, 0, "XX", False),        # zone without rules
    ]
    df = pd.DataFrame(rows, columns=["parcel_id", "land_value", "improvement_value", "zone_code", "is_exempt"])
    df["lot_area_sqft"] = 10_000.0
    df["year_built"] = pd.NA
    df["existing_units"] = pd.NA
    df["is_condo"] = False
    df["is_exempt"] = df["is_exempt"].astype("boolean")
    df["zone_code"] = df["zone_code"].astype("string")
    return df


@pytest.fixture(scope="module")
def result():
    return run_city(parcels(), RULES, CONFIG, COSTS, base=BASE)


def test_screen_counts(result):
    c = result.screen_counts
    assert c["candidate"] == 1
    for reason in ("no_by_right_multifamily", "exempt", "not_underbuilt", "no_zone", "zone_not_in_rules"):
        assert c[reason] == 1


def test_hand_checked_returns(result):
    a = result.parcels.set_index("parcel_id").loc["A"]
    assert a["roc_baseline"] == pytest.approx(454_440 / 8_400_000)
    assert a["roc_policy"] == pytest.approx(523_440 / 8_300_000)
    assert a["newly_feasible"]
    assert not a["newly_feasible_low_cost"] and not a["newly_feasible_high_cost"]


def test_no_recent_building_means_no_headline(result):
    import math
    assert result.stock == {"low": 0.0, "base": 30.0, "high": 0.0}
    base = result.units_per_year["base"]
    assert base.method == "no pace" and math.isnan(base.annual)
    # rates 60:10 = 6:1 -> 5 x 5 / 3 = 8.33 pp; cap = 0.0833 x 1,000 / 10 = 8.33 (not yet applied)
    assert result.calibration.conversion_level is None


def test_units_per_year_from_the_conversion_curve():
    """With G (40 units, 2020) on record: 40 / 10 years = 4 units built a year.
    A is the only candidate: 30 units both ways; margins (points over 6%):
      today  454,440 / 8,400,000 = 5.41% -> -0.59
      reform 523,440 / 8,300,000 = 6.3065% -> +0.30651
    Level: 30 x exp(level - 0.31 x 0.59) = 4, so today's rate adds up to the pace.
    Reform: 30 x exp(level + 0.31 x 0.30651) = 4 x exp(0.31 x 0.89651) = 4 x 1.32037 = 5.2815
    Extra 1.2815 a year; cap 8.33 does not bind."""
    import math
    r = run_city(with_recent_project(), RULES, CONFIG, COSTS, base=BASE)
    cal = r.calibration
    assert cal.built_per_year == pytest.approx(4)
    assert cal.conversion_slope == pytest.approx(0.31) and cal.conversion_weight_own == 0
    # A is vacant with 30 model units on land worth $300,000 / 10,000 sq ft = $30 a foot:
    # site offset = vacant term + size term x ln 30 + land term x ln 30, which the level
    # absorbs (one candidate, so the headline doesn't depend on it).
    offset = (BASE.conversion_vacant + BASE.conversion_log_size * math.log(30)
              + BASE.conversion_log_land_psf * math.log(30))
    assert cal.conversion_level == pytest.approx(math.log(4 / 30) + 0.31 * 0.59 - offset)
    base = r.units_per_year["base"]
    assert base.uncapped == pytest.approx(4 * (math.exp(0.31 * (0.59 + 0.306506)) - 1), rel=1e-4)
    assert base.annual == pytest.approx(1.2815, abs=1e-3) and not base.cap_binds
    a = r.parcels.set_index("parcel_id").loc["A"]
    assert a["units_per_year_today"] == pytest.approx(4)
    assert a["extra_units_per_year"] == pytest.approx(base.uncapped)


def test_responsiveness_slider_scales_the_slope():
    import math
    raw = {**RAW_CONFIG, "sliders": {"theta": 0.5, "responsiveness": 2.0}}
    r = run_city(with_recent_project(), RULES, parse_config(raw), COSTS, base=BASE)
    assert r.calibration.conversion_slope == pytest.approx(0.62)
    assert r.units_per_year["base"].uncapped == pytest.approx(
        4 * (math.exp(0.62 * (0.59 + 0.306506)) - 1), rel=1e-4)


def test_city_own_slope_is_blended():
    # own 0.7 (se 0.15), shared 0.31, between-city sd 0.15: weight 0.0225 / 0.045 = 0.5
    import dataclasses
    raw = {**RAW_CONFIG, "conversion_slope": S(0.7), "conversion_slope_se": S(0.15)}
    base = dataclasses.replace(BASE, conversion_slope_between_city_sd=0.15)
    r = run_city(with_recent_project(), RULES, parse_config(raw), COSTS, base=base)
    assert r.calibration.conversion_weight_own == pytest.approx(0.5)
    assert r.calibration.conversion_slope == pytest.approx(0.505)


def test_land_release(result):
    lr = result.land_release
    # Only A is underused, non-exempt and in a housing zone; tax 6,000 -> 18,000
    assert lr["parcels"] == 1 and lr["vacant"] == 1 and lr["tax_rises"] == 1
    assert lr["median_tax_change"] == pytest.approx(12_000)
    assert lr["median_change_pct_of_land_value"] == pytest.approx(4.0)


def test_reproducible():
    r1 = run_city(parcels(), RULES, CONFIG, COSTS, base=BASE)
    r2 = run_city(parcels(), RULES, CONFIG, COSTS, base=BASE)
    pd.testing.assert_frame_equal(r1.parcels, r2.parcels)


def test_outputs_written(result, tmp_path):
    from lvtbuild.report import write_outputs
    write_outputs(result, CONFIG, tmp_path)
    for name in ("results.csv", "summary.md", "units_per_year.png",
                 "units_by_category.png", "units_by_zone.png"):
        assert (tmp_path / name).exists()
    summary = (tmp_path / "summary.md").read_text(encoding="utf-8")
    assert "Headline not computed" in summary  # no recent building in this city
    r = run_city(with_recent_project(), RULES, CONFIG, COSTS, base=BASE)
    write_outputs(r, CONFIG, tmp_path)
    summary = (tmp_path / "summary.md").read_text(encoding="utf-8")
    assert "about 1 extra units per year" in summary
    assert "Evidence ceiling: 8 units/year (does not bind)" in summary


def test_best_option_maximizes_value_among_feasible():
    from types import SimpleNamespace as NS
    from lvtbuild.run import best_option
    # small: 7% on 1M -> value 70k / 0.06 - 1M = 166,667
    # big:   6.5% on 10M -> value 650k / 0.06 - 10M = 833,333  (lower return, more profit)
    small = ("small", NS(roc_baseline=0.07, tdc_baseline=1_000_000))
    big = ("big", NS(roc_baseline=0.065, tdc_baseline=10_000_000))
    assert best_option([small, big], "baseline", 0.06)[0] == "big"
    # nothing clears 8%: report the best return
    assert best_option([small, big], "baseline", 0.08)[0] == "small"


def test_net_units():
    from lvtbuild.run import _net
    assert _net(30, 5) == 25
    assert _net(30, pd.NA) == 30
    assert _net(3, 5) == 0


# --- Rent level calibrated from recent building ------------------------------
# G is a 40-unit project built in 2020 on a lot like A. Re-run as a vacant lot it
# fits the same options as A (the 40-unit size cap doesn't bind). Today, per option:
#   mid-rise 30 units: NOI 222.3 x rent = 0.06 x 8,400,000 + 168,000 -> rent 3,022.94
#   walk-up 18 units:  NOI 133.38 x rent = 0.06 x 5,160,000 + 103,200 -> rent 3,094.92
#   low-rise 12 units: NOI 88.92 x rent = 0.06 x 3,540,000 + 70,800  -> rent 3,184.88
# The cheapest is the mid-rise: factor 3,022.94 / 2,800 = 1.07962, rounded up to 1.080.

def with_recent_project():
    df = parcels()
    g = pd.DataFrame([{"parcel_id": "G", "land_value": 300_000, "improvement_value": 4_000_000,
                       "zone_code": "MF", "is_exempt": False, "lot_area_sqft": 10_000.0,
                       "year_built": 2020, "existing_units": 40, "is_condo": False}])
    df = pd.concat([df, g], ignore_index=True)
    df["is_exempt"] = df["is_exempt"].astype("boolean")
    df["zone_code"] = df["zone_code"].astype("string")
    return df


def test_rent_level_calibrated_so_recent_project_just_pencils():
    import dataclasses
    base = dataclasses.replace(BASE, rent_calibration_min_projects=1)
    r = run_city(with_recent_project(), RULES, CONFIG, COSTS, base=base)
    cal = r.calibration
    assert (cal.rent_factor, cal.rent_source, cal.rent_projects) == (1.080, "measured", 1)
    a = r.parcels.set_index("parcel_id").loc["A"]
    assert a["rent_per_unit_month"] == pytest.approx(3_024)
    # (222.3 x 3,024 - 168,000) / 8,400,000 = 6.003%: A now pencils today
    assert a["roc_baseline"] == pytest.approx(0.060028, abs=1e-6)
    assert a["feasible_baseline"] and not a["newly_feasible"]


def test_rent_level_needs_enough_projects_or_config():
    r = run_city(with_recent_project(), RULES, CONFIG, COSTS, base=BASE)  # 1 < 5 projects
    assert (r.calibration.rent_factor, r.calibration.rent_source) == (1.0, "none")
    raw = {**RAW_CONFIG, "market": {**RAW_CONFIG["market"], "rent_factor": S(1.2)}}
    r = run_city(with_recent_project(), RULES, parse_config(raw), COSTS, base=BASE)
    assert (r.calibration.rent_factor, r.calibration.rent_source) == (1.2, "config")
    assert r.parcels.set_index("parcel_id").loc["A", "rent_per_unit_month"] == pytest.approx(3_360)


def test_slope_uncertainty_cases():
    """Shared slope 0.31 +/- 0.20 (no city estimate): slopes 0.11 and 0.51 at base costs,
    level re-set each time so today's rate is still 4 a year:
      extra = 4 x (exp(s x 0.896506) - 1) -> 0.4067 and 2.3236."""
    import dataclasses
    import math
    from lvtbuild.conversion import blended_se
    no_spread = dataclasses.replace(BASE, conversion_slope_se=0.20, conversion_slope_between_city_sd=0.0)
    r = run_city(with_recent_project(), RULES, CONFIG, COSTS, base=no_spread)
    assert r.calibration.conversion_slope_se == pytest.approx(0.20)
    u = r.units_per_year
    for case, s in (("slope_low", 0.11), ("slope_high", 0.51)):
        assert u[case].uncapped == pytest.approx(4 * (math.exp(s * 0.896506) - 1), rel=1e-4)
    assert u["slope_low"].annual < u["base"].annual < u["slope_high"].annual
    # No own estimate: sqrt(tau^2 + se^2) = sqrt(0.36^2 + 0.21^2)
    assert blended_se(0.21, 0.0, 0.36) == pytest.approx(math.sqrt(0.1296 + 0.0441))
    # w = 0.5, tau 0.15, shared se 0.20: sqrt(0.5 x 0.0225 + 0.25 x 0.04)
    assert blended_se(0.20, 0.5, 0.15) == pytest.approx(math.sqrt(0.01125 + 0.01))


def test_coverage_and_pace_in_modeled_zones():
    """Add recent projects the model can't see to the G city: H (20 units, zone XX, no
    rules row), I (10 units, PUD, site-specific), J (10 units, no zone). Units: G 40
    modeled, 20 not in rules, 10 site-specific, 10 no zone = 80 over 10 years.
    All building: 8 a year; in modeled zones: 4, the pace the curve is set to, so the
    headline is the same as with G alone (1.2815)."""
    df = with_recent_project()
    extra = pd.DataFrame([
        {"parcel_id": "H", "zone_code": "XX", "existing_units": 20, "year_built": 2018},
        {"parcel_id": "I", "zone_code": "PUD", "existing_units": 10, "year_built": 2019},
        {"parcel_id": "J", "zone_code": None, "existing_units": 10, "year_built": 2017},
    ]).assign(land_value=300_000, improvement_value=3_000_000, is_exempt=False,
              lot_area_sqft=10_000.0, is_condo=False)
    df = pd.concat([df, extra], ignore_index=True)
    df["is_exempt"] = df["is_exempt"].astype("boolean")
    df["zone_code"] = df["zone_code"].astype("string")
    rules = pd.concat([RULES, pd.DataFrame([{"zone_code": "PUD",
                                             "multifamily_allowed": "site-specific"}])])
    r = run_city(df, rules, CONFIG, COSTS, base=BASE)
    cal = r.calibration
    assert cal.built_per_year == pytest.approx(8) and cal.modeled_per_year == pytest.approx(4)
    assert cal.coverage["share_by_status"] == pytest.approx(
        {"modeled": 0.5, "site_specific": 0.125, "not_by_right": 0.0,
         "not_in_rules": 0.25, "no_zone": 0.125})
    assert list(cal.coverage["top_unseen_zones"])[0] == "XX"
    assert r.units_per_year["base"].annual == pytest.approx(1.2815, abs=1e-3)
    # Second estimate with planned developments: (40 modeled + 10 PUD) / 40 = 1.25
    from lvtbuild.report import with_planned_developments
    p = with_planned_developments(r)
    assert p["factor"] == pytest.approx(1.25) and p["share"] == pytest.approx(0.125)
    assert p["annual"] == pytest.approx(r.units_per_year["base"].uncapped * 1.25)
    assert with_planned_developments(run_city(with_recent_project(), RULES, CONFIG, COSTS,
                                              base=BASE)) is None  # no PUD building


def test_idle_capacity_share():
    from types import SimpleNamespace as NS
    from lvtbuild.report import idle_capacity_share
    parcels = pd.DataFrame({
        "candidate": [True, True, True, False], "feasible_baseline": [True, True, False, True],
        "zone_code": ["R1", "MF", "MF", "R1"], "units_baseline_net": [30.0, 10.0, 99.0, 99.0]})
    cal = NS(coverage={"units_by_zone": {"MF": 40.0}})
    # feasible candidates: R1 30 (no recent building there), MF 10 -> 30 / 40 idle
    assert idle_capacity_share(parcels, cal) == pytest.approx(0.75)
    assert idle_capacity_share(parcels, NS(coverage=None)) is None


def test_fees_per_unit_add_to_development_cost():
    """Parcel A holds 30 units; $4,000 a unit adds $120,000 to development cost in both
    runs: baseline 454,440 / (8,400,000 + 120,000), reform 523,440 / (8,300,000 + 120,000)."""
    import dataclasses
    from lvtbuild.config import Sourced
    cfg = dataclasses.replace(CONFIG, fees_per_unit=Sourced(4_000.0, "test"))
    a = run_city(parcels(), RULES, cfg, COSTS, base=BASE).parcels.set_index("parcel_id").loc["A"]
    assert a["roc_baseline"] == pytest.approx(454_440 / 8_520_000)
    assert a["roc_policy"] == pytest.approx(523_440 / 8_420_000)


def test_fees_per_unit_config():
    from lvtbuild.config import parse_config
    import copy
    raw = copy.deepcopy(RAW_CONFIG)
    assert parse_config(raw).fees_per_unit.value == 0.0
    raw["market"]["fees_per_unit"] = {"value": 4400, "source": "SAC + park dedication"}
    assert parse_config(raw).fees_per_unit.value == 4400
    raw["market"]["fees_per_unit"] = {"value": 4400}
    with pytest.raises(ValueError, match="missing source"):
        parse_config(raw)


def test_todays_market_second_estimate():
    """G (40 units, 2020) and K (20 units, 2024), both in the modeled zone: ten-year pace
    (40 + 20) / 10 = 6 a year, so the headline is 1.2815 x 6 / 4 = 1.92225 (it scales with
    the pace). 2024-2025 pace: 20 / 2 = 10 a year, so at today's market the same curve
    gives 1.92225 x 10 / 6 = 3.20375 (the cap, 8.33, doesn't bind). With G alone the
    recent pace is 0 and so is the second estimate."""
    from lvtbuild.report import todays_market, todays_market_lines
    df = with_recent_project()
    k = pd.DataFrame([{"parcel_id": "K", "land_value": 300_000, "improvement_value": 2_000_000,
                       "zone_code": "MF", "is_exempt": False, "lot_area_sqft": 10_000.0,
                       "year_built": 2024, "existing_units": 20, "is_condo": False}])
    df = pd.concat([df, k], ignore_index=True)
    df["is_exempt"] = df["is_exempt"].astype("boolean")
    df["zone_code"] = df["zone_code"].astype("string")
    r = run_city(df, RULES, CONFIG, COSTS, base=BASE)
    cal = r.calibration
    assert cal.modeled_per_year == pytest.approx(6) and cal.recent_modeled_per_year == pytest.approx(10)
    assert cal.recent_years == (2024, 2025) and cal.recent_projects == 1
    assert r.units_per_year["base"].annual == pytest.approx(1.92225, abs=1e-3)
    t = todays_market(r)
    assert t["annual"] == pytest.approx(1.92225 * 10 / 6, abs=1e-3)
    assert "2024–2025" in todays_market_lines(r)[0]
    t0 = todays_market(run_city(with_recent_project(), RULES, CONFIG, COSTS, base=BASE))
    assert t0["recent_pace"] == 0 and t0["annual"] == 0
