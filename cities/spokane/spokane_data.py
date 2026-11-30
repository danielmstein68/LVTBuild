"""Spokane data loaders for the LVTBuild notebook, with a cache in data/.

Sources (all free, public, no sign-in):
- Parcels (values, geometry): Spokane County Assessor ArcGIS layer used by the
  LVTShift Spokane model,
  https://services1.arcgis.com/ozNll27nt9ZtPWOn/ArcGIS/rest/services/Parcels/FeatureServer/0
- Improvement characteristics (year built, units): Spokane County Assessor
  parcel data file downloads (https://gisdatacatalog-spokanecounty.opendata.arcgis.com/pages/parcel-data-file-downloads),
  ArcGIS items comm_impr_info (35f616c340f74e32bfbe54b0bd828643) and
  res_impr_info (29596a0ad1fa42d7b30fb0ff617cb317).
- 2026 millage by tax code area: item millage_info (b25b823c4bba48b49666251a50efdecd).
- City of Spokane zoning: https://services.arcgis.com/3PDwyTturHqnGCu0/arcgis/rest/services/Zoning/FeatureServer/5
- City limits: https://services1.arcgis.com/ozNll27nt9ZtPWOn/ArcGIS/rest/services/City_Boundaries/FeatureServer/1 (NAME='Spokane')
"""

import io
import json
import time
import zipfile
from pathlib import Path

import geopandas as gpd
import pandas as pd
import requests

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"

PARCELS_URL = "https://services1.arcgis.com/ozNll27nt9ZtPWOn/ArcGIS/rest/services/Parcels/FeatureServer/0"
ZONING_URL = "https://services.arcgis.com/3PDwyTturHqnGCu0/arcgis/rest/services/Zoning/FeatureServer/5"
BOUNDARY_URL = "https://services1.arcgis.com/ozNll27nt9ZtPWOn/ArcGIS/rest/services/City_Boundaries/FeatureServer/1"
ITEMS = {
    "comm_impr_info": "35f616c340f74e32bfbe54b0bd828643",
    "res_impr_info": "29596a0ad1fa42d7b30fb0ff617cb317",
    "millage_info": "b25b823c4bba48b49666251a50efdecd",
}
COMM_COLS = ['parcel', 'extension', 'improvement_id', 'improvement_type', 'imp_type_descr',
             'imp_description', 'quality', 'condition', 'pct_complete', 'year_built',
             'eff_year_built', 'year_remodeled', 'height', 'width', 'length', 'capacity',
             'size', 'uom', 'num_items', 'framing', 'number_floors', 'sprinkler',
             'air_condition', 'num_units']
RES_COLS = ['parcel', 'extension', 'improvement_id', 'improvement_type', 'imp_type_descr',
            'imp_description', 'quality', 'condition', 'pct_complete', 'year_built',
            'eff_year_built', 'year_remodeled', 'height', 'width', 'length', 'size', 'uom',
            'num_items', 'framing', 'house_type', 'story_config', 'story_height', 'attic',
            'basement', 'crawl', 'footing', 'found_wall', 'roof_type', 'roof_mat',
            'roof_frame', 'heating', 'cooling', 'fin_rooms', 'bedrooms', 'family_rooms',
            'dining_rooms', 'rec_finish', 'rec_area', 'bath_2fix', 'bath_3fix', 'bath_4fix',
            'kitch_sinks', 'water_heaters', 'extra_fixtures']
UA = {"User-Agent": "lvtbuild-research/0.1"}


def _get(url, params, tries=5):
    for i in range(tries):
        try:
            r = requests.post(url, data=params, headers=UA, timeout=180)
            r.raise_for_status()
            d = r.json()
            if "error" in d:
                raise RuntimeError(d["error"])
            return d
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(3 * (i + 1))


def _layer(url, where="1=1", geometry=None, chunk=500):
    """All features of an ArcGIS layer as a GeoDataFrame (EPSG:4326), by object id."""
    p = {"where": where, "returnIdsOnly": "true", "f": "json"}
    if geometry is not None:
        p.update({"geometry": json.dumps(geometry), "geometryType": "esriGeometryEnvelope",
                  "inSR": 4326, "spatialRel": "esriSpatialRelIntersects"})
    ids = sorted(_get(url + "/query", p)["objectIds"] or [])
    frames = []
    for i in range(0, len(ids), chunk):
        d = _get(url + "/query", {"objectIds": ",".join(map(str, ids[i:i + chunk])),
                                  "outFields": "*", "outSR": 4326, "f": "geojson"})
        if d.get("features"):
            frames.append(gpd.GeoDataFrame.from_features(d["features"], crs=4326))
    return pd.concat(frames, ignore_index=True)


def city_boundary(refresh=False):
    path = DATA / "city_boundary.parquet"
    if path.exists() and not refresh:
        return gpd.read_parquet(path)
    g = _layer(BOUNDARY_URL, where="NAME='Spokane'")
    DATA.mkdir(exist_ok=True)
    g.to_parquet(path)
    return g


def zoning_layer(refresh=False):
    path = DATA / "zoning_layer_v2.parquet"
    if path.exists() and not refresh:
        return gpd.read_parquet(path)
    g = _layer(ZONING_URL)
    g.to_parquet(path)
    return g


def county_parcels_in_city_bbox(refresh=False):
    """County assessor parcels intersecting the city's bounding box (cached)."""
    path = DATA / "parcels_bbox_raw.parquet"
    if path.exists() and not refresh:
        return gpd.read_parquet(path)
    b = city_boundary().total_bounds
    env = {"xmin": b[0], "ymin": b[1], "xmax": b[2], "ymax": b[3], "spatialReference": {"wkid": 4326}}
    g = _layer(PARCELS_URL, geometry=env)
    g.to_parquet(path)
    return g


def _item_txt(name, refresh=False):
    """Download a county parcel-data-file item (zip with a pipe-delimited .txt)."""
    raw = DATA / "raw" / name
    txt = raw / f"{name}.txt"
    if txt.exists() and not refresh:
        return txt
    raw.mkdir(parents=True, exist_ok=True)
    r = requests.get(f"https://www.arcgis.com/sharing/rest/content/items/{ITEMS[name]}/data",
                     headers=UA, timeout=600)
    r.raise_for_status()
    zipfile.ZipFile(io.BytesIO(r.content)).extractall(raw)
    return txt


def commercial_improvements():
    return pd.read_csv(_item_txt("comm_impr_info"), sep="|", names=COMM_COLS, dtype=str, encoding="latin-1")


def residential_improvements():
    return pd.read_csv(_item_txt("res_impr_info"), sep="|", names=RES_COLS, dtype=str, encoding="latin-1",
                       usecols=range(len(RES_COLS)))


def millage():
    m = pd.read_csv(_item_txt("millage_info"), sep="|", names=["tax_year", "tca", "millage"],
                    dtype=str)
    m["millage"] = pd.to_numeric(m["millage"], errors="coerce")
    return m


ACS_SF = "https://www2.census.gov/programs-surveys/acs/summary_file/2024/table-based-SF/data/5YRData/"


def acs_table(table: str, year: int = 2024) -> pd.DataFrame:
    """An ACS 5-year table-based summary file (all geographies), cached.

    Used instead of the Census API because the CENSUS_API_KEY in LVTShift's
    .env is rejected by api.census.gov ("Invalid Key").
    """
    name = f"acsdt5y{year}-{table.lower()}.dat"
    path = DATA / "acs" / name
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        r = requests.get(ACS_SF.replace("2024", str(year)) + name, headers=UA, timeout=600)
        r.raise_for_status()
        path.write_bytes(r.content)
    return pd.read_csv(path, sep="|", dtype=str)


def block_group_rents(state_county_fips: str = "53063", year: int = 2024) -> pd.Series:
    """ACS median gross rent (B25064) by 12-digit block-group GEOID, NaN where suppressed."""
    t = acs_table("b25064", year)
    bg = t[t["GEO_ID"].str.startswith("1500000US" + state_county_fips)].copy()
    bg["geoid"] = bg["GEO_ID"].str.replace("1500000US", "", regex=False)
    s = pd.to_numeric(bg["B25064_E001"], errors="coerce")
    s.index = bg["geoid"]
    s.name = "median_gross_rent"
    return s[s > 0].reindex(bg["geoid"])


# ---------------------------------------------------------------------------
# Parcel preparation (final run, b28b418 spec)

APT_TYPES = ("APART", "MULTRES", "HOUNIT", "SENIORCR")
"""comm_impr_info building types holding dwelling units (apartments, multi-res, housing units, senior care)."""
SQFT_PER_UNIT_BANDS = ((0, 1980), (1980, 2010), (2010, 9999))
"""Year-built bands for the gross-sq-ft-per-unit used to estimate missing unit counts."""
SUBSIDY_EXEMPTIONS = ("DOR", "GOVT")
"""exmp_code values marking nonprofit / low-income (DOR, RCW 84.36) or government-owned housing."""


def _address_key(raw: pd.DataFrame) -> pd.Series:
    """Street number + direction + name + type, without unit numbers; NA when unassigned."""
    parts = [raw[c].astype("string").str.strip().fillna("")
             for c in ("site_str_nbr", "site_str_dir", "site_str_name", "site_str_type")]
    nbr = parts[0].str.replace(r"\.0$", "", regex=True)
    key = (nbr + " " + parts[1] + " " + parts[2] + " " + parts[3]).str.split().str.join(" ")
    ok = (nbr != "") & (nbr != "0") & (parts[2] != "")
    return key.where(ok).astype("string")


def prepare_parcels(raw: pd.DataFrame):
    """Adds the LVTBuild columns to the city's assessor parcels (one row per PID_NUM).

    Returns (raw, notes) where notes is a dict of counts for the notebook.
    - improvement_value = assessed_amt - land_value; is_exempt = taxable_amt <= 0 (as LVTShift).
    - Units and year built come from the Assessor improvement files. Only finished buildings
      count (pct_complete == 100): one under construction is not yet built.
    - Apartment records with no unit count (num_units = 0) get an estimate: building gross
      sq ft / the median gross sq ft per unit of finished apartment records with a unit
      count in the same year-built band (before 1980, 1980-2009, 2010 on).
    - project_id = street address without unit number, so condo units and buildings split
      over parcels at one address count as one project.
    - is_subsidized: DOR (nonprofit / low-income housing, RCW 84.36) or GOVT exemption.
    - property_category: the Assessor use, with 'care' added for institutional lodging and
      senior-care buildings so the backtest leaves them out.
    - mfte_share: MFTE (exemption code MFUH, RCW 84.14) exempt amount / building value.
    """
    import numpy as np
    raw = raw.copy()
    notes = {}
    pid = raw["PID_NUM"].astype(str).str.strip()
    raw["land_value"] = pd.to_numeric(raw["land_value"], errors="coerce").fillna(0)
    raw["assessed_amt"] = pd.to_numeric(raw["assessed_amt"], errors="coerce").fillna(0)
    raw["land_value"] = np.minimum(raw["land_value"], raw["assessed_amt"])
    raw["improvement_value"] = (raw["assessed_amt"] - raw["land_value"]).clip(lower=0)
    raw["is_exempt"] = pd.to_numeric(raw["taxable_amt"], errors="coerce").fillna(0) <= 0

    comm = commercial_improvements()
    for c, src in (("nu", "num_units"), ("yb", "year_built"), ("sz", "size"), ("pc", "pct_complete")):
        comm[c] = pd.to_numeric(comm[src], errors="coerce")
    bldg = comm[comm["improvement_type"] == "Commercial"]
    apt = bldg[bldg["imp_type_descr"].str.startswith(APT_TYPES, na=False)].copy()
    done = apt[apt["pc"].fillna(100) >= 100].copy()
    notes["apartment_records_under_construction"] = int(len(apt) - len(done))

    # Gross sq ft per unit, by year-built band, from finished records with a unit count.
    known = done[(done["nu"] > 0) & (done["sz"] > 0)]
    band = lambda y: pd.cut(y, [b[0] for b in SQFT_PER_UNIT_BANDS] + [SQFT_PER_UNIT_BANDS[-1][1]],
                            right=False, labels=False)
    sf_unit = (known["sz"] / known["nu"]).groupby(band(known["yb"])).median()
    notes["sqft_per_unit_by_band"] = {f"{SQFT_PER_UNIT_BANDS[int(k)]}": round(float(v)) for k, v in sf_unit.items()}
    est = (done["nu"].fillna(0) <= 0) & (done["sz"] > 0)
    done["units_est"] = (done["sz"] / band(done["yb"]).map(sf_unit)).round()
    done["units"] = done["nu"].where(~est, done["units_est"])
    notes["apartment_records_units_estimated"] = int(est.sum())
    apt_units = done.groupby("parcel")["units"].sum()
    apt_units = apt_units[apt_units > 0]
    apt_est = done[est].groupby("parcel").size()
    apt_year = done.groupby("parcel")["yb"].max()
    main = bldg.assign(pc=bldg["pc"].fillna(100)).query("pc >= 100").sort_values("sz").groupby("parcel")["yb"].last()

    res = residential_improvements()
    dw = res[res["improvement_type"] == "Dwelling"].copy()
    dw["yb"] = pd.to_numeric(dw["year_built"], errors="coerce")
    dw = dw[pd.to_numeric(dw["pct_complete"], errors="coerce").fillna(100) >= 100]
    dw["units"] = np.where(dw["house_type"].str.contains("Duplex", na=False), 2, 1)
    res_units = dw.groupby("parcel")["units"].sum()
    res_year = dw.groupby("parcel")["yb"].max()
    condo_pids = set(dw.loc[dw["house_type"].str.contains("Condo", na=False), "parcel"])

    raw["existing_units"] = pid.map(apt_units).fillna(pid.map(res_units))
    raw["units_estimated"] = pid.isin(apt_est.index)
    yb = pid.map(apt_year).fillna(pid.map(main)).fillna(pid.map(res_year))
    raw["year_built"] = yb.where(yb > 1800)
    raw["is_condo"] = pid.isin(condo_pids) | raw["prop_use_desc"].str.contains("Condo", na=False)

    code = raw["exmp_code"].astype("string").str.strip()
    raw["is_subsidized"] = code.isin(SUBSIDY_EXEMPTIONS).fillna(False)
    care_pids = set(done.loc[done["imp_type_descr"].str.startswith("SENIORCR", na=False), "parcel"])
    cat = raw["prop_use_desc"].astype("string").fillna("")
    care = cat.eq("Inst Lodging") | pid.isin(care_pids)
    raw["property_category"] = cat.where(~care, cat + " (care)")
    raw["project_id"] = _address_key(raw)
    exmp = pd.to_numeric(raw["exmp_amt"], errors="coerce").fillna(0)
    raw["mfte_share"] = np.where(code.eq("MFUH").fillna(False) & (raw["improvement_value"] > 0),
                                 (exmp / raw["improvement_value"].where(raw["improvement_value"] > 0)).clip(0, 1), 0.0)
    return raw, notes
