"""Neighborhood rents and parking, with hand-checked numbers.

Uses the synthetic city from test_run_city: parcel A alone, base costs:
  TDC 8,400,000 baseline / 8,300,000 reform; NOI before tax 222.3 x rent.
"""

import pandas as pd
import pytest

from lvtbuild.rents import parcel_rents
from lvtbuild.run import run_city

from test_run_city import BASE, CONFIG, COSTS, RULES, parcels


def test_parcel_rents_scale_and_clip():
    bg = pd.Series({"A": 1000, "B": 2000, "C": 400, "D": -666666666})
    # Reference = median of valid block groups (1000, 2000, 400) = 1000.
    # A: 1.0; B: 2.0 clipped to 1.25; C: 0.4 clipped to 0.9; D and missing: city rent.
    rent, source = parcel_rents(pd.Series(["A", "B", "C", "D", None]), bg, 1_500)
    assert list(rent) == pytest.approx([1_500, 1_875, 1_350, 1_500, 1_500])
    assert list(source) == ["block_group", "block_group", "block_group", "city", "city"]


def test_parcel_rents_with_given_reference():
    rent, _ = parcel_rents(pd.Series(["A"]), pd.Series({"A": 1000}), 1_500, reference_rent=2_000)
    assert rent.iloc[0] == pytest.approx(1_350)  # 0.5 clipped to 0.9


def test_low_rent_neighborhood_kills_project():
    df = parcels()
    df["block_group"] = ["BG1", "BG2", "BG3", "BG2", "BG2", "BG2"]
    bg_rents = pd.Series({"BG1": 500, "BG2": 1000, "BG3": 1000})  # median 1000
    r = run_city(df, RULES, CONFIG, COSTS, bg_rents=bg_rents, base=BASE)
    a = r.parcels.set_index("parcel_id").loc["A"]
    # rent 2,800 x 0.9 = 2,520: ROC 4.67% -> 5.56%, still short of 6%
    assert a["rent_per_unit_month"] == pytest.approx(2_800 * 0.9)
    assert a["rent_source"] == "block_group"
    assert not a["newly_feasible"]


def test_parking_minimum_picks_surface_walkup_and_kills_project():
    """1 space per unit in zone MF (60 ft, 60% coverage), 10,000 sq ft lot.
    NOI before tax per unit: 2,800 x 12 x 0.95 x 0.65 = 20,748.
    Best option is a walk-up parking on the surface: 10,000 / (800/0.82/3 + 330)
      = 15.3 -> 15 units, 14,634 sq ft, 15 spaces at $10,000.
      Baseline: building 14,634 x 200 x 1.35 = 3,951,220; TDC 3,951,220 + 150,000
        + 300,000 = 4,401,220; tax 20 x 4,251,220 / 1000 = 85,024;
        ROC (311,220 - 85,024) / 4,401,220 = 5.14%.
      Reform: tax 18,000 + 39,512 = 57,512; price 200,000; TDC 4,301,220;
        ROC (311,220 - 57,512) / 4,301,220 = 5.90%, still below 6%.
    (Mid-rise with 30 structured spaces: 4.83% / 5.63%.)
    """
    rules = RULES.copy()
    rules["parking_per_unit"] = [1.0, None]
    r = run_city(parcels(), rules, CONFIG, COSTS, base=BASE)
    a = r.parcels.set_index("parcel_id").loc["A"]
    assert (a["prototype"], a["parking_type"], a["units"], a["parking_spaces"]) == (
        "walk-up", "surface", 15, 15)
    building = 15 * 800 / 0.82 * 200 * 1.35
    assert a["roc_baseline"] == pytest.approx(
        (311_220 - 20 * (300_000 + building) / 1000) / (building + 150_000 + 300_000))
    assert a["roc_policy"] == pytest.approx(
        (311_220 - 18_000 - 10 * building / 1000) / (building + 150_000 + 200_000))
    assert a["roc_baseline"] == pytest.approx(0.0514, abs=1e-4)
    assert a["roc_policy"] == pytest.approx(0.0590, abs=1e-4)
    assert not a["newly_feasible"]


def test_no_parking_rule_means_no_spaces():
    a = run_city(parcels(), RULES, CONFIG, COSTS, base=BASE).parcels.set_index("parcel_id").loc["A"]
    assert a["parking_spaces"] == 0 and a["newly_feasible"]


def test_parse_summary_file(tmp_path):
    from lvtbuild.rents import parse_summary_file
    f = tmp_path / "b25064.dat"
    f.write_text("GEO_ID|B25064_E001|B25064_M001\n"
                 "0100000US|1413|2\n"
                 "1500000US040130101021|-666666666|-222222222\n"
                 "1500000US040130101022|1250|90\n"
                 "1500000US060370101011|2000|50\n")
    s = parse_summary_file(f, "04013")
    assert list(s.index) == ["040130101021", "040130101022"]
    assert s.isna().tolist() == [True, False] and s.iloc[1] == 1250


def test_match_report_is_json_safe():
    import json
    from lvtbuild.zoning import match_report
    rep = match_report(pd.Series(["A", None]), pd.DataFrame({"zone_code": ["A"]}))
    json.dumps(rep)
    assert rep["top_unmatched"] == {"<missing>": 1}


# --- ZIP-code rents (Zillow ZORI) ---------------------------------------------

def zip_city():
    """A sits in tract 01001000100 (mostly ZIP 11111); B carries its own ZIP 22222;
    D (30 homes) is in tract 01001000200, ZIP 11111."""
    from lvtbuild.rents import ZipRents
    df = parcels()
    df["block_group"] = ["010010001001", None, None, "010010002001", None, None]
    df["zip_code"] = [None, "22222-1234", None, None, None, None]
    df["existing_units"] = pd.array([pd.NA, 10, pd.NA, 30, pd.NA, pd.NA], dtype="Int64")
    zr = ZipRents(rents=pd.Series({"11111": 1000.0, "22222": 2000.0}), month="2026-10-31",
                  tract_zip=pd.Series({"01001000100": "11111", "01001000200": "11111"}))
    return df, zr


def test_zip_reference_is_home_weighted():
    df, zr = zip_city()
    # B: 10 homes at 2,000; D: 30 homes at 1,000 -> (20,000 + 30,000) / 40 = 1,250
    assert zr.for_city(df).reference == pytest.approx(1_250)
    assert list(zr.parcel_zips(df)) == ["11111", "22222", pd.NA, "11111", pd.NA, pd.NA]


def test_zip_rents_scale_the_city_rent():
    df, zr = zip_city()
    r = run_city(df, RULES, CONFIG, COSTS, base=BASE, zip_rents=zr).parcels.set_index("parcel_id")
    # A: 1,000 / 1,250 = 0.8 -> 2,800 x 0.8 = 2,240
    assert r.loc["A", "rent_per_unit_month"] == pytest.approx(2_240)
    assert r.loc["A", "rent_source"] == "zip"
    assert r.loc["E", "rent_source"] == "city"  # no tract, no ZIP


def test_zip_rents_clip_and_keep_city_reference_on_a_subset():
    df, zr = zip_city()
    zr = zr.for_city(df)  # reference 1,250 from the whole city
    sub = df[df["parcel_id"] == "A"].copy()
    sub["block_group"] = None
    sub["zip_code"] = "22222"
    r = run_city(sub, RULES, CONFIG, COSTS, base=BASE, zip_rents=zr).parcels
    # 2,000 / 1,250 = 1.6, clipped to 1.5 -> 4,200 (not 1.0 from a subset-only reference)
    assert r["rent_per_unit_month"].iloc[0] == pytest.approx(4_200)


def test_parse_zori_and_tract_zip(tmp_path):
    from lvtbuild.rents import parse_tract_zip, parse_zori
    z = tmp_path / "zori.csv"
    z.write_text("RegionID,SizeRank,RegionName,RegionType,2026-09-30,2026-10-31\n"
                 "1,1,1234,zip,900,950\n2,2,22222,zip,1500,\n")
    s, month = parse_zori(z)
    assert month == "2026-10-31" and s.to_dict() == {"01234": 950.0}
    assert parse_zori(z, "2026-09-30")[0].to_dict() == {"01234": 900.0, "22222": 1500.0}
    t = tmp_path / "rel.txt"
    t.write_text("﻿GEOID_ZCTA5_20|GEOID_TRACT_20|AREALAND_PART\n"
                 "|01001000100|5\n11111|01001000100|10\n22222|01001000100|30\n"
                 "33333|01001000200|7\n", encoding="utf-8")
    assert parse_tract_zip(t).to_dict() == {"01001000100": "22222", "01001000200": "33333"}
