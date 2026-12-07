"""Metro panel pieces: roll standardization, planned-land-use zoning, apartment tax
rates, and the fit with city and year terms."""

import geopandas as gpd
import numpy as np
import pandas as pd
import pytest
from shapely.geometry import box

from lvtbuild import metro
from lvtbuild.assumptions import DEFAULT


def raw_roll():
    rows = [
        # pin, city, class, land, bldg, total, units, tax, acres, exempt
        ("1", "Edina", "100 Res 1 unit", 200_000, 300_000, 500_000, None, 6_000, 0.2, "N"),
        ("2", "Edina", "4A APARTMENT 4 OR MORE UNITS", 1e6, 9e6, 1e7, 40, 180_000, 1.0, "N"),
        ("3", "Edina", "Apartment", 1e6, None, 6e6, None, 120_000, 1.0, "N"),
        ("4", "Edina", "4D QUAL LOW INC RENTAL HOUSING <= LIMIT", 1e6, 5e6, 6e6, None, 30_000, 1.0, "N"),
        ("5", "Edina", "Condominium (also Market Rate Cooperative)", 1_000, 200_000, 201_000, None, 3_000, 0.0, "N"),
        ("6", "Edina", "5E CHURCH", 500_000, 2e6, 2.5e6, None, 0, 2.0, "N"),
        ("7", "Edina", "Double Bungalow", 150_000, 250_000, 400_000, None, 5_000, 0.25, "N"),
        ("8", "Edina", "Vacant Land - Apartment", 800_000, 0, 800_000, None, 16_000, 2.0, "N"),
        (None, "Edina", "Residential", 1, 1, 2, None, 0, 0.1, "N"),
    ]
    df = pd.DataFrame(rows, columns=["COUNTY_PIN", "CTU_NAME", "USECLASS1", "EMV_LAND", "EMV_BLDG",
                                     "EMV_TOTAL", "NUM_UNITS", "TOTAL_TAX", "ACRES_POLY", "TAX_EXEMPT"])
    df["county"] = "Hennepin"
    df["ZIP"] = "55424"
    df["ACRES_DEED"] = None
    df["YEAR_BUILT"] = 1990
    df["lon"] = -93.35 + np.arange(len(df)) * 1e-3
    df["lat"] = 44.9
    return df


@pytest.fixture(scope="module")
def roll():
    return metro.standardize_roll(raw_roll(), 2023).set_index("parcel_id")


def test_standardize_ids_values_and_units(roll):
    assert "Hennepin:1" in roll.index and len(roll) == 8          # row without a PIN dropped
    assert roll.loc["Hennepin:1", "existing_units"] == 1           # from the class
    assert roll.loc["Hennepin:7", "existing_units"] == 2
    assert roll.loc["Hennepin:2", "existing_units"] == 40          # the roll's count wins
    assert pd.isna(roll.loc["Hennepin:3", "existing_units"])       # unknown apartment
    assert roll.loc["Hennepin:3", "improvement_value"] == 5e6      # total - land
    assert roll.loc["Hennepin:2", "lot_area_sqft"] == 43_560
    assert roll.loc["Hennepin:1", "tax_rate"] == pytest.approx(12.0)


def test_standardize_flags(roll):
    assert roll.loc["Hennepin:4", "is_subsidized"] and not roll.loc["Hennepin:2", "is_subsidized"]
    assert roll.loc["Hennepin:5", "is_condo"]
    assert roll.loc["Hennepin:6", "is_exempt"] and not roll.loc["Hennepin:1", "is_exempt"]
    assert roll.loc["Hennepin:2", "is_apartment"] and roll.loc["Hennepin:3", "is_apartment"]
    assert not roll.loc["Hennepin:8", "is_apartment"]               # vacant apartment land


def test_apartment_rates(roll):
    """Market-rate apartments: 2 (18.0 per $1,000) and 3 (20.0); 4 (4d) left out.
    Fewer than 5 parcels -> no city figure; county and metro medians are 19.0."""
    by_city, by_county, metro_rate = metro.apartment_rates(roll.reset_index())
    assert by_city.empty
    assert by_county["Hennepin"] == pytest.approx(19.0) and metro_rate == pytest.approx(19.0)
    by_city, _, _ = metro.apartment_rates(roll.reset_index(), min_parcels=2)
    assert by_city["Edina"] == pytest.approx(19.0)


def test_plu_zone():
    """Two planned areas: VERYHIGH up to 30 units/acre (apartments) and LOW up to 12
    (single-family, not apartments despite the 12). Parcels at x=5 and x=15."""
    parcels = gpd.GeoDataFrame({"parcel_id": ["a", "b", "c"]},
                               geometry=gpd.points_from_xy([5, 15, 50], [5, 5, 5]), crs=26915)
    plu = gpd.GeoDataFrame({"OBJECTID": [1, 2], "METC_MAXD": [30.0, 12.0],
                            "HSGDEN_RNG": ["VERYHIGH", "LOW"]},
                           geometry=[box(0, 0, 10, 10), box(10, 0, 20, 10)], crs=26915)
    code, rules = metro.plu_zone(parcels, plu)
    assert list(code.fillna("none")) == ["PLU:1", "PLU:2", "none"]
    r = rules.set_index("zone_code")
    assert r.loc["PLU:1", "multifamily_allowed"] == "by-right"
    assert r.loc["PLU:1", "max_density_du_per_acre"] == 30.0
    assert r.loc["PLU:2", "multifamily_allowed"] == "no"


def test_city_zone_prefixes_codes():
    parcels = gpd.GeoDataFrame({"parcel_id": ["a"]}, geometry=gpd.points_from_xy([5], [5]), crs=26915)
    layer = gpd.GeoDataFrame({"zone_code": ["RM2"]}, geometry=[box(0, 0, 10, 10)], crs=26915)
    rules = pd.DataFrame({"zone_code": ["RM2"], "multifamily_allowed": ["by-right"]})
    code, r = metro.city_zone(parcels, layer, rules, "st_paul|")
    assert code.iloc[0] == "st_paul|RM2" and r["zone_code"].iloc[0] == "st_paul|RM2"


def simulated_panel(slope=0.25, n=200_000, seed=7):
    """Two cities with different levels, two years, true slope 0.25 per point,
    vacant +0.8, log size +0.5. Margins are drawn so higher-margin parcels are also
    more often vacant (the confounding the site terms are there for). Chances are kept
    small (well under 5%), as in real yearly building, where a Poisson fit of a
    yes/no outcome is unbiased."""
    rng = np.random.default_rng(seed)
    city = rng.choice(["A", "B"], n)
    year = rng.choice([2021, 2022], n)
    vacant = rng.random(n) < 0.3
    margin = rng.normal(-2, 2, n) + 1.5 * vacant          # points
    units = rng.integers(4, 200, n)
    eta = (-7.5 + 0.7 * (city == "B") - 0.4 * (year == 2022) + slope * np.clip(margin, -6, 4)
           + 0.8 * vacant + 0.5 * np.log(units))
    built = rng.random(n) < np.exp(eta)
    roc = DEFAULT.roc_threshold + margin / 100
    return pd.DataFrame({"parcel_id": np.arange(n).astype(str), "city": city, "year": year,
                         "roc": roc, "model_units": units, "vacant": vacant.astype(float),
                         "built": built.astype(float)})


def test_fit_panel_recovers_slope_with_city_and_year_terms():
    fit, facts = metro.fit_panel(simulated_panel(), DEFAULT)
    assert facts["cities"] == 2 and facts["years"] == [2021, 2022]
    assert abs(fit.slope - 0.25) < 2.5 * fit.se
    assert abs(fit.covariates["vacant"]["coef"] - 0.8) < 2.5 * fit.covariates["vacant"]["se"]
    assert abs(fit.covariates["city:B"]["coef"] - 0.7) < 2.5 * fit.covariates["city:B"]["se"]


def test_fit_panel_drops_cities_without_building():
    p = simulated_panel()
    extra = p.iloc[:500].assign(city="C", built=0.0, parcel_id=lambda d: "c" + d["parcel_id"])
    fit, facts = metro.fit_panel(pd.concat([p, extra]), DEFAULT)
    assert facts["dropped_cities_no_building"] == 1 and facts["dropped_observations"] == 500
    assert "city:C" not in fit.covariates


def test_impute_land_values_for_untaxed_land():
    """Target T (exempt, no land value, 10,000 sq ft) at the origin. Taxable neighbors
    within 300 m at $10, $20, $30, $40 a sq ft, plus one at $1,000 a sq ft 500 m away
    (outside the radius) and an exempt neighbor (not a donor). With k = 3: nearest three
    are $10, $20, $30 -> median $20 -> $200,000. U, 5 km away, has no donor: NaN."""
    rows = [("T", 0, 0, True, 0, 10_000), ("a", 50, 0, False, 50_000, 5_000),
            ("b", 100, 0, False, 100_000, 5_000), ("c", 150, 0, False, 150_000, 5_000),
            ("d", 250, 0, False, 200_000, 5_000), ("far", 500, 0, False, 5_000_000, 5_000),
            ("x", 20, 0, True, 900_000, 5_000), ("U", 5_000, 0, True, 0, 8_000)]
    g = gpd.GeoDataFrame({"parcel_id": [r[0] for r in rows],
                          "is_exempt": pd.array([r[3] for r in rows], dtype="boolean"),
                          "land_value": [float(r[4]) for r in rows],
                          "lot_area_sqft": [float(r[5]) for r in rows]},
                         geometry=gpd.points_from_xy([r[1] for r in rows], [r[2] for r in rows]),
                         crs=26915)
    targets = g["parcel_id"].isin(["T", "U"])
    v = metro.impute_land_values(g, targets, k=3).rename(index=dict(zip(g.index, g["parcel_id"])))
    assert v["T"] == pytest.approx(200_000) and np.isnan(v["U"])
    v4 = metro.impute_land_values(g, targets, k=10).rename(index=dict(zip(g.index, g["parcel_id"])))
    assert v4["T"] == pytest.approx(25 * 10_000)   # all four within 300 m: median $25
