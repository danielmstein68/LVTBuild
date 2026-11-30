"""Minneapolis data loaders for LVTBuild (cached to cities/minneapolis/data/).

Sources (all free, public ArcGIS REST services):
- City of Minneapolis Assessing Department Parcel Data 2026 (assessment year 2026,
  taxes payable 2027): values, zoning (primary district name), year built, units,
  parcel area, exempt flag. Table only (X/Y, no polygons).
- Hennepin County County Parcels (HennepinData/LAND_PROPERTY/MapServer/1): parcel
  polygons, joined on PID (city PIN minus the leading 'p'). Same source LVTShift uses.
- City of Minneapolis Planning_Primary_Zoning and Planning_Zoning_Built_Form layers.
"""

from pathlib import Path
import time

import geopandas as gpd
import pandas as pd
import requests

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
DATA.mkdir(exist_ok=True)

ASSESSOR_URL = ("https://services.arcgis.com/afSMGVsC7QlRK1kZ/arcgis/rest/services/"
                "Assessing_Department_Parcel_Data_2026/FeatureServer/0/query")
HENNEPIN_URL = ("https://gis.hennepin.us/arcgis/rest/services/"
                "HennepinData/LAND_PROPERTY/MapServer/1/query")
PRIMARY_URL = ("https://services.arcgis.com/afSMGVsC7QlRK1kZ/arcgis/rest/services/"
               "Planning_Primary_Zoning/FeatureServer/0/query")
BUILT_FORM_URL = ("https://services.arcgis.com/afSMGVsC7QlRK1kZ/arcgis/rest/services/"
                  "Planning_Zoning_Built_Form/FeatureServer/0/query")


def _get(url, params, tries=5):
    for k in range(tries):
        try:
            r = requests.get(url, params=params, timeout=120)
            r.raise_for_status()
            return r.json()
        except Exception:
            if k == tries - 1:
                raise
            time.sleep(3 * (k + 1))


def _count(url, where):
    return _get(url, {"where": where, "returnCountOnly": "true", "f": "json"})["count"]


def _page_json(url, where, fields, page, oid):
    n = _count(url, where)
    rows, offset = [], 0
    while offset < n:
        d = _get(url, {"where": where, "outFields": fields, "returnGeometry": "false",
                       "orderByFields": oid, "resultOffset": offset,
                       "resultRecordCount": page, "f": "json"})
        fs = d.get("features", [])
        if not fs:
            break
        rows += [f["attributes"] for f in fs]
        offset += len(fs)
    return pd.DataFrame(rows)


def _page_geojson(url, where, fields, page, oid):
    n = _count(url, where)
    feats, offset = [], 0
    while offset < n:
        d = _get(url, {"where": where, "outFields": fields, "returnGeometry": "true",
                       "outSR": 3857, "orderByFields": oid, "resultOffset": offset,
                       "resultRecordCount": page, "f": "geojson"})
        fs = d.get("features", [])
        if not fs:
            break
        feats += fs
        offset += len(fs)
    return gpd.GeoDataFrame.from_features(feats, crs="EPSG:3857")


def assessor() -> pd.DataFrame:
    path = DATA / "assessor_2026.parquet"
    if path.exists():
        return pd.read_parquet(path)
    df = _page_json(ASSESSOR_URL, "1=1", "*", 1000, "ObjectId")
    df = df.rename(columns={"F_No_column_name_": "PIN"})
    df.to_parquet(path)
    return df


def hennepin_geometry() -> gpd.GeoDataFrame:
    path = DATA / "hennepin_parcels.gpq"
    if path.exists():
        return gpd.read_parquet(path)
    g = _page_geojson(HENNEPIN_URL, "MUNIC_NM='MINNEAPOLIS'",
                      "OBJECTID,PID,BUILD_YR,PR_TYP_NM1,TOT_NET_TAX,MKT_VAL_TOT", 2000, "OBJECTID")
    g.to_parquet(path)
    return g


def zoning_layer(which: str) -> gpd.GeoDataFrame:
    url, fields = {
        "primary": (PRIMARY_URL, "OBJECTID,Land_Use,Land_Use_Code"),
        "built_form": (BUILT_FORM_URL, "OBJECTID,Built_Form,Abbrv"),
    }[which]
    path = DATA / f"zoning_{which}.gpq"
    if path.exists():
        return gpd.read_parquet(path)
    g = _page_geojson(url, "1=1", fields, 1000, "OBJECTID")
    g.to_parquet(path)
    return g


if __name__ == "__main__":
    for name, fn in [("assessor", assessor), ("hennepin", hennepin_geometry),
                     ("primary", lambda: zoning_layer("primary")),
                     ("built_form", lambda: zoning_layer("built_form"))]:
        t = time.time()
        x = fn()
        print(name, len(x), f"{time.time() - t:.0f}s", flush=True)
