import pandas as pd
import pytest

from lvtbuild.assumptions import Assumptions
from lvtbuild.config import parse_config
from lvtbuild.flow import units_per_year
from lvtbuild.taxes import property_tax, revenue_neutral_rates


# --- taxes -------------------------------------------------------------

def test_cap_not_binding_plus_outside_levy():
    # min(10 x 100k/1000 = 1,000, 2% x 100k = 2,000) + 3.3 x 100k/1000 = 1,330
    assert property_tax(100_000, 0, 10, 10, cap_pct=2.0, outside_cap_millage=3.3) == pytest.approx(1_330)


def test_cap_binding_plus_outside_levy():
    # min(5,000, 2,000) + 330 = 2,330
    assert property_tax(100_000, 0, 50, 50, cap_pct=2.0, outside_cap_millage=3.3) == pytest.approx(2_330)


def test_revenue_neutral_rates():
    # revenue 20 x 400 = 8,000; impr = 8,000 / (4 x 100 + 300) = 11.4286; land = 4x
    land_m, impr_m = revenue_neutral_rates(pd.Series([100.0]), pd.Series([300.0]), 20, 4)
    assert impr_m == pytest.approx(8_000 / 700)
    assert land_m == pytest.approx(4 * 8_000 / 700)
    assert 100 * land_m + 300 * impr_m == pytest.approx(8_000)


# --- units per year ----------------------------------------------------

def test_flow_uncapped_when_effect_unset():
    u = units_per_year(100, 1_000, 50_000, 4, Assumptions(split_rate_effect_pp_per_decade=None))
    assert u.annual == 100 and u.cap is None and u.cap_binds is None


def test_flow_cap_at_reference_ratio_not_binding():
    # 4:1 -> 5 pp; cap = 5 / 100 x 50,000 / 10 = 250
    u = units_per_year(100, 1_000, 50_000, 4)
    assert u.cap == pytest.approx(250) and u.annual == pytest.approx(100) and not u.cap_binds


def test_flow_cap_binds():
    u = units_per_year(500, 5_000, 50_000, 4)
    assert u.annual == pytest.approx(250) and u.cap_binds


def test_flow_cap_scales_with_ratio():
    # 2:1 -> 5 x (2 - 1) / 3 = 1.667 pp; cap = 0.01667 x 50,000 / 10 = 83.3
    assert units_per_year(100, 1_000, 50_000, 2).cap == pytest.approx(250 / 3)
    # 1:1 is no reform
    assert units_per_year(100, 1_000, 50_000, 1).annual == 0


def test_flow_without_a_pace_is_not_computed():
    import math
    u = units_per_year(None, 1_000, 50_000, 4)
    assert u.method == "no pace" and math.isnan(u.annual) and u.cap_binds is None


# --- config ------------------------------------------------------------

def S(v, src="test source"):
    return {"value": v, "source": src}


VALID = {
    "city": "testville", "name": "Testville", "lvtshift_city": "testville", "year": 2026,
    "taxes": {"current_millage": S(20), "reform_ratio": S(4)},
    "market": {"rent_per_unit_month": S(1500), "wage_index": S(1.0), "cap_rate": S(0.06)},
    "housing_units": S(1000),
}


def test_valid_config_parses():
    c = parse_config(VALID)
    assert c.current_millage.value == 20 and c.union_factor.value == 1.0 and c.cap_pct is None


@pytest.mark.parametrize("mutate, message", [
    (lambda d: d["taxes"].update(current_millage=S(20, "")), "missing source"),
    (lambda d: d["market"].pop("cap_rate"), "cap_rate is required"),
    (lambda d: d["market"].update(cap_rate=S(6)), "fraction"),
    (lambda d: d["taxes"].update(land_millage=S(50)), "set both"),
    (lambda d: d.update(sliders={"rent": 2000}), "unknown sliders"),
])
def test_bad_config_rejected(mutate, message):
    import copy
    d = copy.deepcopy(VALID)
    mutate(d)
    with pytest.raises(ValueError, match=message):
        parse_config(d)


def test_default_base_costs_load():
    from lvtbuild.inputs import load_base_costs
    costs = load_base_costs()
    assert costs == {"wood walk-up": 190.0, "wood frame": 225.0,
                     "wood over concrete podium": 260.0, "concrete": 325.0}


def test_city_cost_file():
    """A config's cost_file replaces the national defaults; a missing file is rejected.
    Twin Cities file: the 2024 Minneapolis study's $214/$225/$230/$242 per gross sq ft
    x 1.0834 (RLB index, 2024 average to Q2 2026), rounded."""
    import copy
    from lvtbuild.inputs import costs_for
    d = copy.deepcopy(VALID)
    assert parse_config(d).cost_file is None
    assert costs_for(parse_config(d))["concrete"] == 325.0
    d["cost_file"] = "data/twin_cities/base_costs.csv"
    assert costs_for(parse_config(d)) == {"wood walk-up": 232.0, "wood frame": 244.0,
                                          "wood over concrete podium": 249.0, "concrete": 262.0}
    assert round(214 * 288.58 / ((262.00 + 264.94 + 267.77 + 270.75) / 4)) == 232
    d["cost_file"] = "data/no_such_file.csv"
    with pytest.raises(ValueError, match="cost_file not found"):
        parse_config(d)


# --- tax classes and caps -----------------------------------------------

from lvtbuild.taxes import TaxSystem, revenue_neutral_factor, taxes_by_class

T = TaxSystem(current_millage=50, land_millage=100, improvement_millage=25, cap_pct=2.0,
              class_millage={"commercial": 100}, class_cap_pct={"homestead": 1.0})


def test_class_rates_keep_class_differences():
    assert T.rates("commercial") == (100, 200, 50, 2.0)
    assert T.rates("homestead") == (50, 100, 25, 1.0)
    assert T.rates(None) == (50, 100, 25, 2.0)


def test_taxes_by_class_apply_each_cap():
    # 100k of land: 50 mills = 5,000, capped at 2% = 2,000 (default) or 1% = 1,000
    before, after = taxes_by_class([100_000, 100_000], [0, 0], T, pd.Series([None, "homestead"]))
    assert list(before) == [2_000, 1_000] and list(after) == [2_000, 1_000]


def test_revenue_neutral_after_caps():
    # A: land 100, building 300, no cap -> 14f under the reform, 8 today.
    # B: land 1,000 capped at 1% = 10 both before and after (80f > 10 once f >= 0.125),
    # so f solves 14f = 8 -> 0.5714, as if B weren't there.
    land, impr = pd.Series([100.0, 1_000.0]), pd.Series([300.0, 0.0])
    cls = pd.Series(["apt", "homestead"])
    f = revenue_neutral_factor(land, impr, 4, 20, tax_class=cls, class_cap_pct={"homestead": 1.0})
    assert f == pytest.approx(8 / 14, rel=1e-6)
    # Without the cap B pays 20 today and 80f after: 14f + 80f = 28 -> f = 0.2979
    f2 = revenue_neutral_factor(land, impr, 4, 20)
    assert f2 == pytest.approx(28 / 94, rel=1e-6)


# --- threshold and cost index -------------------------------------------

def test_threshold_is_cap_rate_plus_spread_and_not_a_slider():
    import copy
    from lvtbuild.run import assumptions_for
    c = parse_config(VALID)  # cap rate 0.06
    assert assumptions_for(c).roc_threshold == pytest.approx(0.07)
    d = copy.deepcopy(VALID)
    d["sliders"] = {"responsiveness": 1.5}
    assert assumptions_for(parse_config(d)).responsiveness == 1.5
    d["sliders"] = {"roc_threshold": 0.055}
    with pytest.raises(ValueError, match="unknown sliders"):
        parse_config(d)


def test_cost_index_walkup_vs_elevator():
    import copy
    from lvtbuild.run import hard_cost
    d = copy.deepcopy(VALID)
    d["market"]["cost_index"] = S(0.9)
    d["market"]["cost_index_elevator"] = S(1.1)
    c = parse_config(d)
    a = Assumptions()
    assert hard_cost(200, "wood walk-up", c, a) == pytest.approx(180)
    assert hard_cost(200, "wood frame", c, a) == pytest.approx(220)  # mid-rise has elevators
    assert hard_cost(200, "concrete", c, a) == pytest.approx(220)
    # without an index, the labor share scales with wages (index 1.0 here)
    assert hard_cost(200, "concrete", parse_config(VALID), a) == pytest.approx(200)



