from lvtbuild.prototypes import PROTOTYPES, fit_prototype, tallest_fit

RULES = {
    "multifamily_allowed": "by-right",
    "max_height_ft": 60,
    "max_lot_coverage_pct": 60,
    "front_setback_ft": 10,
    "side_setback_ft": 5,
    "rear_setback_ft": 10,
}


def test_tallest_fit_respects_height():
    fit = tallest_fit(RULES, 10_000)
    assert fit.prototype.name == "mid-rise"
    # 100 x 100 lot: coverage 6,000 < inside setbacks 90 x 80 = 7,200
    assert fit.footprint_sqft == 6_000
    assert fit.gross_sqft == 30_000
    assert fit.units == 30  # floor(30,000 x 0.82 / 800)


def test_density_cap_limits_units():
    fit = tallest_fit({**RULES, "min_lot_area_per_unit_sqft": 1_000}, 10_000)
    assert fit.units == 10


def test_far_limits_floor_area():
    fit = tallest_fit({**RULES, "max_far": 1.5}, 10_000)
    assert fit.gross_sqft == 15_000


def test_no_multifamily_or_small_lot_gives_no_fit():
    assert tallest_fit({**RULES, "multifamily_allowed": "no"}, 10_000) is None
    assert tallest_fit({**RULES, "min_lot_size_sqft": 20_000}, 10_000) is None


def test_blank_rules_are_no_limit():
    walkup = PROTOTYPES[0]
    fit = fit_prototype(walkup, {"multifamily_allowed": "by-right", "max_far": float("nan")}, 10_000)
    assert fit.gross_sqft == 30_000
