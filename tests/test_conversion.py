"""Conversion curve, hand-checked.

Two margins only, so the Poisson fit has a closed form: each group's fitted rate is
its own built / exposure, the slope is the log ratio of the two rates per point,
and the robust variance of the slope is sum over parcels of (y - mu)^2 / mu_group_total^2.
"""

import math

import numpy as np
import pytest

from lvtbuild.conversion import blend_slope, fit_slope, level_for, rate


def test_two_group_fit_is_the_log_rate_ratio():
    # margin 0: 4 parcels x 10 units x 5 years = 200 unit-years, 4 units built -> 0.02
    # margin 2: 4 parcels x 10 units x 5 years = 200 unit-years, 16 units built -> 0.08
    m = np.array([0, 0, 0, 0, 2, 2, 2, 2.0])
    units = np.full(8, 10.0)
    built = np.array([4, 0, 0, 0, 8, 8, 0, 0.0])
    f = fit_slope(m, units, built, years=5)
    assert f.level == pytest.approx(math.log(0.02))
    assert f.slope == pytest.approx(math.log(0.08 / 0.02) / 2)  # 0.693 per point
    # Robust variance: group 0 fitted mu = 1 each: (3^2 + 1 + 1 + 1) / 4^2 = 12/16;
    # group 2 mu = 4 each: (4^2 + 4^2 + 4^2 + 4^2) / 16^2 = 64/256.
    # var(log r2 - log r0) = 0.75 + 0.25 = 1.0, and slope = that / 2 -> se 0.5.
    assert f.se == pytest.approx(0.5)
    assert (f.parcels, f.built_parcels, f.built_units) == (8, 3, 20)


def test_fit_needs_building_and_spread():
    assert fit_slope([0, 1], [10, 10], [0, 0], 5) is None
    assert fit_slope([0, 1, 2], [10, 10, 10], [0, 0, 5], 5) is None  # one built parcel
    assert fit_slope([1, 1], [10, 10], [3, 0], 5) is None


def test_blend_weights_by_precision():
    assert blend_slope(0.3) == (0.3, 0.0)
    s, w = blend_slope(0.3, 0.7, 0.15, between_city_sd=0.15)  # 0.0225 / (0.0225 + 0.0225)
    assert w == pytest.approx(0.5) and s == pytest.approx(0.5)
    s, w = blend_slope(0.3, 0.7, 0.45, between_city_sd=0.15)  # 0.0225 / (0.0225 + 0.2025) = 0.1
    assert w == pytest.approx(0.1) and s == pytest.approx(0.34)


def test_level_matches_the_pace():
    # 20 units at margin 0 and 10 at margin 1, slope ln 2: 20 + 10 x 2 = 40 -> level ln(8 / 40)
    lvl = level_for([20, 10], [0, 1], math.log(2), built_per_year=8)
    assert lvl == pytest.approx(math.log(0.2))
    assert (np.array([20, 10]) * rate([0, 1], lvl, math.log(2))).sum() == pytest.approx(8)
    assert level_for([20], [0], 0.3, built_per_year=None) is None


def test_pooling_two_cities():
    from lvtbuild.conversion import pool_slopes
    # w = 100 each; fixed 0.4; Q = 100 x 0.04 x 2 = 8; tau^2 = (8 - 1) / (200 - 100) = 0.07;
    # w* = 1 / 0.08 = 12.5 each -> slope 0.4, se sqrt(1 / 25) = 0.2, tau 0.2646
    p = pool_slopes([0.2, 0.6], [0.1, 0.1])
    assert p.slope == pytest.approx(0.4) and p.se == pytest.approx(0.2)
    assert p.between_city_sd == pytest.approx(math.sqrt(0.07)) and p.cities == 2
    # Agreeing cities: no spread, plain precision weighting
    p = pool_slopes([0.3, 0.3], [0.1, 0.2])
    assert p.between_city_sd == 0 and p.se == pytest.approx(math.sqrt(1 / (100 + 25)))


def test_project_clusters_widen_the_standard_error():
    # As the two-group test, but the first two margin-0 parcels are one project:
    # their scores add (3 - 1 = 2), so group 0's variance is (2^2 + 1 + 1) / 16 = 0.375;
    # with group 2's 0.25: var(log ratio) 0.625, se = sqrt(0.625) / 2 = 0.395.
    m = np.array([0, 0, 0, 0, 2, 2, 2, 2.0])
    built = np.array([4, 0, 0, 0, 8, 8, 0, 0.0])
    f = fit_slope(m, np.full(8, 10.0), built, years=5, clusters=[0, 0, 1, 2, 3, 4, 5, 6])
    assert f.slope == pytest.approx(math.log(4) / 2)
    assert f.se == pytest.approx(math.sqrt(0.625) / 2)


def test_fit_with_a_vacant_term():
    """10 parcels per group, 1 year. Built: (m 0, occupied) 1, (m 2, occupied) 4,
    (m 0, vacant) 2, (m 2, vacant) 8: margin x4 and vacant x2 in both slices, so the
    fit is exact: slope ln 4 / 2, vacant ln 2, level ln 0.1."""
    m, vac, built = [], [], []
    for mm, vv, k in ((0, 0, 1), (2, 0, 4), (0, 1, 2), (2, 1, 8)):
        m += [mm] * 10
        vac += [vv] * 10
        built += [1] * k + [0] * (10 - k)
    f = fit_slope(np.array(m, float), np.ones(40), np.array(built, float), years=1,
                  covariates={"vacant": np.array(vac, float)})
    assert f.slope == pytest.approx(math.log(4) / 2)
    assert f.covariates["vacant"]["coef"] == pytest.approx(math.log(2))
    assert f.level == pytest.approx(math.log(0.1))


def test_site_terms_and_level():
    from lvtbuild.assumptions import Assumptions
    from lvtbuild.conversion import site_covariates, site_offset
    cov = site_covariates([0, 500_000], [30, 0])
    assert list(cov["vacant"]) == [1.0, 0.0]
    assert list(cov["log_size"]) == pytest.approx([math.log(30), 0.0])  # units floored at 1
    a = Assumptions(conversion_vacant=0.7, conversion_log_size=0.5)
    off = site_offset(cov, a)
    assert list(off) == pytest.approx([0.7 + 0.5 * math.log(30), 0.0])
    # level: 30 x exp(L + off0) + 10 x exp(L) = 6 at margin 0
    lvl = level_for([30, 10], [0, 0], 0.3, built_per_year=6, offset=off)
    assert 30 * math.exp(lvl + off[0]) + 10 * math.exp(lvl) == pytest.approx(6)


def test_land_value_term():
    """Land $/sq ft: 300,000 / 10,000 = 30; 50,000 / 50 sq ft sliver counts as 100 sq ft
    -> 500; missing lot area -> median of the others (30 and 500 -> exp of mean logs);
    $0 land -> floor $0.50. Offset adds land_coef x log($/sq ft)."""
    from lvtbuild.assumptions import Assumptions
    from lvtbuild.conversion import log_land_psf, site_covariates, site_offset
    v = log_land_psf([300_000, 50_000, 1_000, 0], [10_000, 50, None, 1_000])
    med = float(np.median([math.log(30), math.log(500), math.log(0.5)]))
    assert list(v) == pytest.approx([math.log(30), math.log(500), med, math.log(0.5)])
    cov = site_covariates([0], [30], [300_000], [10_000])
    a = Assumptions(conversion_vacant=0.7, conversion_log_size=0.5, conversion_log_land_psf=0.4)
    assert site_offset(cov, a)[0] == pytest.approx(0.7 + 0.5 * math.log(30) + 0.4 * math.log(30))
    # Without land value the term is left out, as before.
    assert "log_land_psf" not in site_covariates([0], [30])


def test_pooling_leaves_out_rezoned_and_thin_tests(tmp_path):
    import json
    from lvtbuild.conversion import pool_from_time_tests
    def write(city, fit, zoning=None, n=12):
        d = tmp_path / city / "outputs" / "time_test"
        d.mkdir(parents=True)
        (d / "time_test.json").write_text(json.dumps({
            "zoning_changed_since_start": zoning,
            "q3": {"slope_fit": fit, "built_projects_on_candidates": n}}))
    fit = lambda s: {"slope": s, "se": 0.1, "built_parcels": 20, "covariates": {}}
    write("a", fit(0.2)); write("b", fit(0.4))
    write("c", fit(-0.7), zoning="2024 citywide upzoning")
    write("d", None, n=3)
    pooled, used, left = pool_from_time_tests(tmp_path)
    assert set(used) == {"a", "b"} and pooled["slope"].slope == pytest.approx(0.3, abs=0.01)
    assert left["c"].startswith("zoning changed") and left["d"].startswith("no slope fit")


def test_term_with_no_variation_among_built_parcels_is_dropped():
    # Two-group data as above; every built parcel is vacant, so the vacant term can't be
    # estimated. It is dropped and the fit equals the margin-only fit.
    m = np.array([0, 0, 0, 0, 2, 2, 2, 2.0])
    units = np.full(8, 10.0)
    built = np.array([4, 0, 0, 0, 8, 8, 0, 0.0])
    vacant = np.array([1, 0, 0, 0, 1, 1, 0, 0.0])
    f = fit_slope(m, units, built, years=5, covariates={"vacant": vacant})
    assert f.slope == pytest.approx(math.log(4) / 2)
    assert "vacant" not in f.covariates
