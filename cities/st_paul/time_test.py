"""Backtest over time for Saint Paul: the model as of the 2021 roll vs what was built 2021-2025.

Runs the notebook's setup cells to get today's parcels (`parcels`), rules, config, costs and
rents, then prepares the 2021 roll the same way and calls the shared
`lvtbuild.timetest.time_backtest`.

Earlier roll: Metropolitan Council regional parcels 2021, Ramsey County layer
(Parcels_2021/FeatureServer/4), `CTU_NAME='Saint Paul'`; market values as of January 2020
(MKT_YEAR 2020), taxes payable 2021, polygons. Its fields are renamed to today's Ramsey
column names and run through the notebook's own derivation cell (categories, units, condo,
exempt, tax class, subsidy, projects) and today's FIELDS mapping:

- ParcelID <- COUNTY_PIN (12 digits, same format as today; road/water rows without a PIN dropped)
- EMVLand1 / EMVBuilding1 / EMVTotal <- EMV_LAND / EMV_BLDG / EMV_TOTAL
- YearBuilt <- YEAR_BUILT, LivingUnit <- NUM_UNITS
- TaxCapacity: TAX_CAPAC is empty in the 2021 layer. Today's class rate (TaxCapacity / EMVTotal)
  for the same parcel ID x the 2021 EMV, only for parcels not rebuilt since 2021; it drives the
  tax class and the class 4d(1) affordable (subsidized) flag, so both are today's for those parcels.
- ParcelSquareFeet <- ACRES_POLY (else ACRES_DEED) x 43,560
- TaxExemptYN <- TAX_EXEMPT, HomesteadYN <- HOMESTEAD (Yes/Fractional/No -> Y/P/N)
- OwnerName <- OWNER_NAME; EMVTotal1 / TotalTax1 <- EMV_TOTAL / TOTAL_TAX
- LandUseCodeDescription <- DWELL_TYPE (the same county code list as today's description for
  residential parcels). Where DWELL_TYPE is empty (commercial, industrial, exempt), today's
  description for the same parcel ID is used if that parcel has not been rebuilt since 2021;
  otherwise USECLASS1 (upper-cased) stands in.
- TIFDistrict: not in the 2021 layer. Today's value for the same parcel ID, only for parcels not
  rebuilt since 2021 (a TIF district created for a later project would otherwise mark its
  pre-project site subsidized).
- YEAR_BUILT >= 2021 (attributes newer than the Jan 2020 values): year built and units blanked.

Zoning: the map and rules in force in 2021 (`zoning/as_of_2021/`). Map: the city's archived
Principal Zoning layer of 2021-02-19 (PrincipalZoning_OverTime/FeatureServer/5), cached as
data/stpaul_zoning_2021.gpq. The next change, Ord 23-43 (H1/H2 replaced RL-RT2), took effect
2023-11-26, so rules_until=2023.

    python time_test.py      (from cities/st_paul)
"""

import json
import sys
import time
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
START = 2021
URL_2021 = "https://arcgis.metc.state.mn.us/data1/rest/services/parcels/Parcels_2021/FeatureServer/4"
ZONING_URL_2021 = ("https://services1.arcgis.com/9meaaHE3uiba0zr8/arcgis/rest/services/"
                   "PrincipalZoning_OverTime/FeatureServer/5")   # "Principal Zoning - February 19th, 2021"
RULES_UNTIL = 2023   # Ord 23-43, effective 2023-11-26
# Ford districts: their 2021 table (before Ord 21-35, 10-13-21) wasn't found; left out.
ZONES_UNKNOWN = ["F1", "F2", "F3", "F4", "F5", "F6"]
SQFT_PER_ACRE = 43560.0

# Stand-ins (today's description wording) for rebuilt parcels without a 2021 DWELL_TYPE.
USECLASS_TO_DESC = {
    "RES 1 UNIT": "SINGLE FAMILY DWELLING, PLATT",
    "RES 2-3 UNITS": "TWO FAMILY DWELLING - UP/DWN",
    "RES V LAND": "RESIDENTIAL, VACANT LAND, LOT",
}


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


def notebook_cell(containing: str) -> str:
    nb = json.loads((HERE / "model.ipynb").read_text(encoding="utf-8"))
    for cell in nb["cells"]:
        src = "".join(cell["source"])
        if cell["cell_type"] == "code" and containing in src:
            return src
    raise KeyError(containing)


def download_2021() -> gpd.GeoDataFrame:
    path = HERE / "data" / "metc_parcels_2021_stpaul.gpq"
    if path.exists():
        return gpd.read_parquet(path)
    import requests
    feats, off = [], 0
    while True:
        for attempt in range(5):
            try:
                r = requests.get(URL_2021 + "/query", timeout=180, params=dict(
                    where="CTU_NAME='Saint Paul'", outFields="*", outSR=4326, f="geojson",
                    resultOffset=off, resultRecordCount=2000, orderByFields="OBJECTID"))
                d = r.json()
                break
            except Exception as e:
                print("retry", e)
                time.sleep(3)
        fs = d.get("features", [])
        feats += fs
        off += len(fs)
        if len(fs) < 2000:
            break
    g = gpd.GeoDataFrame.from_features(feats, crs="EPSG:4326")
    g.to_parquet(path)
    return g


def zoning_2021() -> gpd.GeoDataFrame:
    """The Principal Zoning layer as archived on 2021-02-19 (cached under data/)."""
    path = HERE / "data" / "stpaul_zoning_2021.gpq"
    if path.exists():
        z = gpd.read_parquet(path)
    else:
        import requests
        feats, off = [], 0
        while True:
            d = requests.get(ZONING_URL_2021 + "/query", timeout=180, params=dict(
                where="1=1", outFields="*", outSR=4326, f="geojson", resultOffset=off,
                resultRecordCount=2000, orderByFields="OBJECTID")).json()
            fs = d.get("features", [])
            feats += fs
            off += len(fs)
            if len(fs) < 2000:
                break
        z = gpd.GeoDataFrame.from_features(feats, crs="EPSG:4326")
        z.to_parquet(path)
    z = z.to_crs(26915)
    z["geometry"] = z.geometry.make_valid()
    z["zone_code"] = z["Zoning"].astype("string").str.strip()
    return z


def roll_2021(ns: dict) -> gpd.GeoDataFrame:
    a = download_2021()
    a = a[a["COUNTY_PIN"].astype("string").str.fullmatch(r"\d{12}").fillna(False)]
    a = a.drop_duplicates("COUNTY_PIN").reset_index(drop=True)

    # Today's description / TIF for the same parcel, only where not rebuilt since START.
    now = ns["raw"].drop_duplicates("ParcelID").set_index("ParcelID")
    pid = a["COUNTY_PIN"].astype(str)
    yb_now = pid.map(now["year_built_clean"])
    not_rebuilt = pid.isin(now.index) & ~(yb_now >= START).fillna(False)
    desc_now = pid.map(now["LandUseCodeDescription"]).where(not_rebuilt)
    tif_now = pid.map(now["TIFDistrict"]).where(not_rebuilt)
    import stp_classes as stp
    cr_now = pid.map(stp.class_rate_pct(ns["raw"]).set_axis(ns["raw"]["ParcelID"]).groupby(level=0).first())
    tax_capac = (cr_now.where(not_rebuilt) / 100 * pd.to_numeric(a["EMV_TOTAL"], errors="coerce"))

    uc = a["USECLASS1"].fillna("").str.upper().str.strip()
    desc = a["DWELL_TYPE"].astype("string").str.strip().replace("", pd.NA)
    desc = desc.fillna(desc_now.astype("string")).fillna(uc.map(USECLASS_TO_DESC).astype("string"))
    desc = desc.fillna(uc.astype("string"))

    acres = pd.to_numeric(a["ACRES_POLY"], errors="coerce").where(lambda s: s > 0)
    acres = acres.fillna(pd.to_numeric(a["ACRES_DEED"], errors="coerce").where(lambda s: s > 0))
    r = gpd.GeoDataFrame({
        "ParcelID": pid,
        "LandUseCodeDescription": desc,
        "EMVLand1": a["EMV_LAND"], "EMVBuilding1": a["EMV_BLDG"], "EMVTotal": a["EMV_TOTAL"],
        "EMVTotal1": a["EMV_TOTAL"], "TotalTax1": a["TOTAL_TAX"],
        "YearBuilt": a["YEAR_BUILT"], "LivingUnit": a["NUM_UNITS"],
        "ParcelSquareFeet": acres * SQFT_PER_ACRE,
        "TaxExemptYN": a["TAX_EXEMPT"],
        "HomesteadYN": a["HOMESTEAD"].map({"Yes": "Y", "Fractional": "P", "No": "N"}),
        "TaxCapacity": tax_capac,
        "TIFDistrict": tif_now,
        "OwnerName": a["OWNER_NAME"],
        "USECLASS1": a["USECLASS1"],
    }, geometry=a.geometry, crs=a.crs)
    # Building attributes in this layer are newer than its values (Jan 2020): buildings finished
    # in START already carry their year built and units. As in roll_from_earlier_values, a
    # building finished in or after START didn't exist then: year built and units set unknown.
    since = (pd.to_numeric(r["YearBuilt"], errors="coerce") >= START).fillna(False)
    r.loc[since, ["YearBuilt", "LivingUnit"]] = np.nan
    print("2021 parcels with a building dated", START, "or later (blanked):", int(since.sum()))
    r = r.sort_values("ParcelID").reset_index(drop=True)

    # The notebook's own derivation cell, run on the 2021 frame.
    cell = notebook_cell("def categorize(")
    sub = {**ns, "raw": r}
    exec(compile(cell, "model.ipynb[derive, 2021]", "exec"), sub)
    print("2021 description source: DWELL_TYPE", int(a["DWELL_TYPE"].notna().sum()),
          "| today's (not rebuilt)", int((a["DWELL_TYPE"].isna() & desc_now.notna()).sum()),
          "| USECLASS1", int((a["DWELL_TYPE"].isna() & desc_now.isna()).sum()))
    return sub["raw"]


def main():
    sys.path.insert(0, str(HERE))
    import os
    os.chdir(HERE)
    ns = notebook_setup()
    from lvtbuild.parcels import standardize, lot_area_from_geometry
    from lvtbuild.timetest import time_backtest, write_time_test
    from lvtbuild.zoning import join_zoning, match_report, load_rules

    raw = roll_2021(ns)
    print("2021 roll:", len(raw), "parcels; categories:")
    print(raw["category"].value_counts().to_string())
    then = standardize(raw, ns["FIELDS"])
    miss = then["lot_area_sqft"].isna() & then.geometry.notna()
    if miss.any():
        then.loc[miss, "lot_area_sqft"] = lot_area_from_geometry(then.loc[miss])
    rules_then = load_rules(ns["CITY"], as_of=START)
    then = join_zoning(then, zoning_2021(), zone_field="zone_code")
    print("2021 zone match (2021 map and rules):",
          round(match_report(then["zone_code"], rules_then)["matched_share"], 4))

    from lvt.census_utils import match_to_census_blockgroups
    has = then.geometry.notna()
    j = match_to_census_blockgroups(then.loc[has, ["geometry"]].to_crs(4326),
                                    ns["bgs"][["std_geoid", "geometry"]], join_type="left")
    j = j[~j.index.duplicated()]
    then["block_group"] = j["std_geoid"].reindex(then.index).astype("string")

    now = ns["parcels"]
    print("sanity: parcels then/now", len(then), len(now),
          "| land $bn", round(then["land_value"].sum() / 1e9, 2), round(now["land_value"].sum() / 1e9, 2),
          "| bldg $bn", round(then["improvement_value"].sum() / 1e9, 2),
          round(now["improvement_value"].sum() / 1e9, 2),
          "| 2021 ids found today", round(then["parcel_id"].isin(now["parcel_id"]).mean(), 4))

    end = ns["config"].year - 1
    tt = time_backtest(then, now, rules_then, ns["config"], ns["costs"],
                       start_year=START, end_year=end, zip_rents=ns["zip_rents"],
                       bg_rents=ns["bg_rents"], zoning_as_of=START, rules_until=RULES_UNTIL,
                       zones_unknown=ZONES_UNKNOWN)
    out = write_time_test(tt, HERE / "outputs" / "time_test", title=ns["config"].name)
    print(out.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
