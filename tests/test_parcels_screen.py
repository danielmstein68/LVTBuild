import geopandas as gpd
import pandas as pd
import pytest
from shapely.geometry import box

from lvtbuild.parcels import standardize
from lvtbuild.screen import screen, summarize
from lvtbuild.zoning import join_zoning

UTM = "EPSG:32616"


def test_lot_area_from_geometry():
    raw = gpd.GeoDataFrame(
        {"PID": ["a"], "LAND": [1], "IMP": [0]},
        geometry=[box(500_000, 4_600_000, 500_100, 4_600_100)], crs=UTM,
    )
    p = standardize(raw, {"parcel_id": "PID", "land_value": "LAND", "improvement_value": "IMP"})
    # 100 m x 100 m = 10,000 m2 = 107,639 sq ft
    assert p["lot_area_sqft"].iloc[0] == pytest.approx(107_639, rel=1e-3)


def test_standardize_rejects_bad_mapping():
    raw = pd.DataFrame({"PID": ["a"], "LAND": [1]})
    with pytest.raises(ValueError, match="required"):
        standardize(raw, {"parcel_id": "PID", "land_value": "LAND"})
    with pytest.raises(ValueError, match="not in parcel data"):
        standardize(raw, {"parcel_id": "PID", "land_value": "LAND", "improvement_value": "IMP"})


def test_spatial_join_fills_only_missing_zones():
    parcels = gpd.GeoDataFrame(
        {"parcel_id": ["a", "b"], "zone_code": pd.array(["R1", pd.NA], dtype="string")},
        geometry=[box(0, 0, 10, 10), box(20, 0, 30, 10)], crs=UTM,
    )
    zones = gpd.GeoDataFrame({"zone_code": ["MF"]}, geometry=[box(15, -5, 40, 15)], crs=UTM)
    out = join_zoning(parcels, zones)
    assert list(out["zone_code"]) == ["R1", "MF"]
    assert list(out["zone_source"]) == ["attribute", "spatial"]


RULES = pd.DataFrame([
    {"zone_code": "MF", "multifamily_allowed": "by-right", "max_height_ft": 60,
     "max_lot_coverage_pct": 60},
    {"zone_code": "SF", "multifamily_allowed": "no"},
])


def P(**kw):
    base = dict(parcel_id="x", land_value=300_000, improvement_value=0, lot_area_sqft=10_000,
                year_built=pd.NA, existing_units=pd.NA, is_exempt=False, is_condo=False,
                zone_code="MF")
    base.update(kw)
    return base


@pytest.mark.parametrize("kw, reason", [
    (dict(zone_code=pd.NA), "no_zone"),
    (dict(zone_code="XX"), "zone_not_in_rules"),
    (dict(zone_code="SF"), "no_by_right_multifamily"),
    (dict(is_exempt=True), "exempt"),
    (dict(is_subsidized=True), "subsidized"),
    (dict(property_category="Nursing Home"), "not_housing"),
    (dict(is_condo=True), "condo"),
    (dict(improvement_value=100_000, year_built=2020), "recent_construction"),
    (dict(lot_area_sqft=pd.NA), "no_lot_area"),
    (dict(lot_area_sqft=100), "no_fit"),
    (dict(improvement_value=500_000), "not_underbuilt"),  # 500k > 1.5 x 300k land
    (dict(existing_units=20), "not_underbuilt"),  # 20 >= 0.5 x 30
])
def test_each_exclusion_reason(kw, reason):
    out = screen(pd.DataFrame([P(**kw)]), RULES, year=2026)
    assert out["exclude_reason"].iloc[0] == reason


def test_candidate_gets_all_its_options():
    out = screen(pd.DataFrame([P(), P(existing_units=10)]), RULES, year=2026)
    assert out["candidate"].all()
    names = [[f.prototype.name for f in fits] for fits in out["fits"]]
    assert names == [["low-rise", "walk-up", "mid-rise"]] * 2
    assert list(out["capacity_units"]) == [30, 30]
    assert summarize(out)["candidate"] == 2


def test_zero_land_value_is_its_own_reason():
    out = screen(pd.DataFrame([P(land_value=0)]), RULES, year=2026)
    assert out["exclude_reason"].iloc[0] == "no_land_value"


def test_zones_without_size_limit():
    from lvtbuild.zoning import zones_without_size_limit
    rules = pd.DataFrame([
        {"zone_code": "A", "multifamily_allowed": "by-right", "max_height_ft": 40},
        {"zone_code": "B", "multifamily_allowed": "by-right", "max_height_ft": float("nan")},
        {"zone_code": "C", "multifamily_allowed": "no", "max_height_ft": float("nan")},
    ])
    assert zones_without_size_limit(rules) == ["B"]


def test_overlay_replaces_base_zone():
    from lvtbuild.zoning import apply_overlay
    parcels = gpd.GeoDataFrame(
        {"parcel_id": ["a", "b"], "zone_code": pd.array(["RS-3", "RS-3"], dtype="string"),
         "zone_source": ["spatial", "spatial"]},
        geometry=[box(0, 0, 10, 10), box(20, 0, 30, 10)], crs=UTM)
    pud = gpd.GeoDataFrame({"NAME": ["PUD-738"]}, geometry=[box(-5, -5, 15, 15)], crs=UTM)
    out = apply_overlay(parcels, pud, "NAME", as_code="PUD")
    assert list(out["zone_code"]) == ["PUD", "RS-3"]
    assert list(out["base_zone_code"]) == ["RS-3", "RS-3"]
    assert list(out["zone_source"]) == ["overlay", "spatial"]


def _lot(width_ft, depth_ft, angle=0.0):
    """A width x depth (feet) rectangle in UTM metres, rotated by `angle` degrees."""
    from shapely import affinity
    m = 0.3048
    return affinity.rotate(box(500_000, 4_980_000, 500_000 + width_ft * m, 4_980_000 + depth_ft * m),
                           angle, origin="centroid")


def test_lot_dimensions_from_polygons():
    """A 40 x 128 ft lot, upright and rotated 30 degrees: width 40, depth 128. An L-shaped
    lot (100 x 100 ft with a 50 x 50 corner cut out, 7,500 sq ft): its rectangle is
    100 x 100, scaled by sqrt(7,500 / 10,000) -> 86.6 x 86.6. A point gets NaN."""
    from shapely.geometry import Polygon
    from lvtbuild.parcels import lot_dimensions
    m = 0.3048
    x0, y0 = 500_000, 4_980_000
    ell = Polygon([(x0, y0), (x0 + 100 * m, y0), (x0 + 100 * m, y0 + 50 * m), (x0 + 50 * m, y0 + 50 * m),
                   (x0 + 50 * m, y0 + 100 * m), (x0, y0 + 100 * m)])
    g = gpd.GeoDataFrame(geometry=[_lot(40, 128), _lot(40, 128, 30), ell,
                                   gpd.points_from_xy([x0], [y0])[0]], crs=26915)
    d = lot_dimensions(g)
    assert d["lot_width_ft"].iloc[0] == pytest.approx(40, rel=1e-6)
    assert d["lot_depth_ft"].iloc[1] == pytest.approx(128, rel=1e-4)  # GEOS rounding on rotation
    assert d["lot_width_ft"].iloc[2] == pytest.approx(86.6025, rel=1e-4)
    assert d.iloc[3].isna().all()


def test_standardize_adds_lot_dimensions():
    raw = gpd.GeoDataFrame({"pid": ["a"], "lv": [1.0], "iv": [0.0]},
                           geometry=[_lot(40, 128)], crs=26915)
    out = standardize(raw, {"parcel_id": "pid", "land_value": "lv", "improvement_value": "iv"})
    assert out["lot_width_ft"].iloc[0] == pytest.approx(40, rel=1e-6)
    assert out["lot_area_sqft"].iloc[0] == pytest.approx(5_120, rel=1e-6)


def test_narrow_lot_fits_fewer_units_than_a_square_one():
    """5,120 sq ft, 10 ft setbacks all round, 35 ft height (walk-up at most).
    Square (71.55 ft): inside 51.55^2 = 2,657.8; walk-up gross 7,973; one stair,
    efficiency 0.82 + 194 / 2,657.8 = 0.893 -> 8 units.
    40 x 128 ft: inside 20 x 108 = 2,160; gross 6,480; efficiency capped at 0.90 -> 7."""
    rules = pd.DataFrame([{"zone_code": "MF", "multifamily_allowed": "by-right", "max_height_ft": 35,
                           "front_setback_ft": 10, "side_setback_ft": 10, "rear_setback_ft": 10}])
    square = P(lot_area_sqft=5_120)
    narrow = P(parcel_id="y", lot_area_sqft=5_120, lot_width_ft=40.0, lot_depth_ft=128.0)
    s = screen(pd.DataFrame([square, narrow]), rules, 2026).set_index("parcel_id")
    assert s.loc["x", "capacity_units"] == 8 and s.loc["y", "capacity_units"] == 7


def test_underbuilt_cutoff_is_one_and_a_half_times_land():
    """Units unknown: a building worth 1.4x its land is underbuilt (a candidate); 1.6x is
    not (default max_improvement_to_land 1.5, measured on the metro panel)."""
    s = screen(pd.DataFrame([P(improvement_value=420_000),
                             P(parcel_id="y", improvement_value=480_000)]), RULES, 2026)
    assert list(s["exclude_reason"].fillna("candidate")) == ["candidate", "not_underbuilt"]
