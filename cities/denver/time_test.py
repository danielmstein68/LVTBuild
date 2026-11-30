"""Backtest over time for Denver: the model as of the 2020 roll vs what was built 2021-2025.

Runs the notebook's setup cells to get today's parcels (`parcels`), rules, config, costs and
rents, then prepares an earlier copy of the city's parcel layer the same way and calls the
shared `lvtbuild.timetest.time_backtest`.

Earlier roll: a public copy of ODC_PROP_PARCELS_A published in October 2020 (owned by a
student ArcGIS account, so it is cached in data/parcels_2020.parquet on first run). Values are
the 2019 reappraisal (actual value as of the January 2020 roll), so START = 2021. Field names
are truncated to 10 characters; everything else is today's mapping:
    APPRAISED_ land, APPRAISED1 improvement, APPRAISE_1 total, ASSESSED_T assessed (local),
    EXEMPT_AMT, TAXABLE_AM, RES_ORIG_Y / COM_ORIG_Y year built, TOT_UNITS, LAND_AREA,
    D_CLASS_CN class, PROP_CLASS, OWNER_NAME.
Differences from today's notebook:
- tax class: each PROP_CLASS code gets today's class (from today's layer's median assessment
  ratio per code); Colorado's 2020 nonresidential rate (29%) would otherwise put every code in
  the 26% class. Codes not in today's layer fall back to today's class for the same parcel.
- zoning: today's map, i.e. today's ZONE_10 for the same SCHEDNUM; parcels not in today's roll
  get the zone of today's parcel under their interior point; the rest keep the 2020 ZONE_10.

    python time_test.py      (from cities/denver)
"""

import json
import os
import sys
from pathlib import Path

import geopandas as gpd
import pandas as pd

HERE = Path(__file__).resolve().parent
START = 2021
SRC_BASE = "https://services1.arcgis.com/AhXvNWFdL7hH4TjJ/arcgis/rest/services"
SRC_NAME = "Potentially_Farmable_Land_Parcels_in_Denver_County_WFL1"
CACHE = HERE / "data" / "parcels_2020.parquet"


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


def load_2020() -> gpd.GeoDataFrame:
    if CACHE.exists():
        return gpd.read_parquet(CACHE)
    from lvt.cloud_utils import get_feature_data_with_geometry
    g = get_feature_data_with_geometry(SRC_NAME, SRC_BASE, layer_id=1, paginate=True, verbose=False)
    CACHE.parent.mkdir(exist_ok=True)
    g.to_parquet(CACHE)
    return gpd.read_parquet(CACHE)


def verify_fields(old: pd.DataFrame, today_raw: pd.DataFrame) -> None:
    """Compare truncated 2020 fields with today's for parcels whose values did not change much."""
    t = today_raw.drop_duplicates("SCHEDNUM").set_index("SCHEDNUM")
    o = old.drop_duplicates("SCHEDNUM").set_index("SCHEDNUM")
    common = o.index.intersection(t.index)
    num = lambda df, c: pd.to_numeric(df.loc[common, c], errors="coerce")
    pairs = [("APPRAISED_", "APPRAISED_LAND_VALUE"), ("APPRAISED1", "APPRAISED_IMP_VALUE"),
             ("APPRAISE_1", "APPRAISED_TOTAL_VALUE"), ("LAND_AREA", "LAND_AREA"),
             ("TOT_UNITS", "TOT_UNITS"), ("RES_ORIG_Y", "RES_ORIG_YEAR_BUILT"),
             ("COM_ORIG_Y", "COM_ORIG_YEAR_BUILT")]
    print(f"field check on {len(common):,} SCHEDNUMs in both rolls (median today/2020; share equal):")
    for a, b in pairs:
        x, y = num(o, a), num(t, b)
        ok = (x > 0) & (y > 0)
        print(f"  {a:>11} vs {b:<22} ratio {(y[ok] / x[ok]).median():.3f}  equal {(x[ok] == y[ok]).mean():.3f}")
    tot = num(o, "APPRAISED_") + num(o, "APPRAISED1")
    print("  2020 land+imp == APPRAISE_1:", round(float((tot == num(o, "APPRAISE_1")).mean()), 4))
    print("  sample:")
    print(pd.concat([o.loc[common[:5], ["APPRAISED_", "APPRAISED1", "TOT_UNITS", "RES_ORIG_Y", "D_CLASS_CN"]],
                     t.loc[common[:5], ["APPRAISED_LAND_VALUE", "APPRAISED_IMP_VALUE", "TOT_UNITS",
                                        "RES_ORIG_YEAR_BUILT"]].add_prefix("now_")], axis=1).to_string())


def roll_2020(ns: dict) -> gpd.GeoDataFrame:
    raw = load_2020()
    today = ns["raw"]
    verify_fields(raw, today)

    # Master parcels (…998/999): dropped unless they are the only valued record, as today.
    num0 = lambda c: pd.to_numeric(raw[c], errors="coerce").fillna(0)
    is_master = raw["SCHEDNUM"].astype(str).str[-3:].isin(["998", "999"])
    value = num0("APPRAISED_") + num0("APPRAISED1")
    p10 = raw["SCHEDNUM"].astype(str).str[:10]
    member_value = value[~is_master].groupby(p10[~is_master]).sum()
    only_record = is_master & (value > 0) & (p10.map(member_value).fillna(0) <= 0)
    drop = is_master & ~only_record
    print("2020 master parcels", int(is_master.sum()), "| dropped:", int(drop.sum()),
          "| kept:", int(only_record.sum()))
    raw = raw[~drop].copy()

    num = lambda c: pd.to_numeric(raw[c], errors="coerce")
    res_yb, com_yb = num("RES_ORIG_Y"), num("COM_ORIG_Y")
    res_yb, com_yb = res_yb.where(res_yb > 1800), com_yb.where(com_yb > 1800)
    raw["year_built_any"] = pd.concat([res_yb, com_yb], axis=1).max(axis=1)
    units = num("TOT_UNITS")
    raw["units_any"] = units.where(units > 0)
    lot = num("LAND_AREA")
    raw["lot_sqft"] = lot.where(lot > 0)
    raw["condo_flag"] = raw["D_CLASS_CN"].astype("string").str.upper().str.contains("CONDO", na=False)
    assessed, taxable = num("ASSESSED_T").fillna(0), num("TAXABLE_AM").fillna(0)
    raw["exempt_flag"] = ((taxable <= 0) & (assessed > 0)) | \
        ((num("EXEMPT_AMT").fillna(0) >= assessed) & (assessed > 0))

    # Tax class: today's class per PROP_CLASS code, then today's class for the same parcel.
    tnum = lambda c: pd.to_numeric(today[c], errors="coerce")
    ratio = (tnum("ASSESSED_TOTAL_VALUE_LOCAL") / tnum("APPRAISED_TOTAL_VALUE")).where(
        tnum("APPRAISED_TOTAL_VALUE") > 0)
    pc_ratio = ratio.groupby(today["PROP_CLASS"].astype("string")).median()
    def _cls(r):
        if pd.isna(r) or r < 0.1:
            return "residential"
        return "nonresidential_26" if r >= 0.255 else "nonresidential_25"
    pc_class = pc_ratio.map(_cls)
    same = today.drop_duplicates("SCHEDNUM").set_index("SCHEDNUM")["tax_class_dn"]
    by_code = raw["PROP_CLASS"].astype("string").map(pc_class)
    print("tax class from PROP_CLASS code:", round(float(by_code.notna().mean()), 4),
          "| from today's parcel:", round(float((by_code.isna() & raw["SCHEDNUM"].isin(same.index)).mean()), 4))
    raw["tax_class_dn"] = by_code.fillna(raw["SCHEDNUM"].map(same)).fillna("residential")

    owner = raw["OWNER_NAME"].astype("string").str.upper()
    raw["subsidized_flag"] = owner.str.contains("HOUSING AUTH|DENVER HOUSING|LIHTC|AFFORDABLE", na=False)
    raw["project_dn"] = raw["SCHEDNUM"].astype("string").str[:10]

    # Zoning: today's map (today's ZONE_10 by SCHEDNUM, then today's parcel under the point).
    zone_now = today.drop_duplicates("SCHEDNUM").set_index("SCHEDNUM")["ZONE_10"]
    z = raw["SCHEDNUM"].map(zone_now)
    src = pd.Series("today by id", index=raw.index).where(z.notna())
    need = z.isna() & raw.geometry.notna()
    if need.any():
        pts = gpd.GeoDataFrame(geometry=raw.loc[need].geometry.representative_point(), crs=raw.crs)
        tp = gpd.GeoDataFrame(today[["ZONE_10"]], geometry=today.geometry, crs=today.crs).to_crs(raw.crs)
        hit = gpd.sjoin(pts, tp[tp["ZONE_10"].notna()], predicate="within", how="inner")
        hit = hit[~hit.index.duplicated()]["ZONE_10"]
        z.loc[hit.index] = hit
        src.loc[hit.index] = "today spatial"
    old = z.isna()
    z[old] = raw.loc[old, "ZONE_10"]
    src[old & z.notna()] = "2020 attribute"
    raw["zone_today"] = z
    print("zone source:", src.fillna("none").value_counts().to_dict())
    same_zone = raw["ZONE_10"].astype("string").eq(z.astype("string"))
    print("2020 ZONE_10 equals today's zone:", round(float(same_zone.mean()), 4))
    return raw


def main():
    sys.path.insert(0, str(HERE))
    os.chdir(HERE)
    ns = notebook_setup()
    from lvtbuild.parcels import standardize, lot_area_from_geometry
    from lvtbuild.timetest import time_backtest, write_time_test
    from lvtbuild.zoning import join_zoning, match_report

    raw = roll_2020(ns)
    fields = {**ns["FIELDS"], "land_value": "APPRAISED_", "improvement_value": "APPRAISED1",
              "zone_code": "zone_today"}
    then = standardize(raw, fields)
    miss = then["lot_area_sqft"].isna() & then.geometry.notna()
    if miss.any():
        then.loc[miss, "lot_area_sqft"] = lot_area_from_geometry(then.loc[miss])
    then = join_zoning(then)
    print("2020 zone match:", round(match_report(then["zone_code"], ns["rules"])["matched_share"], 4))

    from lvt.census_utils import match_to_census_blockgroups
    j = match_to_census_blockgroups(then, ns["bgs"][["std_geoid", "geometry"]])
    j = j[~j.index.duplicated(keep="first")]
    then["block_group"] = j["std_geoid"].reindex(then.index).astype("string")

    now = ns["parcels"]
    print(f"parcels: 2020 {len(then):,} vs today {len(now):,}")
    for c in ["land_value", "improvement_value"]:
        print(f"  {c}: 2020 ${then[c].sum() / 1e9:,.1f}B vs today ${now[c].sum() / 1e9:,.1f}B")
    ids_now = set(now["parcel_id"].astype(str))
    print("  2020 parcels whose ID is in today's roll:",
          round(float(then["parcel_id"].astype(str).isin(ids_now).mean()), 4))
    print("  block group share:", round(float(then["block_group"].notna().mean()), 4))
    print("  flags:", {c: int(then[c].fillna(False).astype(bool).sum())
                       for c in ["is_exempt", "is_condo", "is_subsidized"]},
          then["tax_class"].value_counts().to_dict())

    end = ns["config"].year - 1
    tt = time_backtest(then, now, ns["rules"], ns["config"], ns["costs"], start_year=START,
                       end_year=end, zip_rents=ns["zip_rents"], bg_rents=ns["bg_rents"])
    out = write_time_test(tt, HERE / "outputs" / "time_test", title=ns["config"].name)
    print(out.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
