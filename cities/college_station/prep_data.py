"""College Station data loading for LVTBuild (data steps only, no modeling).

Follows LVTShift's cities/college_station/model.ipynb: the Brazos CAD (BCAD) certified
parcel shapefile, filtered to the City of College Station limits (city GIS layer) by a point
inside each parcel. Adds what LVTBuild needs that LVTShift doesn't use: year built, unit
counts, exemption / subsidy flags, project ids.

Raw downloads are cached in data/raw/ (gitignored); processed tables in data/.
"""
import io
import json
import zipfile
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import requests

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
RAW = DATA / "raw"

# Same sources as LVTShift's college_station notebook.
SHP_URL = "https://brazoscad.org/wp-content/uploads/2025/11/Public_Parcel_Boundary_certified.zip"
SHP_MEMBER = "Public_Parcel_Boundary_certified_2025/Public_Parcel_Boundary_certified"
GIS = "https://gis.cstx.gov/csgis/rest/services/_OpenData/OpenData_PDS/FeatureServer"
CITY_LIMIT_LAYER = 3
ZONING_LAYER = 17

# Gross building area per unit used to estimate apartment unit counts. BCAD publishes no
# unit counts (not in the shapefile, nor in the PACS appraisal export's improvement,
# improvement detail or attribute files). Apartments (state code B1) carry their gross
# living area, so units = area / the model's own gross area per unit (lvtbuild.assumptions:
# unit_size_sqft 800 / efficiency 0.82 = 975.6 sq ft). These are model-equivalent units: they
# match the model's unit size, so assessed value per unit and project sizes are on the same
# basis as the model's projects. Checked against published counts (see backtest_notes.md):
# conventional apartments come out close (e.g. LIHTC Terrace Pines 92 vs 100, Huntington 111 vs
# 120); by-the-bed student towers come out ~1.5x their published unit counts (their units
# average 3 beds and ~1,500 gross sq ft).
GROSS_SQFT_PER_UNIT = 800 / 0.82

UNITS_BY_STATE_CODE = {
    # BCAD state codes (APPRAISAL_STATE_CODE.TXT, 2025 certified export)
    "A1": 1, "A2": 1, "A6": 1, "A7": 1, "A8": 1, "A9": 1, "E1": 1, "EA2": 1, "O2": 1,
    "A3": 2, "B2": 2, "EB2": 2,
    "A4": 3, "B3": 3, "EB3": 3,
    "A5": 4, "B4": 4, "EB4": 4,
}
APARTMENT_CODES = ("B1", "EB1")


def category(code: str) -> str:
    """Property category from the BCAD state code (BCAD's own descriptions, which differ
    from the generic PTAD reading in LVTShift's notebook: BCAD A3-A5 are duplex-fourplex,
    A6 condominium, A9 homeplex)."""
    c = str(code or "").strip().upper()
    if c in ("A1", "A2", "A8", "A9", "E1", "EA2"):
        return "Single Family Residential"
    if c == "A7":
        return "Townhome / Rowhouse"
    if c == "A6":
        return "Condominium"
    if c in ("A3", "A4", "A5", "B2", "B3", "B4", "EB2", "EB3", "EB4"):
        return "Small Multi-Family (2-4 units)"
    if c in APARTMENT_CODES:
        return "Large Multi-Family (5+ units)"
    if c == "B10":
        return "Fraternity / Sorority House"
    if c in ("C1", "C2", "C3", "O1"):
        return "Vacant Land"
    if c.startswith("D"):
        return "Agricultural"
    if c in ("E4", "E2", "E3"):
        return "Rural / Acreage"
    if c in ("F2", "F4"):
        return "Industrial"
    if c.startswith("F"):
        return "Commercial"
    if c.startswith(("G", "J", "X")):
        return "Exempt / Government"
    if c == "O2":
        return "Single Family Residential"
    return "Other"


def _fetch_layer(layer: int) -> gpd.GeoDataFrame:
    feats, off = [], 0
    while True:
        r = requests.get(f"{GIS}/{layer}/query", params={
            "f": "geojson", "where": "1=1", "outFields": "*", "returnGeometry": "true",
            "resultOffset": off, "resultRecordCount": 1000, "outSR": 4326}, timeout=300).json()
        fs = r.get("features", [])
        feats += fs
        off += len(fs)
        if not fs or (len(fs) < 1000 and not r.get("exceededTransferLimit")):
            break
    return gpd.GeoDataFrame.from_features(feats, crs=4326)


def city_boundary() -> gpd.GeoDataFrame:
    path = DATA / "cs_city_boundary.parquet"
    if not path.exists():
        _fetch_layer(CITY_LIMIT_LAYER).to_parquet(path)
    return gpd.read_parquet(path)


OVERLAYS = ("OV", "NCO")
"""Overlay polygons in the same layer (Corridor and Greens Prairie overlays, Neighborhood
Conservation Overlay; the Neighborhood Prevailing Overlay has no Zoning_Type). They sit on top
of a base district and don't change whether or how big apartments can be, so the base join
leaves them out."""


def zoning_layer() -> gpd.GeoDataFrame:
    """City of College Station base zoning districts (OpenData_PDS layer 17), cached
    (downloaded 2026-12-01; the latest rezoning ordinance on it is dated 2026-08-27)."""
    path = DATA / "zoning_2026.parquet"
    if not path.exists():
        _fetch_layer(ZONING_LAYER).to_parquet(path)
    z = gpd.read_parquet(path)
    z["zone_code"] = z["Zoning_Type"].astype("string").str.strip()
    return z[z["zone_code"].notna() & ~z["zone_code"].isin(OVERLAYS)].copy()


def _download(url: str, dest: Path) -> Path:
    if not dest.exists():
        dest.parent.mkdir(parents=True, exist_ok=True)
        with requests.get(url, stream=True, timeout=900, headers={"User-Agent": "Mozilla/5.0"}) as r:
            r.raise_for_status()
            with open(dest, "wb") as f:
                for chunk in r.iter_content(1 << 20):
                    f.write(chunk)
    return dest


def raw_parcels() -> gpd.GeoDataFrame:
    """BCAD 2025 certified parcels inside the city limits (cached)."""
    cache = DATA / "cs_parcels_2025.parquet"
    if cache.exists():
        return gpd.read_parquet(cache)
    z = _download(SHP_URL, RAW / "parcels_2025.zip")
    with zipfile.ZipFile(z) as zf:
        for ext in ("shp", "shx", "dbf", "prj", "cpg"):
            member = f"{SHP_MEMBER}.{ext}" if ext != "cpg" else f"{SHP_MEMBER}.CPG"
            if member in zf.namelist():
                zf.extract(member, RAW)
    g = gpd.read_file(RAW / f"{SHP_MEMBER}.shp")
    b = city_boundary().to_crs(g.crs)
    inside = g.geometry.representative_point().within(b.union_all())
    out = g[inside].copy()
    out.to_parquet(cache)
    return out


def build() -> gpd.GeoDataFrame:
    """The city's parcel table (2025 certified roll) with the columns LVTBuild's
    standard table maps from."""
    return prepare(raw_parcels())


# --- 2019 certified roll, for the backtest over time ------------------------------------
ROLL_2019_URL = "https://brazoscad.org/wp-content/uploads/2019/11/Public_Parcel_Boundary.shp_.zip"
EXPORT_2019_URL = "https://brazoscad.org/wp-content/uploads/2023/08/2019-CERTIFED-APPRAISAL-EXPORT-1.zip"


def values_2019() -> pd.DataFrame:
    """2019 certified values from BCAD's PACS appraisal export (APPRAISAL_INFO.TXT, fixed width;
    positions from BCAD's export layout 8.0.34, checked on known accounts): land = homestead +
    non-homestead land + ag and timber market value; improvements = homestead + non-homestead.
    Real property, certified records (sup_num 0) only."""
    cache = DATA / "values_2019.parquet"
    if cache.exists():
        return pd.read_parquet(cache)
    z = _download(EXPORT_2019_URL, RAW / "2019-CERTIFED-APPRAISAL-EXPORT-1.zip")
    rows = []
    with zipfile.ZipFile(z) as zf:
        name = [n for n in zf.namelist() if n.endswith("APPRAISAL_INFO.TXT")][0]
        with zf.open(name) as fh:
            for line in io.TextIOWrapper(fh, encoding="latin1"):
                if line[12:17].strip() != "R" or int(line[22:34] or 0) != 0:
                    continue
                num = lambda a, b: float(line[a - 1:b] or 0)  # noqa: E731
                rows.append((int(line[0:12]),
                             num(1796, 1810) + num(1811, 1825) + num(1871, 1885) + num(1901, 1915),
                             num(1826, 1840) + num(1841, 1855),
                             line[2670:2671] == "T"))
    v = pd.DataFrame(rows, columns=["PROP_ID", "Land_Val", "Imprv_Val", "ex_exempt"])
    v = v.drop_duplicates("PROP_ID")
    v.to_parquet(cache)
    return v


def raw_parcels_2019() -> gpd.GeoDataFrame:
    """BCAD parcel shapefile of November 2019 (2019 values year; it carries building fields but
    no values) inside today's city limits, joined to the 2019 certified values."""
    cache = DATA / "cs_parcels_2019.parquet"
    if cache.exists():
        return gpd.read_parquet(cache)
    z = _download(ROLL_2019_URL, RAW / "roll2019" / "parcels_2019.zip")
    folder = RAW / "roll2019"
    with zipfile.ZipFile(z) as zf:
        for m in zf.namelist():
            if m.startswith("Public_Parcel_Boundary.") and not m.endswith(".lock"):
                zf.extract(m, folder)
    g = gpd.read_file(folder / "Public_Parcel_Boundary.shp")
    b = city_boundary().to_crs(g.crs)
    g = g[g.geometry.notna()]
    g = g[g.geometry.representative_point().within(b.union_all())].copy()
    g["PROP_ID"] = pd.to_numeric(g["prop_id_1"], errors="coerce")
    v = values_2019()
    g = g.merge(v, on="PROP_ID", how="left")
    g["Exemptions"] = np.where(g["ex_exempt"].fillna(False).astype(bool), "EX-XV", None)
    g["market"] = g["Land_Val"] + g["Imprv_Val"]
    g.to_parquet(cache)
    return g


def build_2019() -> gpd.GeoDataFrame:
    """The 2019 roll in the same shape as `build()`."""
    return prepare(raw_parcels_2019())


def prepare(g: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Columns for LVTBuild's standard table from a BCAD parcel table."""
    g = g[pd.to_numeric(g["PROP_ID"], errors="coerce").fillna(0) > 0].copy()
    for col in ("market", "Land_Val", "Imprv_Val", "yr_blt", "living_are", "land_sqft"):
        g[col] = pd.to_numeric(g[col], errors="coerce")
    # A property drawn as several polygons: one row, geometry merged.
    if g["PROP_ID"].duplicated().any():
        first = g.drop(columns="geometry").groupby("PROP_ID", sort=False).first()
        geom = g.dissolve(by="PROP_ID")["geometry"]
        g = gpd.GeoDataFrame(first.join(geom), geometry="geometry", crs=g.crs).reset_index()
    g["parcel_id"] = g["PROP_ID"].astype("int64").astype("string")
    code = g["state_cd"].astype("string").str.strip().str.upper().fillna("")
    g["state_code"] = code
    has_bldg = g["Imprv_Val"].fillna(0) > 0

    # Year built: BCAD's year on the main improvement. For large new buildings it runs one to
    # two years ahead of the certificate of occupancy (e.g. The Standard: 2016 vs CO 2019),
    # since BCAD starts valuing partly built work. Blank when there is no building.
    yb = g["yr_blt"].where(g["yr_blt"] > 1800)
    g["year_built"] = yb.where(has_bldg)

    # Units: by state code; apartments from gross living area (see GROSS_SQFT_PER_UNIT).
    units = code.map(UNITS_BY_STATE_CODE).astype("float64")
    apt = code.isin(APARTMENT_CODES)
    from lvtbuild.parcels import units_from_floor_area
    est = units_from_floor_area(g["living_are"]).astype("float64").to_numpy()
    est = pd.Series(est, index=g.index)
    units = units.mask(apt, est.where(g["living_are"] > 0).clip(lower=5))
    g["units_estimated"] = apt & g["living_are"].gt(0)
    units = units.mask(~has_bldg, 0.0)  # vacant lots hold no homes
    g["existing_units"] = units

    ex = g["Exemptions"].fillna("").astype(str)
    g["is_exempt"] = ex.str.contains(r"\bEX-?X", regex=True) | code.str.startswith(("X", "J", "G"))
    # Subsidized: BCAD values income-restricted (LIHTC) apartments in their own neighborhood
    # (hood_cd APT-LIHTC, Tax Code 11.1825); CHODO = community housing development organization
    # exemption (Tax Code 11.182). HUD's LIHTC list for the city adds no others (all 7 HUD
    # projects with an address match these or are older/unbuilt).
    hood = g["hood_cd"].fillna("").astype(str).str.upper()
    g["is_subsidized"] = hood.str.contains("LIHTC") | ex.str.contains(r"\bCHODO\b", regex=True)
    g["is_condo"] = code.eq("A6") | g["legal_desc"].fillna("").str.upper().str.contains(r"\bCONDO", regex=True)
    g["property_category"] = code.map(category)
    g.loc[~has_bldg & ~code.isin(["D1", "D2"]) & ~g["is_exempt"], "property_category"] = "Vacant Land"

    # Project id: apartment parcels with the same owner and year built are one project
    # (complexes split across several BCAD accounts, e.g. 2415 Junction Boys Rd).
    owner = g["file_as_na"].fillna("").astype(str).str.upper().str.strip()
    key = owner + " | " + g["year_built"].astype("Int64").astype("string")
    g["project_id"] = g["parcel_id"]
    multi = apt & owner.ne("") & g["year_built"].notna()
    g.loc[multi, "project_id"] = key[multi]
    g["situs"] = (g["situs_num"].fillna("").astype(str).replace("NULL", "") + " "
                  + g["situs_stre"].fillna("").astype(str).replace("NULL", "") + " "
                  + g["situs_st_1"].fillna("").astype(str).replace("NULL", "") + " "
                  + g["situs_st_2"].fillna("").astype(str).replace("NULL", "")).str.split().str.join(" ")
    return g


if __name__ == "__main__":
    p = build()
    print(len(p), p["property_category"].value_counts().to_dict())
