"""Backtest over time for Minneapolis: the model as of the 2021 roll vs what was built 2021-2025.

Runs the notebook's setup cells to get today's parcels (`parcels`), rules, config, costs and
rents, then prepares the city's 2021 assessor roll (Assessors_Parcel_Data_2021, values as of
January 2021) the same way and calls the shared `lvtbuild.timetest.time_backtest`.

2021 roll differences from today's: field names; no polygons, so every earlier parcel is a
point from its assessor X/Y (same affine fit as the notebook), which is enough for zoning,
block groups and matching to new buildings; tax class and the subsidized flag use today's
county property type for the same PID (the 2021 county layer isn't published).

Zoning is the start-year setup (zoning/as_of_2021/, built by build_zoning_2021.py): the
pre-2023 primary district from the 2021 roll's ZONING field plus the built form overlay
in force from 2021-01-01. Those rules were replaced by the Land Use Rezoning Study on
2023-07-01 (rules_until=2023). Industrial zones are left out (zones_unknown): the IL
Industrial Living overlay allowed housing on some of that land and its 2021 map wasn't found.

    python time_test.py      (from cities/minneapolis)
"""

import json
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
START, END = 2021, 2025
CITY = "minneapolis"
RULES_UNTIL = 2023  # Land Use Rezoning Study, effective 2023-07-01
ZONES_UNKNOWN = ["I1_*", "I2_*", "I3_*"]  # IL overlay: 2021 map and rules not found
URL_2021 = ("https://services.arcgis.com/afSMGVsC7QlRK1kZ/arcgis/rest/services/"
            "Assessors_Parcel_Data_2021/FeatureServer/0/query")


def notebook_setup() -> dict:
    """Execute the notebook's code cells up to (not including) the model run."""
    nb = json.loads((HERE / "model.ipynb").read_text(encoding="utf-8"))
    ns: dict = {}
    for cell in nb["cells"]:
        if cell["cell_type"] != "code":
            continue
        src = "".join(cell["source"])
        if "run_city(" in src:
            break
        exec(compile(src, "model.ipynb", "exec"), ns)
    return ns


def roll_2021(ns: dict) -> gpd.GeoDataFrame:
    import mpls_data
    path = HERE / "data" / "assessor_2021.parquet"
    if path.exists():
        a = pd.read_parquet(path)
    else:
        a = mpls_data._page_json(URL_2021, "1=1", "*", 1000, "FID")
        a.to_parquet(path)

    # One record per building, as in 2026: collapse to one row per parcel.
    a = a.sort_values(["PIN", "TOTAL_UNITS", "YEARBUILT"], ascending=[True, False, False])
    tot_units = a.groupby("PIN")["TOTAL_UNITS"].sum()
    a = a.drop_duplicates("PIN").set_index("PIN")
    a["TOTAL_UNITS"] = tot_units
    a = a.reset_index()

    # Points from assessor X/Y with the notebook's affine fit (Hennepin feet -> UTM 15N).
    cx, cy = ns["cx"], ns["cy"]
    ok = a["X"].between(4e5, 7e5) & a["Y"].between(5e4, 3e5)
    B = np.c_[a["X"], a["Y"], np.ones(len(a))]
    geom = gpd.points_from_xy(B @ cx, B @ cy)
    raw = gpd.GeoDataFrame(a, geometry=geom, crs=26915)
    raw.loc[~ok, "geometry"] = None
    raw = raw.to_crs(ns["parcels"].crs)

    # Today's county type for the same PID (tax class, subsidized flag).
    geo = ns["geo"].set_index("PID")["PR_TYP_NM1"]
    pid = raw["PIN"].str.strip().str.lstrip("pP")
    county_type = pid.map(geo)

    pt = raw["PRIMARY_PROP_TYPE"].fillna("").str.upper()
    raw["is_exempt"] = raw["IS_EXEMPT"].fillna("").str.upper().eq("EXEMPT")
    raw["is_condo"] = pt.str.contains("CONDO|CO-OP|COOPERATIVE")
    hs = raw["IS_HOMESTEAD"].fillna("").str.upper().eq("HOMESTEADED").map({True: "Y", False: "N"})
    raw["tax_class"] = ns["tax_classes"].tax_class(county_type, hs)
    raw["is_subsidized"] = county_type.fillna("").str.upper().eq("LOW INCOME RENTAL")
    raw["lot_sqft"] = pd.to_numeric(raw["PARCEL_AREA_SQFT"], errors="coerce").where(lambda s: s > 0)
    raw["year_built"] = pd.to_numeric(raw["YEARBUILT"], errors="coerce").where(lambda s: s > 1800)
    tot = pd.to_numeric(raw["TOTAL_UNITS"], errors="coerce")
    by_type = pd.Series(np.nan, index=raw.index)
    by_type[pt.str.contains("RES 1 UNIT|RESIDENTIAL 1 UNIT|^RESIDENTIAL$|TOWNHOUSE|FRATERNITY")] = 1
    by_type[pt.str.contains("2 UNIT|DUPLEX")] = 2
    by_type[pt.str.contains("3 UNIT|TRIPLEX")] = 3
    by_type[pt.str.startswith("VACANT LAND")] = 0
    raw["units"] = tot.where(tot > 0, by_type)
    return raw


def main():
    sys.path.insert(0, str(HERE))
    import os
    os.chdir(HERE)
    ns = notebook_setup()
    from lvtbuild.parcels import standardize
    from lvtbuild.timetest import time_backtest, write_time_test
    from lvtbuild.zoning import join_zoning, load_rules, match_report

    raw = roll_2021(ns)
    print("2021 roll:", len(raw), "parcels; property types:")
    print(raw["PRIMARY_PROP_TYPE"].value_counts().head(10).to_string())
    fields = {**ns["FIELDS"], "land_value": "LANDVALUE", "improvement_value": "BLDGVALUE",
              "land_use": "PRIMARY_PROP_TYPE"}
    then = standardize(raw, fields)
    then["project_id"] = pd.Series(pd.NA, index=then.index, dtype="string")
    import build_zoning_2021 as bz
    zc = bz.zone_codes(then, raw["ZONING"])
    then["zone_code"] = zc["zone_code"]
    then = join_zoning(then)
    print("2021 primary district source:", zc["primary_source"].value_counts(dropna=False).to_dict())
    rules_then = load_rules(CITY, as_of=START)
    print("2021 zone match:", round(match_report(then["zone_code"], rules_then)["matched_share"], 4))
    from lvt.census_utils import match_to_census_blockgroups
    has = then.geometry.notna()
    j = match_to_census_blockgroups(then.loc[has, ["geometry"]].to_crs(4326), ns["bgs"], join_type="left")
    j = j[~j.index.duplicated()]
    then["block_group"] = j["std_geoid"].reindex(then.index).astype("string")

    tt = time_backtest(then, ns["parcels"], rules_then, ns["config"], ns["costs"],
                       start_year=START, end_year=END, zip_rents=ns["zip_rents"],
                       zoning_as_of=START, rules_until=RULES_UNTIL, zones_unknown=ZONES_UNKNOWN)
    out = write_time_test(tt, HERE / "outputs" / "time_test", title=ns["config"].name)
    print(out.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
