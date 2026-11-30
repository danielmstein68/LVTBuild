"""Download and cache Tulsa's public inputs into cities/tulsa/data/.

Run from cities/tulsa:  python fetch_data.py
Each layer is cached; a re-run skips layers already on disk.

Sources (all free, no sign-in):
- INCOG Parcels_TulsaCo FeatureServer: county parcel base with current assessor
  values (the layer LVTShift's tulsa model uses). No year built or unit count.
- Tulsa County Parcels (assessor CAMA extract, Feb 2023 load) hosted on ArcGIS
  Online by Tulsa County Highways: year built (YRBLT) and unit counts
  (UNIT_TOTAL / UNITS) for every account, including commercial-booked apartments.
- City of Tulsa ResidentialParcels (assessor extract, Feb 2026 load): year built
  and unit counts for residential accounts; newer than the 2023 extract.
- City of Tulsa TulsaCityLimits and TulsaZoning_OpenData.
"""

import json
import sys
import time
from pathlib import Path

import geopandas as gpd
import pandas as pd
import requests

DATA = Path(__file__).resolve().parent / "data"
DATA.mkdir(exist_ok=True)
UA = {"User-Agent": "lvtbuild-research/0.1"}

LAYERS = {
    "incog_parcels": dict(
        url="https://map11.incog.org/arcgis11wa/rest/services/Parcels_TulsaCo/FeatureServer/0",
        geometry=True, page=2000),
    "tch_cama_2023": dict(
        url="https://services6.arcgis.com/afI6w4ZBSVtA8tmF/arcgis/rest/services/Tulsa_County_Parcels/FeatureServer/3",
        geometry=False, page=2000,
        fields="OBJECTID,ACCOUNTNO,PARCELNB,SITECITY,PROPTYPE,ACCTTYPE,USECODE,BLTASOCCDE,CDE_OCC,"
               "YRBLT,ADJYRBLT,UNITS,UNIT_TOTAL,STORIES,IMPSFTOTAL,TOTALIMPVA,TOTALLANDV,TAXABL_VAL,"
               "MKT_VAL,LOAD_DATE,PROP_ADD,BUSINESSNA"),
    "city_residential_2026": dict(
        url="https://services2.arcgis.com/XkZ90iCdbTJ9oNXl/ArcGIS/rest/services/ResidentialParcels/FeatureServer/0",
        geometry=False, page=2000,
        fields="OBJECTID,ParcelNo,AcctType,UseCode,SiteCity,PropertyType,YearBuilt,UnitsTotal,Units,"
               "Zoning,Stories,LoadDate,PropertyAddress,BusinessName"),
    "city_limits": dict(
        url="https://services2.arcgis.com/XkZ90iCdbTJ9oNXl/ArcGIS/rest/services/TulsaCityLimits/FeatureServer/0",
        geometry=True, page=1000),
    "zoning": dict(
        url="https://services2.arcgis.com/XkZ90iCdbTJ9oNXl/ArcGIS/rest/services/TulsaZoning_OpenData/FeatureServer/0",
        geometry=True, page=1000),
}


def _get(url, params, tries=8):
    for k in range(tries):
        try:
            r = requests.get(url, params=params, headers=UA, timeout=180)
            r.raise_for_status()
            d = r.json()
            if "error" in d:
                raise RuntimeError(d["error"])
            return d
        except Exception as e:  # noqa: BLE001
            wait = 10 * (k + 1)
            print(f"  retry {k + 1} after {e!s:.120}; sleeping {wait}s", flush=True)
            time.sleep(wait)
    raise RuntimeError(f"failed: {url} {params}")


def fetch(name, url, geometry, page, fields="*"):
    out = DATA / (f"{name}.parquet")
    if out.exists():
        print(f"{name}: cached")
        return
    ids = _get(url + "/query", {"where": "1=1", "returnIdsOnly": "true", "f": "json"})["objectIds"]
    ids = sorted(ids)
    print(f"{name}: {len(ids):,} records", flush=True)
    parts = []
    for i in range(0, len(ids), page):
        chunk = ids[i:i + page]
        params = {"where": f"OBJECTID>={chunk[0]} AND OBJECTID<={chunk[-1]}", "outFields": fields,
                  "returnGeometry": "true" if geometry else "false", "outSR": "4326",
                  "f": "geojson" if geometry else "json"}
        d = _get(url + "/query", params)
        if geometry:
            parts.append(gpd.GeoDataFrame.from_features(d["features"], crs=4326))
        else:
            parts.append(pd.DataFrame([f["attributes"] for f in d["features"]]))
        if (i // page) % 10 == 0:
            print(f"  {i + len(chunk):,}/{len(ids):,}", flush=True)
    df = pd.concat(parts, ignore_index=True)
    if geometry:
        gpd.GeoDataFrame(df, geometry="geometry", crs=4326).to_parquet(out)
    else:
        df.to_parquet(out)
    print(f"{name}: saved {len(df):,}", flush=True)


if __name__ == "__main__":
    names = sys.argv[1:] or list(LAYERS)
    for n in names:
        fetch(n, **LAYERS[n])
