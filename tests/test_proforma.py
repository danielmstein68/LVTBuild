import pytest

from lvtbuild.assumptions import Assumptions
from lvtbuild.proforma import (
    TaxRates,
    capitalized_land_value,
    evaluate_project,
    hard_cost_per_sqft,
    net_operating_income,
)


def test_hard_cost_scales_labor_share_only():
    # 200 x (0.45 x 1.2 + 0.55) = 218
    assert hard_cost_per_sqft(200, wage_index=1.2) == pytest.approx(218.0)
    assert hard_cost_per_sqft(200, wage_index=1.0) == pytest.approx(200.0)
    assert hard_cost_per_sqft(200, union_factor=1.2) == pytest.approx(240.0)


def test_capitalization_removes_pv_of_extra_land_tax_only():
    # 1,000,000 - 0.5 x 10,000 / 0.05 = 900,000
    assert capitalized_land_value(1_000_000, 10_000, 0.5, 0.05) == pytest.approx(900_000)
    assert capitalized_land_value(1_000_000, 10_000, 0.0, 0.05) == pytest.approx(1_000_000)
    assert capitalized_land_value(100_000, 10_000, 1.0, 0.05) == 0.0  # floored


def test_noi():
    # 1,500 x 10 x 12 x 0.95 x 0.65 - 20,000 = 91,150
    assert net_operating_income(1_500, 10, 20_000) == pytest.approx(91_150)


PROJECT = dict(
    land_value=500_000,
    gross_sqft=30_000,
    units=30,
    rent_per_unit_month=1_800,
    hard_psf=250,
)


def test_uniform_rates_change_nothing():
    r = evaluate_project(**PROJECT, rates=TaxRates(current=20, land=20, improvement=20))
    assert r.roc_policy == pytest.approx(r.roc_baseline)
    assert not r.newly_feasible


def test_shift_off_buildings_raises_return_on_cost():
    r = evaluate_project(**PROJECT, rates=TaxRates(current=20, land=50, improvement=10))
    assert r.tax_policy < r.tax_baseline
    assert r.tdc_policy < r.tdc_baseline
    assert r.roc_policy > r.roc_baseline


def test_threshold_slider_creates_newly_feasible_project():
    rates = TaxRates(current=20, land=50, improvement=10)
    r = evaluate_project(**PROJECT, rates=rates)
    between = Assumptions(roc_threshold=(r.roc_baseline + r.roc_policy) / 2)
    r2 = evaluate_project(**PROJECT, rates=rates, a=between)
    assert r2.newly_feasible
