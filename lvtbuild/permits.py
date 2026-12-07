"""Recent building from the Metropolitan Council's residential permit survey.

Each year the Met Council surveys every city in the seven-county Twin Cities
region for the residential permits it issued, verifies the returns, and fills
non-responding cities from the Census Bureau's permit survey. One row per permit
(or permit group): address point, county PIN, year, housing type, tenure, units,
public funds and permit value. Source: "Residential Permits", Metropolitan Council,
https://arcgis.metc.state.mn.us/data1/rest/services/structure/Other_Structure_Public/FeatureServer/0
(also on the Minnesota Geospatial Commons; public under Minn. Stat. ch. 13).

Why it replaces the assessor-based project list (`lvtbuild.history`): assessor
records miss condo buildings (each unit is its own parcel), buildings with no
unit count, and projects split across parcels, and they date projects by
completion. The survey counts every permitted unit by the year its permit was
issued, and says which projects used public money.

Codes used here (survey metadata):
- HOUSING_TYPE: SFD single-family, TH townhouse, DTQ duplex/triplex/quad,
  MF5 multifamily (5+ units in a building), ADU accessory unit.
- RES_PERMIT_TYPE: NU new unit; RM removed from stock; FC converted from
  commercial; RE remodel over $1 million; others are conversions between types.
"""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd

SERVICE = ("https://arcgis.metc.state.mn.us/data1/rest/services/structure/"
           "Other_Structure_Public/FeatureServer/0")
FIELDS = ("CO_CODE", "CTU_NAME", "YEAR", "TENURE", "HOUSING_TYPE", "RES_PERMIT_TYPE",
          "ADDRESS", "NAME", "BUILDINGS", "UNITS", "AGE_RESTRICTED", "MEMORY_CARE",
          "ASSISTED", "COM_OFF_RET", "ACREAGE", "SQF", "PIN", "PUBLIC_FUNDS",
          "PERMIT_VALUE", "NOTES")
CACHE_NAME = "metc_residential_permits.parquet"


def fetch_permits(cache_dir, refresh: bool = False, page: int = 2000) -> pd.DataFrame:
    """Every permit record in the region, with `lon` / `lat` (WGS84) of its address point.

    Cached as `cache_dir/metc_residential_permits.parquet` with the download date in
    a sidecar JSON; the cached file is reused so runs are reproducible. Pass
    `refresh=True` to download again (the Council revises past years)."""
    import requests
    cache_dir = Path(cache_dir)
    path = cache_dir / CACHE_NAME
    if path.exists() and not refresh:
        return pd.read_parquet(path)
    rows, offset = [], 0
    while True:
        params = {"where": "1=1", "outFields": ",".join(FIELDS), "outSR": 4326,
                  "orderByFields": "OBJECTID", "resultOffset": offset,
                  "resultRecordCount": page, "f": "json"}
        for attempt in range(4):
            try:
                r = requests.get(SERVICE + "/query", params=params, timeout=120)
                r.raise_for_status()
                d = r.json()
                if "error" in d:
                    raise RuntimeError(d["error"])
                break
            except Exception:
                if attempt == 3:
                    raise
                time.sleep(2 * (attempt + 1))
        feats = d.get("features", [])
        for f in feats:
            a = dict(f["attributes"])
            g = f.get("geometry") or {}
            a["lon"], a["lat"] = g.get("x"), g.get("y")
            rows.append(a)
        if len(feats) < page and not d.get("exceededTransferLimit"):
            break
        offset += len(feats)
    df = pd.DataFrame(rows)
    df["YEAR"] = pd.to_numeric(df["YEAR"], errors="coerce").astype("Int64")
    cache_dir.mkdir(parents=True, exist_ok=True)
    df.to_parquet(path, index=False)
    (cache_dir / (CACHE_NAME + ".json")).write_text(json.dumps(
        {"source": SERVICE, "downloaded": time.strftime("%Y-%m-%d"), "records": len(df)}))
    return df


NEW_MULTIFAMILY = {"HOUSING_TYPE": "MF5", "RES_PERMIT_TYPE": "NU"}
"""New units in buildings of 5+ units: the project type the cost channel models.
Conversions (e.g. FC, from commercial) and remodels are left out."""

NEAREST_MAX_M = 25.0
"""Address points that fall in no parcel (usually in the street) go to the nearest
parcel within this distance. In Minneapolis and St. Paul all such 2016-2025 points
were within 17 m of a parcel."""

PERMIT_COLUMNS = ("permit_units", "permit_year", "permit_public_funds",
                  "permit_care_units", "permit_name", "permit_address")


def new_multifamily(permits: pd.DataFrame, city_name: str,
                    start: Optional[int] = None, end: Optional[int] = None) -> pd.DataFrame:
    """New 5+ unit permits in one city (`CTU_NAME`, e.g. "Minneapolis", "St. Paul"),
    issued in [start, end) when given."""
    p = permits[(permits["CTU_NAME"] == city_name)
                & (permits["HOUSING_TYPE"] == NEW_MULTIFAMILY["HOUSING_TYPE"])
                & (permits["RES_PERMIT_TYPE"] == NEW_MULTIFAMILY["RES_PERMIT_TYPE"])]
    y = pd.to_numeric(p["YEAR"], errors="coerce")
    if start is not None:
        p = p[(y >= start).fillna(False)]
        y = pd.to_numeric(p["YEAR"], errors="coerce")
    if end is not None:
        p = p[(y < end).fillna(False)]
    return p[pd.to_numeric(p["UNITS"], errors="coerce").fillna(0) > 0]


def _match(points, parcels):
    """Index label of the parcel each permit point belongs to (NaN if none).

    Points inside a parcel take it; where polygons are stacked (condo units drawn
    on the same lot), the non-condo parcel, then the largest lot, wins. Points in
    no parcel take the nearest within `NEAREST_MAX_M`."""
    import geopandas as gpd
    par = parcels[parcels.geometry.notna()].to_crs(26915)
    poly = par[par.geom_type.isin(["Polygon", "MultiPolygon"])]
    cols = gpd.GeoDataFrame({
        "_label": poly.index,
        "_condo": (poly["is_condo"].astype("boolean").fillna(False).astype(bool)
                   if "is_condo" in poly else False),
        "_lot": pd.to_numeric(poly.get("lot_area_sqft"), errors="coerce").fillna(0),
    }, geometry=poly.geometry.values, crs=poly.crs)
    pts = points.to_crs(26915)
    j = gpd.sjoin(pts[["geometry"]], cols, how="inner", predicate="within")
    j = j.sort_values(["_condo", "_lot"], ascending=[True, False])
    inside = j[~j.index.duplicated(keep="first")]["_label"]
    out = pd.Series(inside, index=points.index, dtype="object")
    miss = out.isna()
    how = pd.Series("inside", index=points.index, dtype="object")
    if miss.any():
        near = gpd.sjoin_nearest(pts.loc[miss, ["geometry"]], cols, how="inner",
                                 max_distance=NEAREST_MAX_M, distance_col="_d")
        near = near.sort_values(["_d", "_condo", "_lot"], ascending=[True, True, False])
        near = near[~near.index.duplicated(keep="first")]["_label"]
        out.loc[near.index] = near
        how.loc[near.index] = "nearest"
    how[out.isna()] = "unmatched"
    return out, how


def tag_parcels(parcels, permits: pd.DataFrame, city_name: str,
                start: int, end: int) -> tuple[pd.DataFrame, dict]:
    """Adds the city's new 5+ unit permits issued in [start, end) to the parcels they
    were built on. Returns (parcels with `PERMIT_COLUMNS`, match report).

    Per parcel: `permit_units` (units permitted, summed over permits), `permit_year`
    (first permit year), `permit_public_funds` (any permit reports public funds),
    `permit_care_units` (assisted living and memory care units), `permit_name`,
    `permit_address`. Parcels without a permit get NA. `parcels` must be a
    GeoDataFrame; `lvtbuild.history` uses these columns when present."""
    import geopandas as gpd
    p = new_multifamily(permits, city_name, start, end)
    p = p[p["lon"].notna() & p["lat"].notna()]
    pts = gpd.GeoDataFrame(p, geometry=gpd.points_from_xy(p["lon"], p["lat"]), crs=4326)
    label, how = _match(pts, parcels)
    p = p.assign(_label=label, _how=how)
    units = pd.to_numeric(p["UNITS"], errors="coerce").fillna(0)
    care = (pd.to_numeric(p["ASSISTED"], errors="coerce").fillna(0)
            + pd.to_numeric(p["MEMORY_CARE"], errors="coerce").fillna(0))
    m = p.assign(_units=units, _care=care,
                 _pub=p["PUBLIC_FUNDS"].astype("string").str.upper().eq("Y").fillna(False))
    m = m[m["_label"].notna()]
    g = m.groupby("_label", sort=False)
    agg = pd.DataFrame({
        "permit_units": g["_units"].sum(),
        "permit_year": g["YEAR"].min(),
        "permit_public_funds": g["_pub"].any(),
        "permit_care_units": g["_care"].sum(),
        "permit_name": g["NAME"].first(),
        "permit_address": g["ADDRESS"].first(),
    })
    out = parcels.copy()
    for col in PERMIT_COLUMNS:
        out[col] = agg[col].reindex(out.index)
    out["permit_units"] = pd.to_numeric(out["permit_units"]).astype("Float64")
    out["permit_year"] = pd.to_numeric(out["permit_year"]).astype("Int64")
    out["permit_care_units"] = pd.to_numeric(out["permit_care_units"]).astype("Float64")
    out["permit_public_funds"] = out["permit_public_funds"].astype("boolean")
    report = {
        "city": city_name, "years": [int(start), int(end) - 1],
        "permits": int(len(p)), "units": float(units.sum()),
        "matched_inside": int((how == "inside").sum()),
        "matched_nearest": int((how == "nearest").sum()),
        "unmatched": int((how == "unmatched").sum()),
        "unmatched_units": float(units[how == "unmatched"].sum()),
        "parcels_tagged": int(len(agg)),
        "units_per_year": float(units.sum()) / (end - start),
    }
    return out, report
