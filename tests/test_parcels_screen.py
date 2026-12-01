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
    (dict(improvement_value=400_000), "not_underbuilt"),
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
