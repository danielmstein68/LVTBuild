"""Fetch and cache Charlottesville's public parcel tables (City of Charlottesville GIS).

Same sources as the LVTShift Charlottesville notebook (OpenData_2 tables + OpenData_1
parcel polygons), plus address points (unit counts) and building permits. Everything is
cached as parquet in data/. Run from cities/charlottesville/ (the notebook imports it).
"""
import time
from pathlib import Path

import geopandas as gpd
import pandas as pd
import requests

OD2 = "https://gisweb.charlottesville.org/arcgis/rest/services/OpenData_2/MapServer"
OD1 = "https://gisweb.charlottesville.org/cvgisweb/rest/services/OpenData_1/MapServer"
DATA = Path(__file__).resolve().parent / "data"
DATA.mkdir(exist_ok=True)


def _get(url, params):
    for attempt in range(6):
        try:
            r = requests.get(url, params=params, timeout=180)
            r.raise_for_status()
            d = r.json()
            if "error" in d:
                raise RuntimeError(d["error"])
            return d
        except Exception as e:  # noqa: BLE001
            print("retry", attempt, str(e)[:120])
            time.sleep(3 * (attempt + 1))
    raise RuntimeError(f"failed: {url} {params}")


def fetch_table(base, layer, where="1=1", order="RecordID_Int", page=2000, fields="*"):
    url = f"{base}/{layer}/query"
    total = _get(url, {"where": where, "returnCountOnly": "true", "f": "json"})["count"]
    rows, off = [], 0
    while off < total:
        d = _get(url, {"where": where, "outFields": fields, "f": "json", "returnGeometry": "false",
                       "resultOffset": off, "resultRecordCount": page, "orderByFields": order})
        fs = d.get("features", [])
        if not fs:
            break
        rows += [f["attributes"] for f in fs]
        off += len(fs)
    df = pd.DataFrame(rows)
    assert len(df) == total, (layer, len(df), total)
    return df


def fetch_geo(base, layer, where="1=1", order="OBJECTID", page=1000, fields="*"):
    url = f"{base}/{layer}/query"
    total = _get(url, {"where": where, "returnCountOnly": "true", "f": "json"})["count"]
    feats, off = [], 0
    while off < total:
        d = _get(url, {"where": where, "outFields": fields, "f": "geojson", "outSR": 4326,
                       "resultOffset": off, "resultRecordCount": page, "orderByFields": order})
        fs = d.get("features", [])
        if not fs:
            break
        feats += fs
        off += len(fs)
    g = gpd.GeoDataFrame.from_features(feats, crs="EPSG:4326")
    assert len(g) == total, (layer, len(g), total)
    return g


def cached(name, fn):
    f = DATA / name
    if f.exists():
        return gpd.read_parquet(f) if name.endswith(".gpq") else pd.read_parquet(f)
    df = fn()
    df.to_parquet(f)
    return df


def load_all(tax_year="2026"):
    return {
        # Layer 2: land / improvement / total value by tax year
        "assess": cached(f"assess_{tax_year}.parquet",
                         lambda: fetch_table(OD2, 2, f"TaxYear='{tax_year}'")),
        # Layer 20: base data, active parcels (StateCode, TaxType, Zone, Acreage, GPIN)
        "base": cached("base_active.parquet", lambda: fetch_table(OD2, 20, "IsActive=1")),
        # Layer 17: residential details (YearBuilt, UseCode)
        "res": cached("residential_details.parquet", lambda: fetch_table(OD2, 17)),
        # Layer 34: commercial details (YearBuilt, UseCode incl. apartment bands).
        # Layer 19 (same table, used by LVTShift) errors on paged queries.
        "com": cached("commercial_details.parquet", lambda: fetch_table(OD2, 34)),
        # Layer 21: building permits (all years)
        "permits": cached("building_permits.parquet", lambda: fetch_table(OD2, 21)),
        # OpenData_1 layer 43: parcel polygons
        "geom": cached("parcel_boundary.gpq", lambda: fetch_geo(OD1, 43)),
        # OpenData_1 layer 76: address points (unit addresses per parcel)
        "addr": cached("address_points.parquet", lambda: pd.DataFrame(
            fetch_table(OD1, 76, order="OBJECTID", fields=(
                "OBJECTID,AddressUnit,AddressUnitType,AddressUseType,AddressClassification,"
                "FullAddress,FullAddressNoUnit,ParcelIDNumber,GeoParcelIDNumber,BuildingIDNumber")))),
    }


if __name__ == "__main__":
    d = load_all()
    for k, v in d.items():
        print(k, v.shape)
