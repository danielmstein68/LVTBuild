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


# Single exit stair: up to 3 stories and 4 units per story (Minn. R. 1305.1006 subp. 5).
OPEN = {"multifamily_allowed": "by-right", "max_height_ft": 35}   # no coverage or setbacks
LOWRISE = PROTOTYPES[0]


def test_small_walkup_gets_one_stair_and_its_floor_area():
    """5,000 sq ft lot at 50% coverage: footprint 2,500, walk-up gross 7,500.
    Two stairs: floor(7,500 x 0.82 / 800) = 7 units <= 4 x 3 = 12 -> one stair.
    Efficiency 0.82 + 194 / 2,500 = 0.8976; units floor(7,500 x 0.8976 / 800) = 8."""
    fit = fit_prototype(WALKUP, {**OPEN, "max_lot_coverage_pct": 50}, 5_000)
    assert fit.stairs == 1
    assert fit.efficiency == pytest.approx(0.82 + 194 / 2_500)
    assert fit.units == 8 and fit.gross_sqft == 7_500


def test_two_story_single_stair():
    """Low-rise on the same lot: gross 5,000; two stairs 5 units <= 8 -> one stair;
    floor(5,000 x 0.8976 / 800) = 5 units (no extra unit, building unchanged)."""
    fit = fit_prototype(LOWRISE, {**OPEN, "max_lot_coverage_pct": 50}, 5_000)
    assert fit.stairs == 1 and fit.units == 5 and fit.gross_sqft == 5_000


def test_per_story_limit_caps_the_gain():
    """4,200 sq ft footprint, walk-up gross 12,600. Two stairs: floor(10,332 / 800) = 12
    <= 12 -> one stair; efficiency 0.82 + 194 / 4,200 = 0.866190; floor(12,600 x 0.866190
    / 800) = 13 -> kept at 12 (4 a story). The building shrinks to 12 x 800 / 0.866190."""
    fit = fit_prototype(WALKUP, OPEN, 4_200)
    eff = 0.82 + 194 / 4_200
    assert fit.stairs == 1 and fit.units == 12
    assert fit.gross_sqft == pytest.approx(12 * 800 / eff)


def test_bigger_floor_needs_two_stairs():
    """6,000 sq ft footprint, walk-up gross 18,000: two stairs hold floor(14,760 / 800)
    = 18 > 12 units -> two stairs at 0.82."""
    fit = fit_prototype(WALKUP, OPEN, 6_000)
    assert fit.stairs == 2 and fit.efficiency == 0.82 and fit.units == 18


def test_four_stories_and_up_always_two_stairs():
    fit = fit_prototype(PROTOTYPES[2], {**OPEN, "max_height_ft": 60}, 1_000)  # mid-rise, 5 stories
    assert fit.stairs == 2 and fit.units == 5   # floor(5,000 x 0.82 / 800)


def test_single_stair_efficiency_ceiling():
    """1,000 sq ft footprint: 0.82 + 0.194 = 1.014 -> 0.90 ceiling; walk-up gross 3,000;
    floor(3,000 x 0.90 / 800) = 3 units."""
    fit = fit_prototype(WALKUP, OPEN, 1_000)
    assert fit.stairs == 1 and fit.efficiency == 0.90 and fit.units == 3


def test_density_cap_can_make_a_building_single_stair():
    """6,000 sq ft footprint with an 8-unit cap: two stairs would hold 18, but the cap
    leaves 8 <= 12 -> one stair; the building shrinks to 8 x 800 / (0.82 + 194 / 6,000)."""
    fit = fit_prototype(WALKUP, {**OPEN, "max_units_per_lot": 8}, 6_000)
    eff = 0.82 + 194 / 6_000
    assert fit.stairs == 1 and fit.units == 8
    assert fit.gross_sqft == pytest.approx(8 * 800 / eff)


def test_surface_parking_keeps_the_buildings_efficiency():
    """Walk-up from the first single-stair case (8 units, efficiency 0.8976), 1 space a
    unit at 330 sq ft on the 5,000 sq ft lot: per unit 800 / 0.8976 / 3 + 330 = 627.1 sq ft
    -> floor(5,000 / 627.1) = 7 units, gross 7 x 800 / 0.8976."""
    fit = fit_prototype(WALKUP, {**OPEN, "max_lot_coverage_pct": 50}, 5_000)
    opts = with_parking(fit, 5_000, 1.0, 330.0)
    surface = [o for o in opts if o.parking_type == "surface"][0]
    assert surface.units == 7 and surface.stairs == 1
    assert surface.gross_sqft == pytest.approx(7 * 800 / fit.efficiency)
