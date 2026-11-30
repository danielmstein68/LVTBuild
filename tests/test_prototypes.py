import pytest

from lvtbuild.prototypes import PROTOTYPES, fit_options, fit_prototype, tallest_fit, with_parking

RULES = {
    "multifamily_allowed": "by-right",
    "max_height_ft": 60,
    "max_lot_coverage_pct": 60,
    "front_setback_ft": 10,
    "side_setback_ft": 5,
    "rear_setback_ft": 10,
}
WALKUP = PROTOTYPES[1]


def test_tallest_fit_respects_height():
    fit = tallest_fit(RULES, 10_000)
    assert fit.prototype.name == "mid-rise"  # 55 ft fits under 60; podium (80) doesn't
    # 100 x 100 lot: coverage 6,000 < inside setbacks 90 x 80 = 7,200
    assert fit.footprint_sqft == 6_000
    assert fit.gross_sqft == 30_000
    assert fit.units == 30  # floor(30,000 x 0.82 / 800)


def test_density_cap_shrinks_the_building_too():
    fit = tallest_fit({**RULES, "min_lot_area_per_unit_sqft": 1_000}, 10_000)
    assert fit.units == 10
    # 10 units x 800 / 0.82, not the full 30,000 sq ft envelope
    assert fit.gross_sqft == pytest.approx(10 * 800 / 0.82)
    assert fit.footprint_sqft == pytest.approx(10 * 800 / 0.82 / 5)


def test_units_per_lot_cap():
    assert tallest_fit({**RULES, "max_units_per_lot": 6}, 10_000).units == 6


def test_far_limits_floor_area():
    fit = tallest_fit({**RULES, "max_far": 1.5}, 10_000)
    assert fit.gross_sqft == 15_000


def test_no_multifamily_or_small_lot_gives_no_fit():
    assert tallest_fit({**RULES, "multifamily_allowed": "no"}, 10_000) is None
    assert tallest_fit({**RULES, "min_lot_size_sqft": 20_000}, 10_000) is None


def test_blank_rules_are_no_limit():
    fit = fit_prototype(WALKUP, {"multifamily_allowed": "by-right", "max_far": float("nan")}, 10_000)
    assert fit.gross_sqft == 30_000


def test_low_rise_fits_under_30_ft():
    names = [f.prototype.name for f in fit_options({**RULES, "max_height_ft": 30}, 10_000)]
    assert names == ["low-rise"]


def test_all_fitting_options_without_parking():
    names = [f.prototype.name for f in fit_options(RULES, 10_000)]
    assert names == ["low-rise", "walk-up", "mid-rise"]


def test_surface_parking_trades_units_for_land():
    rules = {"multifamily_allowed": "by-right", "max_lot_coverage_pct": 60}
    fit = fit_prototype(WALKUP, rules, 10_000)
    assert fit.units == 18  # 6,000 x 3 x 0.82 / 800 = 18.45
    structured, surface = with_parking(fit, 10_000, 1.0, 350)
    assert (structured.parking_type, structured.units, structured.parking_spaces) == ("structured", 18, 18)
    # per unit: 800 / 0.82 / 3 = 325.2 sq ft of footprint + 350 sq ft of parking = 675.2
    # 10,000 / 675.2 = 14.8 -> 14 units, 14 spaces
    assert (surface.parking_type, surface.units, surface.parking_spaces) == ("surface", 14, 14)
    assert surface.gross_sqft == pytest.approx(14 * 800 / 0.82)


def test_tall_buildings_park_structured_only():
    fit = tallest_fit(RULES, 10_000)
    assert [f.parking_type for f in with_parking(fit, 10_000, 1.0, 350)] == ["structured"]


def test_no_parking_minimum_means_no_spaces():
    fit = tallest_fit(RULES, 10_000)
    assert with_parking(fit, 10_000, 0.0, 350) == [fit]



def test_project_size_cap_shrinks_the_building():
    fit = fit_prototype(PROTOTYPES[2], RULES, 10_000, max_units=10)  # mid-rise, envelope 30 units
    assert fit.units == 10
    assert fit.gross_sqft == pytest.approx(10 * 800 / 0.82)


def test_density_can_apply_only_above_a_site_size():
    # 10 du/acre only on sites over 2 acres (87,120 sq ft)
    rules = {**RULES, "max_density_du_per_acre": 10, "density_applies_above_sqft": 87_120}
    assert tallest_fit(rules, 10_000).units == 30  # small lot: no density limit
    # 100,000 sq ft: 10 x 100,000 / 43,560 = 22.96 -> 22 units
    assert tallest_fit(rules, 100_000).units == 22
