"""Download and cache Phoenix inputs for LVTBuild (all free, public sources).

Run from cities/phoenix (the notebook imports and calls `prepare()`):
- Maricopa County Assessor free data downloads (ArcGIS Hub items linked from
  https://mcassessor.maricopa.gov/page/data_sales/): Secured Master (values,
  PUC, construction year, unit count), Apartment Master (economic units that
  span several parcels), Parcels shapefile (geometry).
- City of Phoenix zoning layer and city limits (maps.phoenix.gov).

Everything lands in data/ (gitignored). Re-runs read the cached parquet files.
"""

import io
import json
import zipfile
from pathlib import Path

import geopandas as gpd
import pandas as pd
import requests

DATA = Path("data")
RAW = DATA / "raw"
HUB = "https://www.arcgis.com/sharing/rest/content/items/{}/data"
ITEMS = {
    "Secured_Master.zip": "936bbba512bf4c368618cc6e79e64668",
    "Apartment_Master.zip": "0b5770a1b73f4637b8f92f088465890b",
    "Parcels.zip": "c937f17330f64e64abd41976fc8bb17f",
}
ZONING_URL = "https://maps.phoenix.gov/pub/rest/services/Public/Zoning/MapServer/0"
LIMIT_URL = "https://maps.phoenix.gov/pub/rest/services/Public/CityLimit/MapServer/6"


def _download(name: str) -> Path:
    RAW.mkdir(parents=True, exist_ok=True)
    path = RAW / name
    if not path.exists():
        with requests.get(HUB.format(ITEMS[name]), stream=True, timeout=900) as r:
            r.raise_for_status()
            with open(path, "wb") as f:
                for chunk in r.iter_content(1 << 20):
                    f.write(chunk)
    return path


def _arcgis_layer(url: str, where: str = "1=1", page: int = 1000) -> gpd.GeoDataFrame:
    """All features of an ArcGIS MapServer layer as GeoJSON pages (WGS84)."""
    ids = requests.get(f"{url}/query", params={"where": where, "returnIdsOnly": "true", "f": "json"},
                       timeout=120).json()["objectIds"]
    ids = sorted(ids)
    frames = []
    for i in range(0, len(ids), page):
        chunk = ids[i:i + page]
        r = requests.post(f"{url}/query", data={
            "objectIds": ",".join(map(str, chunk)), "outFields": "*", "outSR": "4326",
            "f": "geojson"}, timeout=300)
        r.raise_for_status()
        frames.append(gpd.read_file(io.StringIO(r.text)))
    return gpd.GeoDataFrame(pd.concat(frames, ignore_index=True), crs="EPSG:4326")


def zoning_layer() -> gpd.GeoDataFrame:
    path = DATA / "zoning_layer.parquet"
    if not path.exists():
        z = _arcgis_layer(ZONING_URL)
        z["zone_code"] = z.apply(zone_code_from_layer, axis=1)
        z.to_parquet(path)
    return gpd.read_parquet(path)


def zone_code_from_layer(row) -> str | None:
    """Base district code. Walkable Urban (WU) features carry their transect in
    LABEL1 (e.g. 'WU Code T5:5 EG*'), which sets height and coverage, so WU
    zones are coded 'WU T5:5'. Everything else uses ZONING as is."""
    z = row.get("ZONING")
    if z is None or (isinstance(z, float) and pd.isna(z)):
        return None
    z = str(z).strip()
    if z == "WU":
        lab = str(row.get("LABEL1") or "")
        parts = lab.replace("WU Code", "").split()
        # A trailing '*' marks rezoning stipulations, not a different transect.
        return f"WU {parts[0].rstrip('*')}" if parts else "WU"
    return z


def city_limits() -> gpd.GeoDataFrame:
    path = DATA / "city_limits.parquet"
    if not path.exists():
        _arcgis_layer(LIMIT_URL).to_parquet(path)
    return gpd.read_parquet(path)


SM_KEEP = ["FolioKey", "SitusAddress", "SitusCity", "PropertyType", "LandValue", "ImprovementValue",
           "FCV", "AssessedFCV", "LPV", "AssessedLPV", "PUC", "LandClass", "ImprvClass",
           "RentalInd", "LivingArea", "TotalSqFt", "ConstrYear", "NumUnits", "TaxAreaCode",
           "SalePrice", "SaleDate"]


def secured_master() -> pd.DataFrame:
    path = DATA / "secured_master.parquet"
    if not path.exists():
        z = zipfile.ZipFile(_download("Secured_Master.zip"))
        frames = []
        for n in sorted(z.namelist()):
            if n.endswith(".txt") and "Secured_Master_BK" in n:
                frames.append(pd.read_csv(z.open(n), sep="|", dtype=str, encoding="latin-1",
                                          quoting=3, on_bad_lines="warn"))
        pd.concat(frames, ignore_index=True).to_parquet(path)
    return pd.read_parquet(path, columns=SM_KEEP)


def apartment_master() -> pd.DataFrame:
    path = DATA / "apartment_master.parquet"
    if not path.exists():
        z = zipfile.ZipFile(_download("Apartment_Master.zip"))
        n = [n for n in z.namelist() if n.endswith("Apartment_Master.txt")][0]
        # One malformed line (an extra '|' in a name) is skipped and reported.
        pd.read_csv(z.open(n), sep="|", dtype=str, encoding="latin-1", quoting=3,
                    on_bad_lines="warn").to_parquet(path)
    return pd.read_parquet(path)


def phoenix_parcels() -> gpd.GeoDataFrame:
    """County parcel polygons whose representative point lies inside Phoenix city limits."""
    path = DATA / "parcels_geom.parquet"
    if not path.exists():
        zp = _download("Parcels.zip")
        g = gpd.read_file(f"zip://{zp.resolve().as_posix()}!Parcels_All.shp",
                          columns=["APN", "Floor"], engine="pyogrio")
        g = g[g.geometry.notna()].copy()
        g["geometry"] = g.geometry.force_2d()
        lim = city_limits().to_crs(g.crs)
        pts = gpd.GeoDataFrame({"i": g.index}, geometry=g.geometry.representative_point(), crs=g.crs)
        inside = gpd.sjoin(pts, lim[["geometry"]], how="inner", predicate="within")["i"].unique()
        g = g.loc[inside]
        g.to_parquet(path)
    return gpd.read_parquet(path)


SOURCES = {
    "tax_rate_2026.pdf": "https://www.maricopa.gov/DocumentCenter/View/123385/Tax-Rate-2026-PDF",
    "tl_2024_04_bg.zip": "https://www2.census.gov/geo/tiger/TIGER2024/BG/tl_2024_04_bg.zip",
    "acsdt5y2024-b25064.dat": "https://www2.census.gov/programs-surveys/acs/summary_file/2024/table-based-SF/data/5YRData/acsdt5y2024-b25064.dat",
}


def sources() -> None:
    """Static source files: county tax rates by tax area, TIGER block groups, ACS rents."""
    d = DATA / "sources"
    d.mkdir(parents=True, exist_ok=True)
    for name, url in SOURCES.items():
        if not (d / name).exists():
            r = requests.get(url, timeout=600, headers={"User-Agent": "Mozilla/5.0"})
            r.raise_for_status()
            (d / name).write_bytes(r.content)
    txt = d / "tax_rate_2026.txt"
    if not txt.exists():
        import pdfplumber
        with pdfplumber.open(d / "tax_rate_2026.pdf") as pdf, open(txt, "w", encoding="utf-8") as f:
            for i, pg in enumerate(pdf.pages):
                f.write(f"\n=====PAGE {i + 1}\n" + (pg.extract_text() or ""))


LIHTC_URL = ("https://services.arcgis.com/VTyQ9soqVukalItT/arcgis/rest/services/LIHTC/FeatureServer/0/query"
             "?where=PROJ_CTY%3D%27PHOENIX%27+AND+PROJ_ST%3D%27AZ%27&outFields=*&f=json"
             "&returnGeometry=true&outSR=4326&resultRecordCount=2000")


def lihtc() -> pd.DataFrame:
    """HUD LIHTC database (HUD eGIS open data layer `LIHTC`, data last edited Dec 2024; placed
    in service through 2020 for Phoenix), projects with PROJ_CTY = PHOENIX."""
    d = DATA / "sources" / "lihtc"
    d.mkdir(parents=True, exist_ok=True)
    path = d / "phx_lihtc.json"
    if not path.exists():
        r = requests.get(LIHTC_URL, timeout=300)
        r.raise_for_status()
        path.write_bytes(r.content)
    feats = json.load(open(path))["features"]
    return pd.DataFrame([f["attributes"] for f in feats])


def prepare():
    sources()
    return phoenix_parcels(), secured_master(), apartment_master(), zoning_layer()


if __name__ == "__main__":
    p, sm, am, z = prepare()
    print(len(p), len(sm), len(am), len(z))
