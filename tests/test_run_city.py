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


CONFIG = parse_config({
    "city": "testville", "name": "Testville", "lvtshift_city": "testville", "year": 2026,
    "taxes": {"current_millage": S(20), "reform_ratio": S(4),
              "land_millage": S(60), "improvement_millage": S(10),
              "assessed_to_cost": S(1.0)},
    "market": {"rent_per_unit_month": S(2_800), "wage_index": S(1.0), "cap_rate": S(0.06)},
    "housing_units": S(1_000),
    "sliders": {"theta": 0.5, "roc_threshold": 0.06},
})

COSTS = {"wood walk-up": 200, "wood frame": 200, "wood over concrete podium": 300, "concrete": 400}

# The worked numbers above use 35% operating costs and no other income; pin them
# so the arithmetic stays checkable as the shipped defaults change.
BASE = Assumptions(opex_share=0.35, other_income_share=0.0)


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


def test_units_per_year(result):
    assert result.stock == {"low": 0.0, "base": 30.0, "high": 0.0}
    base = result.units_per_year["base"]
    # rates 60:10 = 6:1 -> 5 x 5 / 3 = 8.33 pp; cap = 0.0833 x 1,000 / 10 = 8.33
    assert base.annual == pytest.approx(3.0)
    assert base.cap == pytest.approx(25 / 3) and not base.cap_binds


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
    assert "about 3 extra units per year" in summary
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
