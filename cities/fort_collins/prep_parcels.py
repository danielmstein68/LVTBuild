"""Build Fort Collins' parcel table from Larimer County Assessor public exports.

Sources (free, public, refreshed daily by the county):
  account / value-detail / improvement CSVs: https://storage.googleapis.com/lc-public/asr/
  parcel polygons: https://apps.larimer.org/api/gis/files/GIS_ParcelOwnerSHP.zip
  city limits: City of Fort Collins City_Limits FeatureServer
The data-loading steps follow LVTShift cities/fort_collins/model.ipynb (account +
value-detail pivot + primary improvement). Unit counts and year built are added here.
"""
from pathlib import Path

import geopandas as gpd
import pandas as pd

DATA = Path(__file__).resolve().parent / "data"
ASR = "https://storage.googleapis.com/lc-public/asr/"
FILES = {
    "account": "assessor-public-account.csv",
    "value": "assessor-public-value-detail.csv",
    "improvement": "assessor-public-improvement.csv",
}
PARCELS_ZIP = "https://apps.larimer.org/api/gis/files/GIS_ParcelOwnerSHP.zip"
CITY_LIMITS = ("https://services1.arcgis.com/dLpFH5mwVvxSN4OE/arcgis/rest/services/City_Limits/"
               "FeatureServer/0/query?where=1%3D1&outFields=*&outSR=4326&f=geojson")

# Improvement abstract codes whose LANDUNITCOUNT counts dwelling units.
# 12xx = residential (Colorado DPT abstract), 92xx = exempt residential.
RES_UNIT_CODES = {
    "1209", "1210", "1219", "1228", "1229", "1230", "1231", "1237", "1238", "1239",
    "1298", "1299", "9210", "9220", "9230", "9237", "9240", "9265", "9278", "9290", "9296",
}
CONDO_CODES = {"1237", "1238", "1239"}
RES_PROPERTY_TYPES = {"Residential", "Multiple Unit", "Condo", "Townhouse", "Duplex", "Triplex",
                      "Commercial", "Mobile Home"}


def _fetch(name: str, url: str) -> Path:
    path = DATA / name
    if not path.exists():
        import urllib.request
        DATA.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(url, path)
    return path


def load_raw() -> gpd.GeoDataFrame:
    cache = DATA / "fc_parcels_raw.parquet"
    if cache.exists():
        return gpd.read_parquet(cache)

    acct = pd.read_csv(_fetch(FILES["account"], ASR + FILES["account"]), low_memory=False,
                       dtype={"PARCELNO": str, "ACCOUNTNO": str})
    acct = acct[acct["APPRAISALTYPE"] == "Real"].copy()

    # Parcels inside the city limits (polygon point-in-polygon), not SITUSCITY.
    geo_path = DATA / "parcels_geom.parquet"
    if geo_path.exists():
        geo = gpd.read_parquet(geo_path)
    else:
        geo = gpd.read_file("zip+" + PARCELS_ZIP)
        geo.to_parquet(geo_path)
    geo = geo[["SCHEDNUM", "GROSSSQFT", "geometry"]].copy()
    geo["SCHEDULENUM"] = pd.to_numeric(geo["SCHEDNUM"], errors="coerce")
    geo = geo.dropna(subset=["SCHEDULENUM"])
    geo = geo[~geo.geometry.is_empty & geo.geometry.notna()]
    limits = gpd.read_file(_fetch("city_limits.geojson", CITY_LIMITS)).to_crs(geo.crs)
    pts = gpd.GeoDataFrame(geometry=geo.geometry.representative_point(), index=geo.index, crs=geo.crs)
    inside = gpd.sjoin(pts, limits[["geometry"]], how="inner", predicate="within").index.unique()
    geo = geo.loc[inside].drop_duplicates("SCHEDULENUM")
    sched = set(geo["SCHEDULENUM"].astype(int))
    acct = acct[acct["SCHEDULENUM"].isin(sched)]

    # Land / improvement actual (market) value, from value-detail.
    val = pd.read_csv(_fetch(FILES["value"], ASR + FILES["value"]), low_memory=False,
                      dtype={"ABSTRACTCODE": str})
    val = val[val["SCHEDULENUM"].isin(sched)]
    vals = (val[val["VALUETYPE"].isin(["Land", "Improvement"])]
            .pivot_table(index="SCHEDULENUM", columns="VALUETYPE", values="ACTUALVALUE",
                         aggfunc="sum", fill_value=0)
            .rename(columns={"Land": "land_actual_value", "Improvement": "improvement_actual_value"}))
    imp = val[val["VALUETYPE"] == "Improvement"]
    units = (imp[imp["ABSTRACTCODE"].isin(RES_UNIT_CODES)]
             .groupby("SCHEDULENUM")["LANDUNITCOUNT"].sum().rename("res_units"))
    mf_units = (imp[imp["ABSTRACTCODE"].isin({"1230", "1231"})]
                .groupby("SCHEDULENUM")["LANDUNITCOUNT"].sum().rename("mf_units"))
    condo = imp[imp["ABSTRACTCODE"].isin(CONDO_CODES)].groupby("SCHEDULENUM").size().gt(0).rename("condo_abstract")

    # Year built: the parcel's highest-value building (not out-buildings).
    im = pd.read_csv(_fetch(FILES["improvement"], ASR + FILES["improvement"]), low_memory=False,
                     usecols=["SCHEDULENUM", "IMPACTUALVALUE", "IMPNO", "PROPERTYTYPE",
                              "OCCDESCRIPTION", "BLTASYEARBUILT", "BLTASSTORIES", "SF"])
    im = im[im["SCHEDULENUM"].isin(sched)]
    im["BLTASYEARBUILT"] = pd.to_numeric(im["BLTASYEARBUILT"], errors="coerce").where(lambda s: s > 1800)
    bldg = im[im["PROPERTYTYPE"].isin(RES_PROPERTY_TYPES)]
    prim = (bldg.sort_values(["SCHEDULENUM", "IMPACTUALVALUE", "IMPNO"], ascending=[True, False, True])
            .drop_duplicates("SCHEDULENUM").set_index("SCHEDULENUM"))
    prim = prim.rename(columns={"PROPERTYTYPE": "primary_property_type",
                                "OCCDESCRIPTION": "primary_occ",
                                "BLTASYEARBUILT": "year_built",
                                "BLTASSTORIES": "primary_stories"})[
        ["primary_property_type", "primary_occ", "year_built", "primary_stories"]]
    yb_range = bldg.groupby("SCHEDULENUM")["BLTASYEARBUILT"].agg(year_built_min="min", year_built_max="max")
    bldg_sf = bldg.groupby("SCHEDULENUM")["SF"].sum().rename("building_sf")

    df = (acct.set_index("SCHEDULENUM")
          .join(vals).join(units).join(mf_units).join(condo).join(prim).join(yb_range).join(bldg_sf))
    df[["land_actual_value", "improvement_actual_value"]] = df[["land_actual_value", "improvement_actual_value"]].fillna(0)
    df["condo_abstract"] = df["condo_abstract"].fillna(False).astype(bool)
    df["is_condo"] = df["condo_abstract"] | df["primary_property_type"].eq("Condo")
    df["is_exempt"] = df["ACCTTYPE"].eq("Exempt")
    # Units only where there is a building; none recorded on vacant land.
    df["existing_units"] = df["res_units"].where(df["improvement_actual_value"] > 0)
    df.loc[(df["improvement_actual_value"] > 0) & df["existing_units"].isna(), "existing_units"] = 0
    df = df.reset_index()
    df["parcel_id"] = df["SCHEDULENUM"].astype(int).astype(str).str.zfill(7)

    geo = geo.set_index("SCHEDULENUM")
    out = gpd.GeoDataFrame(df, geometry=df["SCHEDULENUM"].map(geo.geometry).values, crs=geo.crs)
    out["lot_area_sqft_assessor"] = pd.to_numeric(out["LANDGROSSSF"], errors="coerce")
    out.to_parquet(cache)
    return out


ZONING_URL = ("https://services1.arcgis.com/dLpFH5mwVvxSN4OE/arcgis/rest/services/Zoning/"
              "FeatureServer/0/query?where=1%3D1&outFields=*&outSR=4326&f=geojson")


def load_zoning() -> gpd.GeoDataFrame:
    """City of Fort Collins zoning layer, with subdistricts that change the use table
    split out: CG + Corridor Activity Center (subdistrict 4) -> CG-CAC,
    Downtown River Corridor (subdistrict 5) -> D-RC."""
    z = gpd.read_file(_fetch("zoning.geojson", ZONING_URL))
    sub = pd.to_numeric(z["GOV_ZONING_SUBDISTRICT"], errors="coerce")
    z["zone_code"] = z["ZONE"].astype(str).str.strip()
    z.loc[(z["zone_code"] == "CG") & (sub == 4), "zone_code"] = "CG-CAC"
    z.loc[(z["zone_code"] == "D") & (sub == 5), "zone_code"] = "D-RC"
    return z


BG_ZIP = "https://www2.census.gov/geo/tiger/TIGER2024/BG/tl_2024_08_bg.zip"
ACS_SF = "https://www2.census.gov/programs-surveys/acs/summary_file/2024/table-based-SF/data/"


def block_groups(state_county="08069") -> gpd.GeoDataFrame:
    bg = gpd.read_file("zip://" + str(_fetch("tl_2024_08_bg.zip", BG_ZIP)))
    return bg[bg["GEOID"].str.startswith(state_county)][["GEOID", "geometry"]]


def assign_block_groups(parcels: gpd.GeoDataFrame, bg: gpd.GeoDataFrame) -> pd.Series:
    pts = gpd.GeoDataFrame(geometry=parcels.geometry.representative_point(), index=parcels.index,
                           crs=parcels.crs)
    hit = gpd.sjoin(pts, bg.to_crs(parcels.crs), how="left", predicate="within")
    hit = hit[~hit.index.duplicated()]
    return hit["GEOID"].reindex(parcels.index).astype("string")


def acs_summary_file(table: str, kind: str = "5YR") -> pd.DataFrame:
    """A table from the ACS 2024 table-based summary file (no API key needed)."""
    fname = f"acsdt{kind[0]}y2024-{table.lower()}.dat"
    path = _fetch(f"acs/{fname}", ACS_SF + f"{kind}Data/{fname}")
    return pd.read_csv(path, sep="|", dtype=str)


def bg_rents_from_summary_file(state_county="08069") -> pd.Series:
    """ACS 2024 5-year B25064 median gross rent by block group (same variable as
    lvtbuild.rents.fetch_block_group_rents), read from the summary file."""
    df = acs_summary_file("b25064")
    df = df[df["GEO_ID"].str.startswith("1500000US" + state_county)]
    s = pd.to_numeric(df["B25064_E001"], errors="coerce")
    s.index = df["GEO_ID"].str.replace("1500000US", "", regex=False).values
    return s.where(s > 0).rename("median_gross_rent")


# --- Final-run additions: tax class, project id, subsidized flag, property category ---------

LIHTC_URL = ("https://services.arcgis.com/VTyQ9soqVukalItT/arcgis/rest/services/LIHTC/FeatureServer/0/"
             "query?where=PROJ_ST%3D%27CO%27+AND+PROJ_CTY+LIKE+%27FORT+COLLINS%25%27"
             "&outFields=PROJECT,PROJ_ADD,N_UNITS,LI_UNITS,YR_PIS,YR_ALLOC&f=json")

# Colorado classifications in the value-detail file -> config tax classes. Residential
# (6.8% local / 7.05% school assessment) is the default rate (config current_millage);
# commercial and agricultural are assessed at 25%, industrial and vacant land at 26%.
CLASS_MAP = {"R": "residential", "C": "nonresidential_25", "A": "nonresidential_25",
             "I": "nonresidential_26", "V": "nonresidential_26", "E": "residential"}

NOT_HOUSING_WORDS = ("hotel", "motel", "nursing", "assisted", "care", "hospital")
SUBSIDIZED_OWNER_WORDS = ("HOUSING CATALYST", "HOUSING AUTHORITY", "CARE HOUSING", "MERCY HOUSING",
                          "HABITAT FOR HUMANITY", "VOLUNTEERS OF AMERICA")


def _street_key(addr) -> str:
    """'4706 MCMURRY AVE.' -> '4706 MCMURRY' (number + first street word)."""
    if not isinstance(addr, str):
        return ""
    parts = addr.upper().replace(".", " ").split()
    parts = [p for p in parts if p not in {"N", "S", "E", "W", "NORTH", "SOUTH", "EAST", "WEST"}]
    return " ".join(parts[:2]) if len(parts) >= 2 and parts[0].isdigit() else ""


def lihtc_projects() -> pd.DataFrame:
    import json
    path = _fetch("lihtc_fort_collins.json", LIHTC_URL)
    feats = json.load(open(path))["features"]
    return pd.DataFrame([f["attributes"] for f in feats])


def enrich(raw: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Adds tax_class, project_id, subsidized_flag, category and shared_lot to the raw table."""
    out = raw.copy()
    sched = set(out["SCHEDULENUM"].astype(int))

    # Tax class: the classification holding most of the parcel's actual value.
    val = pd.read_csv(DATA / FILES["value"], low_memory=False,
                      usecols=["SCHEDULENUM", "VALUETYPE", "CLASSIFICATIONID", "ACTUALVALUE"])
    val = val[val["SCHEDULENUM"].isin(sched) & val["VALUETYPE"].isin(["Land", "Improvement"])]
    nonex = val[val["CLASSIFICATIONID"] != "E"]
    dom = (nonex.groupby(["SCHEDULENUM", "CLASSIFICATIONID"])["ACTUALVALUE"].sum()
           .reset_index().sort_values(["SCHEDULENUM", "ACTUALVALUE"], ascending=[True, False])
           .drop_duplicates("SCHEDULENUM").set_index("SCHEDULENUM")["CLASSIFICATIONID"])
    out["tax_class"] = out["SCHEDULENUM"].map(dom).map(CLASS_MAP).fillna("residential")

    # Owner and subdivision from the county parcel layer.
    geo = pd.read_parquet(DATA / "parcels_geom.parquet", columns=["SCHEDNUM", "NAME", "SUBNAME"])
    geo["SCHEDULENUM"] = pd.to_numeric(geo["SCHEDNUM"], errors="coerce")
    geo = geo.dropna(subset=["SCHEDULENUM"]).drop_duplicates("SCHEDULENUM").set_index("SCHEDULENUM")
    out["owner_name"] = out["SCHEDULENUM"].map(geo["NAME"]).astype("string")
    out["subdivision"] = out["SCHEDULENUM"].map(geo["SUBNAME"]).astype("string")

    # Project id: apartment buildings of one owner in one subdivision are one project
    # (e.g. a complex whose buildings sit on separate schedules). Everything else: own id.
    apt = out["ACCTTYPE"].isin(["Multiple Unit", "Commercial", "Partial Exempt", "Exempt"]) \
        & (pd.to_numeric(out["existing_units"], errors="coerce") > 0) & ~out["is_condo"]
    key = out["owner_name"].str.upper().str.strip() + " | " + out["subdivision"].str.upper().str.strip()
    out["project_id"] = out["parcel_id"].astype("string")
    out.loc[apt & key.notna(), "project_id"] = key[apt & key.notna()]

    # Subsidized: in HUD's LIHTC database (address or project name), owned by a housing
    # authority or nonprofit affordable housing provider, or partially exempt (Colorado
    # exempts nonprofit low-income housing, CRS 39-3-112).
    lihtc = lihtc_projects()
    lihtc_addr = {k for k in lihtc["PROJ_ADD"].map(_street_key) if k}
    lihtc_names = [n.upper() for n in lihtc["PROJECT"].dropna()]
    addr = out["SITUSADDRESS"].map(_street_key)
    owner = out["owner_name"].fillna("").str.upper()
    sub = out["subdivision"].fillna("").str.upper()
    by_name = pd.Series(False, index=out.index)
    for n in lihtc_names:
        stem = n.replace(" APTS", "").replace(" APARTMENTS", "").strip()
        if len(stem) >= 8:
            by_name |= owner.str.contains(stem, regex=False) | sub.str.contains(stem, regex=False)
    by_owner = owner.apply(lambda s: any(w in s for w in SUBSIDIZED_OWNER_WORDS))
    out["subsidized_flag"] = (addr.isin(lihtc_addr) | by_name | by_owner
                              | out["ACCTTYPE"].eq("Partial Exempt"))

    # Category: account type, or the occupancy of any non-apartment housing building
    # (nursing home, assisted living) so the backtest leaves those out.
    im = pd.read_csv(DATA / FILES["improvement"], low_memory=False,
                     usecols=["SCHEDULENUM", "OCCDESCRIPTION"])
    im = im[im["SCHEDULENUM"].isin(sched)]
    occ = im["OCCDESCRIPTION"].astype("string").str.lower()
    special = im[occ.str.contains("|".join(NOT_HOUSING_WORDS), na=False)]
    special = special.drop_duplicates("SCHEDULENUM").set_index("SCHEDULENUM")["OCCDESCRIPTION"]
    out["category"] = out["ACCTTYPE"].astype("string")
    hit = out["SCHEDULENUM"].isin(special.index)
    out.loc[hit, "category"] = out.loc[hit, "SCHEDULENUM"].map(special)

    # Accounts sharing one polygon with other accounts (condo units, commercial condos,
    # possessory interests): none can be redeveloped alone, so treat them like condos.
    wkb = out.geometry.to_wkb()
    out["shared_lot"] = wkb.duplicated(keep=False) & out.geometry.notna()
    return out
