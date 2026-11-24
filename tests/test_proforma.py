import pytest

from lvtbuild.assumptions import Assumptions
from lvtbuild.proforma import (
    acquisition_cost,
    evaluate_project,
    hard_cost_per_sqft,
    net_operating_income,
)
from lvtbuild.taxes import TaxSystem


def test_hard_cost_scales_labor_share_only():
    # 200 x (0.45 x 1.2 + 0.55) = 218
    assert hard_cost_per_sqft(200, wage_index=1.2) == pytest.approx(218.0)
    assert hard_cost_per_sqft(200, wage_index=1.0) == pytest.approx(200.0)
    assert hard_cost_per_sqft(200, union_factor=1.2) == pytest.approx(240.0)


def test_acquisition_vacant_lot_capitalizes_extra_tax():
    # 1,000,000 - 0.5 x 10,000 / 0.05 = 900,000
    assert acquisition_cost(1_000_000, 0, 10_000, 0.5, 0.05) == pytest.approx(900_000)
    assert acquisition_cost(1_000_000, 0, 10_000, 0.0, 0.05) == pytest.approx(1_000_000)
    assert acquisition_cost(100_000, 0, 10_000, 1.0, 0.05) == 0.0  # floored


def test_acquisition_with_building_pays_for_it():
    # A net tax cut raises the price: 1,000,000 + 200,000 + 0.5 x 5,000 / 0.05 = 1,250,000
    assert acquisition_cost(1_000_000, 200_000, -5_000, 0.5, 0.05) == pytest.approx(1_250_000)


def test_noi_defaults():
    # GPR 1,500 x 10 x 12 = 180,000; x 0.95 x 0.73 = 124,830; + 6% other income 10,800;
    # - 20,000 tax = 115,630
    assert net_operating_income(1_500, 10, 20_000) == pytest.approx(115_630)


def test_noi_old_assumptions():
    # 180,000 x 0.95 x 0.65 - 20,000 = 91,150
    a = Assumptions(opex_share=0.35, other_income_share=0.0)
    assert net_operating_income(1_500, 10, 20_000, a) == pytest.approx(91_150)


PROJECT = dict(
    land_value=500_000,
    gross_sqft=30_000,
    units=30,
    rent_per_unit_month=1_800,
    hard_psf=250,
)


def test_uniform_rates_change_nothing():
    r = evaluate_project(**PROJECT, taxes=TaxSystem(20, 20, 20))
    assert r.roc_policy == pytest.approx(r.roc_baseline)
    assert not r.newly_feasible


def test_shift_off_buildings_raises_return_on_cost():
    r = evaluate_project(**PROJECT, taxes=TaxSystem(20, 50, 10))
    assert r.tax_policy < r.tax_baseline
    assert r.tdc_policy < r.tdc_baseline
    assert r.roc_policy > r.roc_baseline


def test_existing_building_raises_cost():
    t = TaxSystem(20, 50, 10)
    vacant = evaluate_project(**PROJECT, taxes=t)
    built = evaluate_project(**PROJECT, taxes=t, existing_improvement_value=200_000, demolition=50_000)
    assert built.tdc_baseline == pytest.approx(vacant.tdc_baseline + 250_000)
    assert built.roc_baseline < vacant.roc_baseline


def test_binding_cap_makes_reform_irrelevant():
    # Building value 250 x 30,000 x 1.35 = 10,125,000. Both runs exceed 2% of value,
    # so both pay the cap; the vacant lot also pays its cap before and after.
    r = evaluate_project(**PROJECT, taxes=TaxSystem(50, 100, 25, cap_pct=2.0))
    assert r.tax_baseline == pytest.approx(0.02 * 10_625_000)
    assert r.tax_policy == pytest.approx(r.tax_baseline)
    assert r.roc_policy == pytest.approx(r.roc_baseline)


def test_threshold_slider_creates_newly_feasible_project():
    t = TaxSystem(20, 50, 10)
    r = evaluate_project(**PROJECT, taxes=t)
    between = Assumptions(roc_threshold=(r.roc_baseline + r.roc_policy) / 2)
    assert evaluate_project(**PROJECT, taxes=t, a=between).newly_feasible


def test_assessed_ratio_and_abatement_lower_the_new_buildings_tax():
    t = TaxSystem(20, 20, 20)
    # building cost 250 x 30,000 x 1.35 = 10,125,000
    full = evaluate_project(**PROJECT, taxes=t)
    assert full.tax_baseline == pytest.approx(20 * (500_000 + 10_125_000) / 1000)
    # assessed at 60% of cost: 6,075,000 -> 20 x 6,575,000 / 1000 = 131,500
    r = evaluate_project(**PROJECT, taxes=t, assessed_to_cost=0.6)
    assert r.tax_baseline == pytest.approx(131_500)
    # and half abated: 3,037,500 -> 20 x 3,537,500 / 1000 = 70,750
    r2 = evaluate_project(**PROJECT, taxes=t, assessed_to_cost=0.6, abatement_share=0.5)
    assert r2.tax_baseline == pytest.approx(70_750)
    assert r2.roc_baseline > r.roc_baseline > full.roc_baseline


def test_abatement_does_not_shrink_the_cap():
    # Land 500,000 + building 10,125,000 = 10,625,000. 50 mills = 531,250, capped at
    # 2% = 212,500. Land alone: 25,000, under its cap of 10,000? No: 2% x 500,000 =
    # 10,000, so land alone pays 10,000. Building share = 202,500; half abated -> 111,250.
    t = TaxSystem(50, 50, 50, cap_pct=2.0)
    r = evaluate_project(**PROJECT, taxes=t, abatement_share=0.5)
    assert r.tax_baseline == pytest.approx(212_500 - 0.5 * 202_500)
